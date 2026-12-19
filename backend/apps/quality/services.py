"""Проверка качества данных и поиск дубликатов."""

import re
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone
from rapidfuzz import fuzz

from apps.directories.models import Record, RecordLink
from apps.directories.services import normalize_name

from .models import (
    DuplicateCandidate,
    QualityRule,
    ValidationIssue,
    ValidationRun,
)

MISSING = (None, "")


def _ref_codes(directory_code: str, ctx: dict) -> set[str]:
    if directory_code not in ctx["ref_cache"]:
        ctx["ref_cache"][directory_code] = set(
            Record.objects.alive()
            .filter(directory__code=directory_code)
            .values_list("code", flat=True)
        )
    return ctx["ref_cache"][directory_code]


def _check_rule(rule: QualityRule, record: Record, ctx: dict):
    """Возвращает (field_code, message) или None."""
    cfg = rule.config or {}
    field = cfg.get("attribute") or ""
    value = record.data.get(field)
    rule_type = rule.rule_type

    if rule_type == QualityRule.RuleType.REQUIRED:
        if value in MISSING:
            return field, "Обязательное поле не заполнено"
        return None

    if rule_type == QualityRule.RuleType.FORMAT:
        if value in MISSING:
            return None
        regex = cfg.get("regex")
        if regex and not re.fullmatch(regex, str(value)):
            return field, cfg.get("message", "Не соответствует формату")
        return None

    if rule_type == QualityRule.RuleType.RANGE:
        if value in MISSING:
            return None
        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError):
            return field, "Значение не является числом"
        min_value = cfg.get("min")
        max_value = cfg.get("max")
        if min_value is not None and number < Decimal(str(min_value)):
            return field, f"Значение меньше {min_value}"
        if max_value is not None and number > Decimal(str(max_value)):
            return field, f"Значение больше {max_value}"
        return None

    if rule_type == QualityRule.RuleType.REFERENCE:
        if value in MISSING:
            return None
        directory_code = cfg.get("directory")
        if not directory_code:
            return None
        if str(value) not in _ref_codes(directory_code, ctx):
            return field, f"Ссылка '{value}' не найдена в справочнике {directory_code}"
        return None

    if rule_type == QualityRule.RuleType.CROSS_FIELD:
        left = cfg.get("left")
        right = cfg.get("right")
        op = cfg.get("op", "gte")
        left_value = record.data.get(left)
        right_value = record.data.get(right)
        if left_value in MISSING or right_value in MISSING:
            return None
        try:
            left_num, right_num = Decimal(str(left_value)), Decimal(str(right_value))
        except (InvalidOperation, ValueError):
            return left, "Сравнение возможно только для чисел"
        operations = {
            "gte": left_num >= right_num,
            "lte": left_num <= right_num,
            "gt": left_num > right_num,
            "lt": left_num < right_num,
            "eq": left_num == right_num,
            "ne": left_num != right_num,
        }
        if not operations.get(op, True):
            return left, cfg.get("message", f"Нарушено условие {left} {op} {right}")
        return None

    return None


