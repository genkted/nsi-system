from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """Неизменяемый журнал действий. Только INSERT."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="audit_entries",
    )
    action = models.CharField(max_length=32, db_index=True)
    entity_type = models.CharField(max_length=64)
    entity_id = models.BigIntegerField(null=True, blank=True)
    before = models.JSONField(null=True, blank=True)
    after = models.JSONField(null=True, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True)
    request_id = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "запись аудита"
        verbose_name_plural = "журнал аудита"
        indexes = [
            models.Index(
                fields=["entity_type", "entity_id", "created_at"],
                name="ix_audit_entity",
            ),
            models.Index(fields=["actor", "created_at"], name="ix_audit_actor"),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("Журнал аудита доступен только для добавления")
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.action} {self.entity_type}#{self.entity_id}"
