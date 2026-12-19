"""Доменный слой справочников: нормализация, проекция, версии, утверждение."""

import math
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError

from apps.audit.services import log_action
from apps.common.permissions import is_admin

from .models import (
    Directory,
    Record,
    RecordAttributeValue,
    RecordVersion,
)


def normalize_name(value: str) -> str:
    """Нормализация названия для поиска дубликатов."""
    text = (value or "").lower().replace("ё", "е")
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _coerce_value(attribute, raw):
    """Приводит значение к типу атрибута, выбрасывает ValueError."""
    data_type = attribute.data_type
    if data_type == "string":
        value = str(raw).strip()
        if attribute.max_length and len(value) > attribute.max_length:
            raise ValueError(f"Длина больше {attribute.max_length}")
        if attribute.regex and not re.fullmatch(attribute.regex, value):
            raise ValueError("Не соответствует формату")
        return value
    if data_type == "int":
        if isinstance(raw, bool):
            raise ValueError("Ожидается целое число")
        return int(raw)
    if data_type == "decimal":
        if isinstance(raw, bool):
            raise ValueError("Ожидается число")
        value = Decimal(str(raw))
        if attribute.min_value is not None and value < attribute.min_value:
            raise ValueError(f"Меньше {attribute.min_value}")
        if attribute.max_value is not None and value > attribute.max_value:
            raise ValueError(f"Больше {attribute.max_value}")
        return float(value)
    if data_type == "date":
        if isinstance(raw, date):
            return raw.isoformat()
        parsed = parse_date(str(raw))
        if parsed is None:
            raise ValueError("Ожидается дата YYYY-MM-DD")
        return parsed.isoformat()
    if data_type == "bool":
        if isinstance(raw, bool):
            return raw
        return str(raw).strip().lower() in {"1", "true", "yes", "да"}
    if data_type == "enum":
        value = str(raw).strip()
        if attribute.enum_values and value not in attribute.enum_values:
            raise ValueError("Недопустимое значение")
        return value
    if data_type == "ref":
        value = str(raw).strip()
        ref = attribute.ref_directory
        if ref is None:
            raise ValueError("Не задан справочник ссылки")
        exists = Record.objects.alive().filter(directory=ref, code=value).exists()
        if not exists:
            raise ValueError(f"Запись '{value}' не найдена в {ref.code}")
        return value
    return raw


def _projection_filter(attribute, value):
    if attribute.data_type in {"int", "decimal"}:
        return Q(attribute=attribute, value_num=Decimal(str(value)))
    if attribute.data_type == "date":
        return Q(attribute=attribute, value_date=value)
    if attribute.data_type == "bool":
        return Q(attribute=attribute, value_bool=bool(value))
    return Q(attribute=attribute, value_string=str(value))


def clean_record_data(directory: Directory, data: dict, record=None) -> dict:
    """Валидирует и нормализует `data` по метаданным справочника."""
    data = data or {}
    errors: dict[str, str] = {}
    cleaned: dict = {}
    for attribute in directory.attributes.all():
        raw = data.get(attribute.code)
        if raw is None or raw == "":
            if attribute.is_required:
                errors[attribute.code] = "Обязательное поле"
            continue
        try:
            value = _coerce_value(attribute, raw)
        except (ValueError, TypeError, InvalidOperation) as exc:
            errors[attribute.code] = str(exc) or "Некорректное значение"
            continue
        cleaned[attribute.code] = value
        if attribute.is_unique:
            duplicates = RecordAttributeValue.objects.filter(
                _projection_filter(attribute, value),
                record__deleted_at__isnull=True,
            )
            if record and record.pk:
                duplicates = duplicates.exclude(record_id=record.pk)
            if duplicates.exists():
                errors[attribute.code] = "Значение должно быть уникальным"
    if errors:
        raise ValidationError({"data": errors})
    return cleaned


def _apply_projection(record: Record) -> None:
    values = []
    attributes = {a.code: a for a in record.directory.attributes.all()}
    for code, attribute in attributes.items():
        raw = record.data.get(code)
        if raw is None or raw == "":
            continue
        item = RecordAttributeValue(record=record, attribute=attribute)
        if attribute.data_type in {"int", "decimal"}:
            item.value_num = Decimal(str(raw))
        elif attribute.data_type == "date":
            item.value_date = raw if isinstance(raw, date) else parse_date(str(raw))
        elif attribute.data_type == "bool":
            item.value_bool = bool(raw)
        else:
            item.value_string = str(raw)[:512]
        values.append(item)
    RecordAttributeValue.objects.filter(record=record).delete()
    RecordAttributeValue.objects.bulk_create(values)


def _compute_location(record: Record) -> tuple[str, int]:
    if record.parent_id:
        parent = record.parent
        return f"{parent.path}{record.pk}/", parent.depth + 1
    return f"/{record.pk}/", 0


