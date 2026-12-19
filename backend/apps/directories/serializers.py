from rest_framework import serializers

from apps.common.permissions import get_user_level

from .models import (
    Directory,
    DirectoryAccess,
    DirectoryAttribute,
    Record,
    RecordAttributeValue,
    RecordLink,
    RecordVersion,
)
from .services import clean_record_data


class DirectoryAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DirectoryAttribute
        fields = [
            "id",
            "directory",
            "code",
            "name",
            "data_type",
            "is_required",
            "is_unique",
            "is_searchable",
            "max_length",
            "min_value",
            "max_value",
            "regex",
            "enum_values",
            "ref_directory",
            "sort_order",
        ]

    def validate(self, attrs):
        data_type = attrs.get("data_type", getattr(self.instance, "data_type", None))
        if data_type == "ref" and not attrs.get("ref_directory", getattr(self.instance, "ref_directory", None)):
            raise serializers.ValidationError(
                {"ref_directory": "Для типа ref нужно указать справочник"}
            )
        if data_type == "enum" and not attrs.get(
            "enum_values", getattr(self.instance, "enum_values", [])
        ):
            raise serializers.ValidationError(
                {"enum_values": "Для типа enum нужен список значений"}
            )
        return attrs


class DirectoryAccessSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)

    class Meta:
        model = DirectoryAccess
        fields = ["id", "directory", "role", "role_code", "level"]


class DirectorySerializer(serializers.ModelSerializer):
    attributes = DirectoryAttributeSerializer(many=True, read_only=True)
    access_rules = DirectoryAccessSerializer(many=True, read_only=True)
    owner_name = serializers.CharField(source="owner.full_name", read_only=True, default=None)
    records_count = serializers.SerializerMethodField()
    my_level = serializers.SerializerMethodField()

    class Meta:
        model = Directory
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_hierarchical",
            "owner",
            "owner_name",
            "criticality_level",
            "criticality_score",
            "criticality_calculated_at",
            "is_system",
            "attributes",
            "access_rules",
            "records_count",
            "my_level",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "criticality_level",
            "criticality_score",
            "criticality_calculated_at",
        ]

    def get_records_count(self, obj) -> int:
        return obj.records.alive().count()

    def get_my_level(self, obj) -> str | None:
        request = self.context.get("request")
        if not request:
            return None
        return get_user_level(request.user, obj)


class RecordListSerializer(serializers.ModelSerializer):
    directory_code = serializers.CharField(source="directory.code", read_only=True)

    class Meta:
        model = Record
        fields = [
            "id",
            "uid",
            "directory",
            "directory_code",
            "parent",
            "code",
            "name",
            "status",
            "version",
            "path",
            "depth",
            "valid_from",
            "valid_to",
            "updated_at",
        ]


class RecordDetailSerializer(RecordListSerializer):
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True, default=None)
    updated_by_name = serializers.CharField(source="updated_by.full_name", read_only=True, default=None)
    approved_by_name = serializers.CharField(source="approved_by.full_name", read_only=True, default=None)

    class Meta(RecordListSerializer.Meta):
        fields = RecordListSerializer.Meta.fields + [
            "data",
            "name_normalized",
            "created_by",
            "created_by_name",
            "updated_by",
            "updated_by_name",
            "approved_by",
            "approved_by_name",
            "approved_at",
            "created_at",
        ]


class RecordWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Record
        fields = [
            "id",
            "directory",
            "parent",
            "code",
            "name",
            "data",
            "valid_from",
            "valid_to",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        instance = self.instance
        directory = attrs.get("directory", getattr(instance, "directory", None))
        parent = attrs.get("parent", getattr(instance, "parent", None))
        if instance and "directory" in attrs and attrs["directory"] != instance.directory:
            raise serializers.ValidationError(
                {"directory": "Справочник записи менять нельзя"}
            )
        if parent:
            if parent.directory_id != directory.id:
                raise serializers.ValidationError(
                    {"parent": "Родитель должен быть из того же справочника"}
                )
            if not directory.is_hierarchical:
                raise serializers.ValidationError(
                    {"parent": "Справочник не поддерживает иерархию"}
                )
        data = attrs.get("data", getattr(instance, "data", {}) or {})
        clean_record_data(directory, data, record=instance)
        return attrs


class RecordVersionSerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source="changed_by.full_name", read_only=True, default=None)

    class Meta:
        model = RecordVersion
        fields = [
            "id",
            "record",
            "version",
            "code",
            "name",
            "parent_id",
            "data",
            "status",
            "valid_from",
            "valid_to",
            "change_reason",
            "changed_by",
            "changed_by_name",
            "changed_at",
        ]


class RecordLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecordLink
        fields = ["id", "source", "target", "link_type", "attributes", "created_at"]


class RecordAttributeValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecordAttributeValue
        fields = [
            "id",
            "record",
            "attribute",
            "value_string",
            "value_num",
            "value_date",
            "value_bool",
        ]
