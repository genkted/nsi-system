from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Role, User


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "full_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active", "roles")
    fieldsets = BaseUserAdmin.fieldsets + (("Роли", {"fields": ("roles",)}),)
    filter_horizontal = ("groups", "user_permissions", "roles")
