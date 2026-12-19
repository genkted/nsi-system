from rest_framework import serializers

from .models import (
    DuplicateCandidate,
    QualityRule,
    ValidationIssue,
    ValidationRun,
)


class QualityRuleSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True, default=None)
    attribute_code = serializers.CharField(source="attribute.code", read_only=True, default=None)

    class Meta:
        model = QualityRule
        fields = [
            "id",
            "directory",
            "directory_code",
            "attribute",
            "attribute_code",
            "code",
            "name",
            "rule_type",
            "config",
            "severity",
            "is_active",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_by", "created_at", "updated_at"]

    def validate(self, attrs):
        rule_type = attrs.get("rule_type", getattr(self.instance, "rule_type", None))
        config = attrs.get("config", getattr(self.instance, "config", {}) or {})
        if rule_type in {"required", "format", "range", "reference"} and not config.get(
            "attribute"
        ):
            raise serializers.ValidationError(
                {"config": "Укажите attribute в конфигурации правила"}
            )
        if rule_type == "unique" and not (
            config.get("attributes") or config.get("attribute")
        ):
            raise serializers.ValidationError(
                {"config": "Укажите attributes или attribute"}
            )
        return attrs


class ValidationIssueSerializer(serializers.ModelSerializer):
    record_code = serializers.CharField(source="record.code", read_only=True)
    record_name = serializers.CharField(source="record.name", read_only=True)
    rule_code = serializers.CharField(source="rule.code", read_only=True)
    rule_name = serializers.CharField(source="rule.name", read_only=True)

    class Meta:
        model = ValidationIssue
        fields = [
            "id",
            "run",
            "record",
            "record_code",
            "record_name",
            "rule",
            "rule_code",
            "rule_name",
            "field_code",
            "severity",
            "message",
            "status",
            "resolved_by",
            "resolved_at",
            "created_at",
        ]
        read_only_fields = ["resolved_by", "resolved_at", "created_at"]


class ValidationRunSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True)
    triggered_by_name = serializers.CharField(
        source="triggered_by.full_name", read_only=True, default=None
    )

    class Meta:
        model = ValidationRun
        fields = [
            "id",
            "directory",
            "directory_code",
            "trigger",
            "status",
            "records_checked",
            "issues_count",
            "started_at",
            "finished_at",
            "triggered_by",
            "triggered_by_name",
        ]
        read_only_fields = [
            "status",
            "records_checked",
            "issues_count",
            "started_at",
            "finished_at",
            "triggered_by",
        ]


class DuplicateCandidateSerializer(serializers.ModelSerializer):
    record_a_code = serializers.CharField(source="record_a.code", read_only=True)
    record_a_name = serializers.CharField(source="record_a.name", read_only=True)
    record_b_code = serializers.CharField(source="record_b.code", read_only=True)
    record_b_name = serializers.CharField(source="record_b.name", read_only=True)

    class Meta:
        model = DuplicateCandidate
        fields = [
            "id",
            "directory",
            "record_a",
            "record_a_code",
            "record_a_name",
            "record_b",
            "record_b_code",
            "record_b_name",
            "score",
            "matched_fields",
            "status",
            "reviewed_by",
            "reviewed_at",
            "created_at",
        ]
        read_only_fields = ["reviewed_by", "reviewed_at", "created_at"]
