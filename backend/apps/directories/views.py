from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import log_action
from apps.common.permissions import (
    DirectoryPermission,
    accessible_directories,
    is_admin,
    user_can,
)

from .models import Directory, DirectoryAttribute, Record, RecordLink
from .serializers import (
    DirectoryAccessSerializer,
    DirectoryAttributeSerializer,
    DirectorySerializer,
    RecordDetailSerializer,
    RecordLinkSerializer,
    RecordListSerializer,
    RecordVersionSerializer,
    RecordWriteSerializer,
)
from .services import (
    approve_record,
    archive_record,
    record_snapshot,
    save_record,
    submit_for_review,
)


def directory_snapshot(directory: Directory) -> dict:
    return {
        "code": directory.code,
        "name": directory.name,
        "description": directory.description,
        "is_hierarchical": directory.is_hierarchical,
        "owner_id": directory.owner_id,
        "is_system": directory.is_system,
    }


class DirectoryViewSet(viewsets.ModelViewSet):
    serializer_class = DirectorySerializer
    permission_classes = [IsAuthenticated, DirectoryPermission]
    queryset = Directory.objects.none()
    filterset_fields = ["is_hierarchical", "criticality_level", "is_system"]
    search_fields = ["code", "name", "description"]
    ordering_fields = ["code", "name", "criticality_level", "created_at"]

    def get_queryset(self):
        qs = (
            Directory.objects.alive()
            .select_related("owner")
            .prefetch_related("attributes", "access_rules__role")
        )
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        if not is_admin(self.request.user):
            raise PermissionDenied("Создавать справочники может только администратор")
        directory = serializer.save(owner=serializer.validated_data.get("owner") or self.request.user)
        log_action(
            actor=self.request.user,
            action="create",
            entity_type="directory",
            entity_id=directory.id,
            after=directory_snapshot(directory),
            request=self.request,
        )

    def perform_update(self, serializer):
        before = directory_snapshot(serializer.instance)
        directory = serializer.save()
        log_action(
            actor=self.request.user,
            action="update",
            entity_type="directory",
            entity_id=directory.id,
            before=before,
            after=directory_snapshot(directory),
            request=self.request,
        )

    def perform_destroy(self, instance):
        before = directory_snapshot(instance)
        instance.soft_delete()
        log_action(
            actor=self.request.user,
            action="delete",
            entity_type="directory",
            entity_id=instance.id,
            before=before,
            request=self.request,
        )

    @action(detail=True, methods=["post"], url_path="validate")
    def validate_directory(self, request, pk=None):
        from apps.quality.services import run_validation

        directory = self.get_object()
        run = run_validation(directory, actor=request.user)
        return Response(
            {
                "run_id": run.id,
                "status": run.status,
                "records_checked": run.records_checked,
                "issues_count": run.issues_count,
            }
        )

    @action(detail=True, methods=["post"], url_path="find-duplicates")
    def find_duplicates(self, request, pk=None):
        from apps.quality.services import find_duplicates

        directory = self.get_object()
        created = find_duplicates(directory)
        return Response({"created": created})

    @action(detail=True, methods=["get", "post"], url_path="access")
    def access(self, request, pk=None):
        directory = self.get_object()
        if request.method == "GET":
            rules = directory.access_rules.select_related("role")
            return Response(DirectoryAccessSerializer(rules, many=True).data)
        if not user_can(request.user, directory, "admin"):
            return Response(
                {"detail": "Недостаточно прав"}, status=status.HTTP_403_FORBIDDEN
            )
        serializer = DirectoryAccessSerializer(data={**request.data, "directory": directory.id})
        serializer.is_valid(raise_exception=True)
        rule = serializer.save()
        return Response(
            DirectoryAccessSerializer(rule).data, status=status.HTTP_201_CREATED
        )