def _rebuild_subtree(record: Record) -> None:
    for child in Record.objects.alive().filter(parent=record):
        child_path = f"{record.path}{child.pk}/"
        child_depth = record.depth + 1
        if child.path != child_path or child.depth != child_depth:
            Record.objects.filter(pk=child.pk).update(
                path=child_path, depth=child_depth
            )
            child.path, child.depth = child_path, child_depth
        _rebuild_subtree(child)


def _assert_no_cycle(record: Record) -> None:
    parent = record.parent
    seen = set()
    while parent is not None:
        if parent.pk == record.pk:
            raise ValidationError({"parent": "Нельзя сделать запись потомком самой себя"})
        if parent.pk in seen:
            break
        seen.add(parent.pk)
        parent = parent.parent


def save_record(record: Record, actor=None, request=None) -> Record:
    """Сохраняет запись, пересчитывает путь и проекцию атрибутов."""
    record.data = clean_record_data(record.directory, record.data, record=record)
    record.name_normalized = normalize_name(record.name)
    _assert_no_cycle(record)
    with transaction.atomic():
        record.save()
        path, depth = _compute_location(record)
        Record.objects.filter(pk=record.pk).update(path=path, depth=depth)
        record.path, record.depth = path, depth
        _rebuild_subtree(record)
        _apply_projection(record)
    return record


def record_snapshot(record: Record) -> dict:
    return {
        "uid": str(record.uid),
        "code": record.code,
        "name": record.name,
        "status": record.status,
        "version": record.version,
        "data": record.data,
        "parent_id": record.parent_id,
        "valid_from": record.valid_from.isoformat() if record.valid_from else None,
        "valid_to": record.valid_to.isoformat() if record.valid_to else None,
    }


def submit_for_review(record: Record, actor, request=None) -> Record:
    if record.status == Record.Status.ARCHIVED:
        raise ValidationError("Архивную запись нельзя отправить на проверку")
    record.status = Record.Status.REVIEW
    record.updated_by = actor
    record.save(update_fields=["status", "updated_by", "updated_at"])
    log_action(
        actor=actor,
        action="submit",
        entity_type="record",
        entity_id=record.id,
        after=record_snapshot(record),
        request=request,
    )
    return record


def approve_record(record: Record, actor, request=None, reason: str = "") -> Record:
    if record.status == Record.Status.ARCHIVED:
        raise ValidationError("Архивную запись нельзя утвердить")
    if record.created_by_id == actor.id and not is_admin(actor):
        raise ValidationError("Автор не может утвердить собственную запись")
    critical = record.validation_issues.filter(status="open", severity="critical")
    if critical.exists():
        raise ValidationError("Есть критические замечания качества — утверждение заблокировано")
    record.data = clean_record_data(record.directory, record.data, record=record)
    with transaction.atomic():
        has_snapshot = RecordVersion.objects.filter(
            record=record, version=record.version
        ).exists()
        if has_snapshot:
            record.version += 1
        RecordVersion.objects.create(
            record=record,
            version=record.version,
            code=record.code,
            name=record.name,
            parent_id=record.parent_id,
            data=record.data,
            status=Record.Status.APPROVED,
            valid_from=record.valid_from,
            valid_to=record.valid_to,
            change_reason=reason,
            changed_by=actor,
        )
        record.status = Record.Status.APPROVED
        record.approved_by = actor
        record.approved_at = timezone.now()
        record.updated_by = actor
        record.save(
            update_fields=[
                "status",
                "version",
                "approved_by",
                "approved_at",
                "updated_by",
                "data",
                "updated_at",
            ]
        )
        log_action(
            actor=actor,
            action="approve",
            entity_type="record",
            entity_id=record.id,
            after=record_snapshot(record),
            request=request,
        )
    return record


def archive_record(record: Record, actor, request=None) -> Record:
    record.status = Record.Status.ARCHIVED
    record.updated_by = actor
    record.save(update_fields=["status", "updated_by", "updated_at"])
    log_action(
        actor=actor,
        action="archive",
        entity_type="record",
        entity_id=record.id,
        after=record_snapshot(record),
        request=request,
    )
    return record


def recalculate_criticality(directory: Directory) -> Directory:
    from apps.integration.models import RecordUsage

    total = (
        RecordUsage.objects.filter(record__directory=directory).aggregate(
            total=Sum("ref_count")
        )["total"]
        or 0
    )
    score = round(math.log1p(total) * 2 + (5 if directory.is_system else 0), 2)
    if score >= 12:
        level = Directory.Criticality.CRITICAL
    elif score >= 7:
        level = Directory.Criticality.HIGH
    elif score >= 3:
        level = Directory.Criticality.MEDIUM
    else:
        level = Directory.Criticality.LOW
    directory.criticality_score = score
    directory.criticality_level = level
    directory.criticality_calculated_at = timezone.now()
    directory.save(
        update_fields=[
            "criticality_score",
            "criticality_level",
            "criticality_calculated_at",
            "updated_at",
        ]
    )
    return directory
