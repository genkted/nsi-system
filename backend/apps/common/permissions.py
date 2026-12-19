"""Уровни доступа к справочникам и DRF-права."""

from rest_framework.permissions import BasePermission, SAFE_METHODS

LEVELS = {"read": 1, "edit": 2, "approve": 3, "admin": 4}
ACTION_REQUIREMENTS = {
    "list": "read",
    "retrieve": "read",
    "metadata": "read",
    "history": "read",
    "create": "edit",
    "update": "edit",
    "partial_update": "edit",
    "destroy": "admin",
    "approve": "approve",
    "archive": "approve",
    "submit": "edit",
    "validate_directory": "edit",
    "find_duplicates": "edit",
    "access": "read",
}


def is_admin(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or user.roles.filter(code="admin").exists())
    )


def get_user_level(user, directory) -> str | None:
    """Максимальный уровень пользователя для справочника."""
    if not user or not user.is_authenticated:
        return None
    if is_admin(user):
        return "admin"
    if directory.owner_id == user.id:
        return "approve"
    levels = directory.access_rules.filter(role__users=user).values_list("level", flat=True)
    best = None
    for level in levels:
        if best is None or LEVELS.get(level, 0) > LEVELS.get(best, 0):
            best = level
    return best


def user_can(user, directory, required: str) -> bool:
    level = get_user_level(user, directory)
    return bool(level) and LEVELS[level] >= LEVELS[required]


def accessible_directories(user):
    from apps.directories.models import Directory

    qs = Directory.objects.alive()
    if is_admin(user):
        return qs
    return qs.filter(
        models_q_for_user(user)
    ).distinct()


def models_q_for_user(user):
    from django.db.models import Q

    return Q(owner=user) | Q(access_rules__role__users=user)


class DirectoryPermission(BasePermission):
    """Проверяет доступ к справочнику, к которому относится объект."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return True

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, "directory"):
            directory = obj.directory
        elif hasattr(obj, "source") and hasattr(obj.source, "directory"):
            directory = obj.source.directory
        else:
            directory = obj
        required = ACTION_REQUIREMENTS.get(getattr(view, "action", "retrieve"), "read")
        return user_can(request.user, directory, required)
