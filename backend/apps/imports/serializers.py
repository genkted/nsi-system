from rest_framework import serializers

from .models import ExportJob, ImportJob, MappingProfile


class MappingProfileSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True)

    class Meta:
        model = MappingProfile
        fields = [
            "id",
            "directory",
            "directory_code",
            "name",
            "source_type",
            "column_map",
            "options",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_by", "created_at", "updated_at"]


class ImportJobSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    created_by_name = serializers.CharField(
        source="created_by.full_name", read_only=True, default=None
    )
    report_url = serializers.FileField(source="report_file", read_only=True)

    class Meta:
        model = ImportJob
        fields = [
            "id",
            "directory",
            "directory_code",
            "profile",
            "source_file",
            "dry_run",
            "status",
            "status_display",
            "total_rows",
            "success_rows",
            "error_rows",
            "report_file",
            "report_url",
            "error_message",
            "created_by",
            "created_by_name",
            "created_at",
            "started_at",
            "finished_at",
        ]
        read_only_fields = [
            "status",
            "total_rows",
            "success_rows",
            "error_rows",
            "report_file",
            "error_message",
            "created_by",
            "created_at",
            "started_at",
            "finished_at",
        ]

    def validate(self, attrs):
        directory = attrs.get("directory")
        profile = attrs.get("profile")
        if profile and profile.directory_id != directory.id:
            raise serializers.ValidationError(
                {"profile": "Профиль должен относиться к тому же справочнику"}
            )
        return attrs


class ExportJobSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    file_url = serializers.FileField(source="file", read_only=True)

    class Meta:
        model = ExportJob
        fields = [
            "id",
            "directory",
            "directory_code",
            "format",
            "filters",
            "status",
            "status_display",
            "file",
            "file_url",
            "error_message",
            "created_by",
            "created_at",
            "finished_at",
        ]
        read_only_fields = [
            "status",
            "file",
            "error_message",
            "created_by",
            "created_at",
            "finished_at",
        ]
