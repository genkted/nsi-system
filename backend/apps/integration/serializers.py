from rest_framework import serializers

from .models import ApiClient, RecordUsage, Webhook


class RecordUsageSerializer(serializers.ModelSerializer):
    record_code = serializers.CharField(source="record.code", read_only=True)

    class Meta:
        model = RecordUsage
        fields = [
            "id",
            "record",
            "record_code",
            "source_system",
            "ref_count",
            "period",
            "last_used_at",
        ]


class ApiClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiClient
        fields = ["id", "name", "scopes", "is_active", "last_used_at", "created_at"]
        read_only_fields = ["last_used_at", "created_at"]


class WebhookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Webhook
        fields = ["id", "url", "event_types", "is_active", "created_at"]
        read_only_fields = ["created_at"]
