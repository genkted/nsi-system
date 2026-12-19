from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.directories.models import Directory, Record


class QualityRule(models.Model):
    """Правило контроля качества данных."""

    class RuleType(models.TextChoices):
        REQUIRED = "required", "Обязательность"
        FORMAT = "format", "Формат"
        RANGE = "range", "Диапазон"
        UNIQUE = "unique", "Уникальность"
        REFERENCE = "reference", "Ссылочная целостность"
        CROSS_FIELD = "cross_field", "Согласованность полей"

    class Severity(models.TextChoices):
        INFO = "info", "Информация"
        WARNING = "warning", "Предупреждение"
        ERROR = "error", "Ошибка"
        CRITICAL = "critical", "Критическая"

    directory = models.ForeignKey(
        Directory,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="quality_rules",
        help_text="Пусто — правило действует для всех справочников",
    )
    attribute = models.ForeignKey(
        "directories.DirectoryAttribute",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="quality_rules",
    )
    code = models.CharField(max_length=64)
    name = models.CharField(max_length=255)
    rule_type = models.CharField(max_length=16, choices=RuleType.choices)
    config = models.JSONField(default=dict, blank=True)
    severity = models.CharField(
        max_length=16, choices=Severity.choices, default=Severity.ERROR
    )
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="quality_rules",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["directory_id", "code"]
        verbose_name = "правило качества"
        verbose_name_plural = "правила качества"
        constraints = [
            models.UniqueConstraint(
                fields=["directory", "code"], name="uq_quality_rule_code"
            )
        ]

    def __str__(self) -> str:
        return f"{self.code} ({self.get_rule_type_display()})"


class ValidationRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "Выполняется"
        DONE = "done", "Завершён"
        FAILED = "failed", "Ошибка"

    class Trigger(models.TextChoices):
        MANUAL = "manual", "Вручную"
        SCHEDULE = "schedule", "По расписанию"
        IMPORT = "import", "После импорта"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="validation_runs"
    )
    trigger = models.CharField(
        max_length=16, choices=Trigger.choices, default=Trigger.MANUAL
    )
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.RUNNING
    )
    records_checked = models.PositiveIntegerField(default=0)
    issues_count = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="validation_runs",
    )

    class Meta:
        ordering = ["-started_at"]
        verbose_name = "прогон проверки"
        verbose_name_plural = "прогоны проверок"

    def __str__(self) -> str:
        return f"{self.directory.code} @ {self.started_at:%Y-%m-%d %H:%M}"


class ValidationIssue(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Открыто"
        RESOLVED = "resolved", "Устранено"
        IGNORED = "ignored", "Проигнорировано"

    run = models.ForeignKey(
        ValidationRun, on_delete=models.CASCADE, related_name="issues"
    )
    record = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="validation_issues"
    )
    rule = models.ForeignKey(
        QualityRule, on_delete=models.CASCADE, related_name="issues"
    )
    field_code = models.CharField(max_length=64, blank=True)
    severity = models.CharField(max_length=16, choices=QualityRule.Severity.choices)
    message = models.CharField(max_length=512)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.OPEN
    )
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="resolved_issues",
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "замечание качества"
        verbose_name_plural = "замечания качества"
        indexes = [
            models.Index(fields=["run", "severity"], name="ix_issue_run_severity"),
            models.Index(fields=["record", "status"], name="ix_issue_record_status"),
        ]

    def __str__(self) -> str:
        return f"{self.rule.code}: {self.message}"


class DuplicateCandidate(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "На рассмотрении"
        MERGED = "merged", "Объединено"
        REJECTED = "rejected", "Отклонено"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="duplicate_candidates"
    )
    record_a = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="duplicates_as_a"
    )
    record_b = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="duplicates_as_b"
    )
    score = models.DecimalField(max_digits=5, decimal_places=4)
    matched_fields = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_duplicates",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score"]
        verbose_name = "кандидат в дубликаты"
        verbose_name_plural = "кандидаты в дубликаты"
        constraints = [
            models.UniqueConstraint(
                fields=["record_a", "record_b"], name="uq_duplicate_pair"
            )
        ]

    def __str__(self) -> str:
        return f"{self.record_a_id} ~ {self.record_b_id} ({self.score})"
