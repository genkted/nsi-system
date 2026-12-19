from django.contrib import admin

from .models import ApiClient, IdempotencyRecord, RecordUsage, Webhook


@admin.register(ApiClient)
class ApiClientAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "last_used_at", "created_at")
    list_filter = ("is_active",)


@admin.register(Webhook)
class WebhookAdmin(admin.ModelAdmin):
    list_display = ("url", "is_active", "created_at")
    list_filter = ("is_active",)


@admin.register(RecordUsage)
class RecordUsageAdmin(admin.ModelAdmin):
    list_display = ("record", "source_system", "period", "ref_count", "last_used_at")
    list_filter = ("source_system", "period")
    search_fields = ("record__code",)


@admin.register(IdempotencyRecord)
class IdempotencyRecordAdmin(admin.ModelAdmin):
    list_display = ("idempotency_key", "endpoint", "client", "created_at")
    search_fields = ("idempotency_key", "endpoint")
