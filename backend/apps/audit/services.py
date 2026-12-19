"""Запись действий в неизменяемый журнал."""

from .models import AuditLog


def log_action(
    *,
    actor=None,
    action: str,
    entity_type: str,
    entity_id=None,
    before=None,
    after=None,
    request=None,
) -> AuditLog:
    ip = None
    user_agent = ""
    request_id = ""
    if request is not None:
        ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get(
            "REMOTE_ADDR"
        )
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:512]
        request_id = request.META.get("HTTP_X_REQUEST_ID", "")[:64]
    return AuditLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        before=before,
        after=after,
        ip=ip,
        user_agent=user_agent,
        request_id=request_id,
    )