def run_validation(directory, actor=None, trigger: str = "manual") -> ValidationRun:
    """Прогоняет все активные правила для справочника."""
    run = ValidationRun.objects.create(
        directory=directory, trigger=trigger, triggered_by=actor
    )
    now = timezone.now()
    ValidationIssue.objects.filter(
        record__directory=directory, status=ValidationIssue.Status.OPEN
    ).update(status=ValidationIssue.Status.RESOLVED, resolved_at=now)

    records = list(
        Record.objects.alive().filter(directory=directory).only(
            "id", "code", "name", "data", "directory_id"
        )
    )
    rules = list(
        QualityRule.objects.filter(is_active=True).filter(
            Q(directory=directory) | Q(directory__isnull=True)
        )
    )
    ctx = {"ref_cache": {}}
    issues: list[ValidationIssue] = []

    for rule in rules:
        if rule.rule_type == QualityRule.RuleType.UNIQUE:
            attributes = rule.config.get("attributes") or [rule.config.get("attribute")]
            attributes = [code for code in attributes if code]
            if not attributes:
                continue
            buckets: dict[tuple, list[Record]] = {}
            for record in records:
                values = tuple(str(record.data.get(code, "")) for code in attributes)
                if all(value == "" for value in values):
                    continue
                buckets.setdefault(values, []).append(record)
            for values, group in buckets.items():
                if len(group) < 2:
                    continue
                message = "Дублирующееся значение: " + ", ".join(values)
                for record in group:
                    issues.append(
                        ValidationIssue(
                            run=run,
                            record=record,
                            rule=rule,
                            field_code=",".join(attributes),
                            severity=rule.severity,
                            message=message[:512],
                        )
                    )
            continue

        for record in records:
            result = _check_rule(rule, record, ctx)
            if result is None:
                continue
            field_code, message = result
            issues.append(
                ValidationIssue(
                    run=run,
                    record=record,
                    rule=rule,
                    field_code=field_code[:64],
                    severity=rule.severity,
                    message=message[:512],
                )
            )

    ValidationIssue.objects.bulk_create(issues)
    run.status = ValidationRun.Status.DONE
    run.records_checked = len(records)
    run.issues_count = len(issues)
    run.finished_at = timezone.now()
    run.save(update_fields=["status", "records_checked", "issues_count", "finished_at"])
    return run


def find_duplicates(directory, threshold: int = 85) -> int:
    """Ищет похожие названия и создаёт кандидатов на объединение."""
    records = list(
        Record.objects.alive()
        .filter(directory=directory)
        .only("id", "code", "name", "name_normalized")
        .order_by("id")
    )
    for index, record in enumerate(records):
        if not record.name_normalized:
            record.name_normalized = normalize_name(record.name)
    created = 0
    for i, record_a in enumerate(records):
        for record_b in records[i + 1 :]:
            if not record_a.name_normalized or not record_b.name_normalized:
                continue
            length_a = len(record_a.name_normalized)
            length_b = len(record_b.name_normalized)
            if abs(length_a - length_b) > max(5, int(max(length_a, length_b) * 0.4)):
                continue
            score = fuzz.token_sort_ratio(
                record_a.name_normalized, record_b.name_normalized
            )
            if score < threshold:
                continue
            first, second = sorted((record_a.id, record_b.id))
            _, was_created = DuplicateCandidate.objects.get_or_create(
                record_a_id=first,
                record_b_id=second,
                defaults={
                    "directory": directory,
                    "score": round(score / 100, 4),
                    "matched_fields": {"name": score, "code": 0},
                },
            )
            created += int(was_created)
    return created


def merge_duplicate(candidate: DuplicateCandidate, actor, request=None) -> None:
    """Объединяет пару: вторая запись архивируется, связи переносятся."""
    from apps.audit.services import log_action

    with transaction.atomic():
        source, target = candidate.record_a, candidate.record_b
        for link in RecordLink.objects.filter(source=target):
            link.source = source
            try:
                link.save(update_fields=["source"])
            except IntegrityError:
                link.delete()
        for link in RecordLink.objects.filter(target=target):
            link.target = source
            try:
                link.save(update_fields=["target"])
            except IntegrityError:
                link.delete()
        target.soft_delete()
        candidate.status = DuplicateCandidate.Status.MERGED
        candidate.reviewed_by = actor
        candidate.reviewed_at = timezone.now()
        candidate.save(update_fields=["status", "reviewed_by", "reviewed_at"])
        log_action(
            actor=actor,
            action="merge",
            entity_type="record",
            entity_id=source.id,
            before={"merged_record": target.id},
            after={"record": source.id},
            request=request,
        )


def reject_duplicate(candidate: DuplicateCandidate, actor) -> None:
    candidate.status = DuplicateCandidate.Status.REJECTED
    candidate.reviewed_by = actor
    candidate.reviewed_at = timezone.now()
    candidate.save(update_fields=["status", "reviewed_by", "reviewed_at"])
