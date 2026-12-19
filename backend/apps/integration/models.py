from django.conf import settings
from django.db import models
from django.utils import timezone


class ApiClient(models.Model):
    """Внешняя система-клиент REST API."""

    name = models.CharField(max_length=255, unique=True)
    token_hash = models.CharField(max_length=128)
    scopes = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="api_clients",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "API-клиент"
        verbose_name_plural = "API-клиенты"

    def __str__(self) -> str:
        return self.name


class Webhook(models.Model):
    url = models.URLField(max_length=500)
    event_types = models.JSONField(default=list, blank=True)
    secret = models.CharField(max_length=128, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "webhook"
        verbose_name_plural = "webhooks"

    def __str__(self) -> str:
        return self.url


class IdempotencyRecord(models.Model):
    client = models.ForeignKey(
        ApiClient,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="idempotency_records",
    )
    idempotency_key = models.CharField(max_length=128)
    endpoint = models.CharField(max_length=255)
    request_hash = models.CharField(max_length=64)
    response_code = models.PositiveIntegerField(default=200)
    response_body = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "ключ идемпотентности"
        verbose_name_plural = "ключи идемпотентности"
        constraints = [
            models.UniqueConstraint(
                fields=["client", "idempotency_key"], name="uq_idempotency_key"
            )
        ]


class RecordUsage(models.Model):
    """Использование записи во внешних системах — вход оценки критичности."""

    record = models.ForeignKey(
        "directories.Record", on_delete=models.CASCADE, related_name="usage_stats"
    )
    source_system = models.CharField(max_length=64)
    ref_count = models.PositiveIntegerField(default=0)
    period = models.CharField(max_length=10, help_text="YYYY-MM")
    last_used_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "использование записи"
        verbose_name_plural = "использование записей"
        constraints = [
            models.UniqueConstraint(
                fields=["record", "source_system", "period"],
                name="uq_record_usage",
            )
        ]

    def __str__(self) -> str:
        return f"{self.record_id}:{self.source_system}:{self.period}"
