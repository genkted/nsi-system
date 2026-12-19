from django.contrib import admin

from .models import (
    DuplicateCandidate,
    QualityRule,
    ValidationIssue,
    ValidationRun,
)


@admin.register(QualityRule)
class QualityRuleAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "rule_type", "severity", "directory", "is_active")
    list_filter = ("rule_type", "severity", "is_active", "directory")
    search_fields = ("code", "name")


@admin.register(ValidationRun)
class ValidationRunAdmin(admin.ModelAdmin):
    list_display = ("directory", "status", "records_checked", "issues_count", "started_at")
    list_filter = ("status", "trigger", "directory")
    readonly_fields = ("started_at", "finished_at")


@admin.register(ValidationIssue)
class ValidationIssueAdmin(admin.ModelAdmin):
    list_display = ("record", "rule", "severity", "status", "message")
    list_filter = ("severity", "status", "rule__directory")
    search_fields = ("message", "record__code")


@admin.register(DuplicateCandidate)
class DuplicateCandidateAdmin(admin.ModelAdmin):
    list_display = ("record_a", "record_b", "score", "status", "directory")
    list_filter = ("status", "directory")
