"""Сервисы импорта и экспорта НСИ."""

import csv
import io
from datetime import datetime
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone
from openpyxl import load_workbook
from rest_framework.exceptions import ValidationError

from apps.audit.services import log_action
from apps.directories.models import Record
from apps.directories.services import save_record

from .models import ExportJob, ImportJob


def _flatten_error(detail) -> str:
    if isinstance(detail, dict):
        parts = []
        for key, value in detail.items():
            parts.append(f"{key}: {_flatten_error(value)}")
        return "; ".join(parts)
    if isinstance(detail, (list, tuple)):
        return "; ".join(_flatten_error(item) for item in detail)
    return str(detail)


def _read_source(path: str, options: dict | None = None) -> tuple[list[str], list[dict]]:
    options = options or {}
    suffix = Path(path).suffix.lower()
    if suffix == ".csv":
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            sample = handle.read(4096)
            handle.seek(0)
            delimiter = options.get("delimiter")
            if not delimiter:
                try:
                    delimiter = csv.Sniffer().sniff(sample, delimiters=",;|\t").delimiter
                except csv.Error:
                    delimiter = ","
            reader = csv.DictReader(handle, delimiter=delimiter)
            headers = reader.fieldnames or []
            return headers, list(reader)
    if suffix in {".xlsx", ".xlsm"}:
        workbook = load_workbook(path, read_only=True, data_only=True)
        sheet = workbook.active
        rows = sheet.iter_rows(values_only=True)
        headers = [str(cell).strip() if cell is not None else "" for cell in next(rows)]
        result = []
        for values in rows:
            result.append(
                {
                    headers[index]: values[index]
                    for index in range(min(len(headers), len(values)))
                }
            )
        workbook.close()
        return headers, result
    raise ValidationError("Поддерживаются только файлы .csv и .xlsx")


def _column_map(job: ImportJob, headers: list[str]) -> dict[str, str]:
    if job.profile and job.profile.column_map:
        return job.profile.column_map
    return {header: header for header in headers if header}


def _save_report(job: ImportJob, errors: list[tuple]) -> None:
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(["Строка", "Код", "Ошибка"])
    for row_number, code, message in errors:
        writer.writerow([row_number, code, message])
    content = ContentFile(buffer.getvalue().encode("utf-8-sig"))
    name = default_storage.save(
        f"imports/reports/import_{job.id}_{datetime.now():%Y%m%d%H%M%S}.csv", content
    )
    job.report_file.name = name


def process_import_job(job_id: int) -> None:
    job = (
        ImportJob.objects.select_related("directory", "profile", "created_by")
        .filter(pk=job_id)
        .first()
    )
    if job is None:
        return
    job.status = ImportJob.Status.RUNNING
    job.started_at = timezone.now()
    job.save(update_fields=["status", "started_at"])

    errors: list[tuple] = []
    created = updated = 0
    processed = 0
    try:
        headers, rows = _read_source(
            job.source_file.path, (job.profile.options if job.profile else {})
        )
        column_map = _column_map(job, headers)
        with transaction.atomic():
            for index, row in enumerate(rows, start=2):
                processed += 1
                mapped = {}
                for column, target in column_map.items():
                    if target:
                        mapped[target] = row.get(column)
                code = str(mapped.pop("code", "") or "").strip()
                name = str(mapped.pop("name", "") or "").strip()
                if not code:
                    errors.append((index, "", "Не указан код записи"))
                    continue
                data = {
                    key: value
                    for key, value in mapped.items()
                    if value is not None and str(value).strip() != ""
                }
                try:
                    record = (
                        Record.objects.alive()
                        .filter(directory=job.directory, code=code)
                        .first()
                    )
                    is_new = record is None
                    if is_new:
                        record = Record(
                            directory=job.directory,
                            code=code,
                            name=name or code,
                            data=data,
                            created_by=job.created_by,
                            updated_by=job.created_by,
                        )
                    else:
                        if name:
                            record.name = name
                        record.data = {**record.data, **data}
                        record.updated_by = job.created_by
                    save_record(record, actor=job.created_by)
                    if is_new:
                        created += 1
                    else:
                        updated += 1
                except ValidationError as exc:
                    errors.append((index, code, _flatten_error(exc.detail)))
            if job.dry_run:
                transaction.set_rollback(True)

        job.total_rows = processed
        job.success_rows = created + updated
        job.error_rows = len(errors)
        job.status = ImportJob.Status.DONE
        job.finished_at = timezone.now()
        job.save(
            update_fields=[
                "total_rows",
                "success_rows",
                "error_rows",
                "status",
                "finished_at",
            ]
        )
        if errors:
            _save_report(job, errors)
            job.save(update_fields=["report_file"])
        if not job.dry_run:
            log_action(
                action="import",
                entity_type="directory",
                entity_id=job.directory_id,
                after={
                    "job": job.id,
                    "created": created,
                    "updated": updated,
                    "errors": len(errors),
                },
            )
    except Exception as exc:  # noqa: BLE001
        job.status = ImportJob.Status.FAILED
        job.error_message = str(exc)[:2000]
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_message", "finished_at"])


def process_export_job(job_id: int) -> None:
    job = (
        ExportJob.objects.select_related("directory", "created_by")
        .filter(pk=job_id)
        .first()
    )
    if job is None:
        return
    job.status = ExportJob.Status.RUNNING
    job.save(update_fields=["status"])
    try:
        if job.format != "csv":
            raise ValidationError("Поддерживается только CSV")
        records = Record.objects.alive().filter(directory=job.directory)
        status = (job.filters or {}).get("status")
        if status:
            records = records.filter(status=status)
        attributes = list(job.directory.attributes.values_list("code", flat=True))
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=";")
        writer.writerow(["code", "name", "status", "version", *attributes])
        for record in records:
            writer.writerow(
                [
                    record.code,
                    record.name,
                    record.status,
                    record.version,
                    *[record.data.get(code, "") for code in attributes],
                ]
            )
        content = ContentFile(buffer.getvalue().encode("utf-8-sig"))
        name = default_storage.save(
            f"exports/export_{job.id}_{datetime.now():%Y%m%d%H%M%S}.csv", content
        )
        job.file.name = name
        job.status = ExportJob.Status.DONE
        job.finished_at = timezone.now()
        job.save(update_fields=["file", "status", "finished_at"])
    except Exception as exc:  # noqa: BLE001
        job.status = ExportJob.Status.FAILED
        job.error_message = str(exc)[:2000]
        job.finished_at = timezone.now()
        job.save(update_fields=["status", "error_message", "finished_at"])