class DirectoryAttributeViewSet(viewsets.ModelViewSet):
    serializer_class = DirectoryAttributeSerializer
    permission_classes = [IsAuthenticated, DirectoryPermission]
    queryset = DirectoryAttribute.objects.none()
    filterset_fields = ["directory", "data_type", "is_required", "is_searchable"]
    search_fields = ["code", "name"]
    ordering_fields = ["sort_order", "code"]

    def get_queryset(self):
        qs = DirectoryAttribute.objects.select_related("directory", "ref_directory")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        directory = serializer.validated_data["directory"]
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав для изменения справочника")
        attribute = serializer.save()
        log_action(
            actor=self.request.user,
            action="create",
            entity_type="attribute",
            entity_id=attribute.id,
            after={"code": attribute.code, "directory": directory.code},
            request=self.request,
        )

    def perform_update(self, serializer):
        attribute = serializer.save()
        log_action(
            actor=self.request.user,
            action="update",
            entity_type="attribute",
            entity_id=attribute.id,
            after={"code": attribute.code, "directory": attribute.directory.code},
            request=self.request,
        )


class RecordViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, DirectoryPermission]
    queryset = Record.objects.none()
    filterset_fields = ["directory", "status", "parent", "depth"]
    search_fields = ["code", "name"]
    ordering_fields = ["code", "name", "updated_at", "version"]

    def get_queryset(self):
        qs = (
            Record.objects.alive()
            .select_related("directory", "parent", "created_by", "updated_by", "approved_by")
        )
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return RecordWriteSerializer
        if self.action == "list":
            return RecordListSerializer
        return RecordDetailSerializer

    def perform_create(self, serializer):
        directory = serializer.validated_data["directory"]
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав для изменения справочника")
        record = serializer.save(created_by=self.request.user, updated_by=self.request.user)
        save_record(record, actor=self.request.user, request=self.request)
        log_action(
            actor=self.request.user,
            action="create",
            entity_type="record",
            entity_id=record.id,
            after=record_snapshot(record),
            request=self.request,
        )

    def perform_update(self, serializer):
        before = record_snapshot(serializer.instance)
        record = serializer.save(updated_by=self.request.user)
        if before["status"] == Record.Status.APPROVED:
            record.status = Record.Status.REVIEW
        save_record(record, actor=self.request.user, request=self.request)
        if record.status == Record.Status.REVIEW:
            record.save(update_fields=["status", "updated_at"])
        log_action(
            actor=self.request.user,
            action="update",
            entity_type="record",
            entity_id=record.id,
            before=before,
            after=record_snapshot(record),
            request=self.request,
        )

    def perform_destroy(self, instance):
        before = record_snapshot(instance)
        with transaction.atomic():
            instance.soft_delete()
            instance.attribute_values.all().delete()
        log_action(
            actor=self.request.user,
            action="delete",
            entity_type="record",
            entity_id=instance.id,
            before=before,
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        record = self.get_object()
        record = approve_record(
            record,
            actor=request.user,
            request=request,
            reason=request.data.get("reason", ""),
        )
        return Response(RecordDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        record = self.get_object()
        record = archive_record(record, actor=request.user, request=request)
        return Response(RecordDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="submit")
    def submit(self, request, pk=None):
        record = self.get_object()
        record = submit_for_review(record, actor=request.user, request=request)
        return Response(RecordDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        record = self.get_object()
        versions = record.versions.select_related("changed_by")
        return Response(RecordVersionSerializer(versions, many=True).data)


class RecordLinkViewSet(viewsets.ModelViewSet):
    serializer_class = RecordLinkSerializer
    permission_classes = [IsAuthenticated, DirectoryPermission]
    queryset = RecordLink.objects.none()
    filterset_fields = ["source", "target", "link_type"]

    def get_queryset(self):
        qs = RecordLink.objects.select_related("source", "target")
        if is_admin(self.request.user):
            return qs
        directory_ids = accessible_directories(self.request.user).values("id")
        return qs.filter(
            source__directory_id__in=directory_ids,
            target__directory_id__in=directory_ids,
        )
