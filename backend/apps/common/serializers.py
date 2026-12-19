from rest_framework import serializers


class StatsSerializer(serializers.Serializer):
    directories = serializers.IntegerField()
    records = serializers.IntegerField()
    approved = serializers.IntegerField()
    in_review = serializers.IntegerField()
    drafts = serializers.IntegerField()
    critical_issues = serializers.IntegerField()
    open_issues = serializers.IntegerField()
    duplicates_pending = serializers.IntegerField()
    audit_events_24h = serializers.IntegerField()
