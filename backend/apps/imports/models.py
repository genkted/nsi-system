from django.conf import settings
from django.db import models

from apps.directories.models import Directory


class MappingProfile(models.Model):
    """Профиль сопоставления колонок файла с атрибутами справочника."""

    class SourceType(models.TextChoices):
        XLSX = "xlsx", "Excel"
        CSV = "csv", "CSV"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="mapping_profiles"
    )
    name = models.CharField(max_length=255)
    source_type = models.CharField(
        max_length=8, choices=SourceType.choices, default=SourceType.XLSX
    )
    column_map = models.JSONField(
        default=dict,
        blank=True,
        help_text='{"Колонка файла": "code", "Наименование": "name", ...}',
    )
    options = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="mapping_profiles",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["directory_id", "name"]
        verbose_name = "профиль импорта"
        verbose_name_plural = "профили импорта"
        constraints = [
            models.UniqueConstraint(
                fields=["directory", "name"], name="uq_mapping_profile"
            )
        ]

    def __str__(self) -> str:
        return f"{self.directory.code}: {self.name}"


class ImportJob(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "В очереди"
        RUNNING = "running", "Выполняется"
        DONE = "done", "Завершён"
        FAILED = "failed", "Ошибка"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="import_jobs"
    )
    profile = models.ForeignKey(
        MappingProfile,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="import_jobs",
    )
    source_file = models.FileField(upload_to="imports/source/%Y/%m/")
    dry_run = models.BooleanField(default=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.QUEUED
    )
    total_rows = models.PositiveIntegerField(default=0)
    success_rows = models.PositiveIntegerField(default=0)
    error_rows = models.PositiveIntegerField(default=0)
    report_file = models.FileField(upload_to="imports/reports/%Y/%m/", blank=True)
    error_message = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="import_jobs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "задача импорта"
        verbose_name_plural = "задачи импорта"

    def __str__(self) -> str:
        return f"Импорт #{self.pk} ({self.directory.code})"


class ExportJob(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "В очереди"
        RUNNING = "running", "Выполняется"
        DONE = "done", "Завершён"
        FAILED = "failed", "Ошибка"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="export_jobs"
    )
    format = models.CharField(max_length=8, default="csv")
    filters = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.QUEUED
    )
    file = models.FileField(upload_to="exports/%Y/%m/", blank=True)
    error_message = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="export_jobs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "задача экспорта"
        verbose_name_plural = "задачи экспорта"

    def __str__(self) -> str:
        return f"Экспорт #{self.pk} ({self.directory.code})"
