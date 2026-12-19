from django.contrib import admin

from .models import ExportJob, ImportJob, MappingProfile


@admin.register(MappingProfile)
class MappingProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "directory", "source_type")
    list_filter = ("source_type", "directory")


@admin.register(ImportJob)
class ImportJobAdmin(admin.ModelAdmin):
    list_display = ("id", "directory", "status", "dry_run", "total_rows", "error_rows", "created_at")
    list_filter = ("status", "dry_run", "directory")
    readonly_fields = ("status", "total_rows", "success_rows", "error_rows", "error_message")


@admin.register(ExportJob)
class ExportJobAdmin(admin.ModelAdmin):
    list_display = ("id", "directory", "format", "status", "created_at")
    list_filter = ("status", "format")
    readonly_fields = ("status", "error_message")
