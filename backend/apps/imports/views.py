from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from apps.common.permissions import accessible_directories, is_admin, user_can

from .models import ExportJob, ImportJob, MappingProfile
from .serializers import ExportJobSerializer, ImportJobSerializer, MappingProfileSerializer
from .tasks import run_export_job, run_import_job


class MappingProfileViewSet(viewsets.ModelViewSet):
    serializer_class = MappingProfileSerializer
    permission_classes = [IsAuthenticated]
    queryset = MappingProfile.objects.none()
    filterset_fields = ["directory", "source_type"]
    search_fields = ["name"]

    def get_queryset(self):
        qs = MappingProfile.objects.select_related("directory")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        directory = serializer.validated_data["directory"]
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        serializer.save(created_by=self.request.user)


class ImportJobViewSet(viewsets.ModelViewSet):
    serializer_class = ImportJobSerializer
    permission_classes = [IsAuthenticated]
    queryset = ImportJob.objects.none()
    filterset_fields = ["directory", "status", "dry_run"]
    ordering_fields = ["created_at"]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        qs = ImportJob.objects.select_related("directory", "created_by", "profile")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        directory = serializer.validated_data["directory"]
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        job = serializer.save(created_by=self.request.user, status=ImportJob.Status.QUEUED)
        run_import_job.delay(job.id)
        job.refresh_from_db()

    def perform_destroy(self, instance):
        instance.source_file.delete(save=False)
        if instance.report_file:
            instance.report_file.delete(save=False)
        instance.delete()


class ExportJobViewSet(viewsets.ModelViewSet):
    serializer_class = ExportJobSerializer
    permission_classes = [IsAuthenticated]
    queryset = ExportJob.objects.none()
    filterset_fields = ["directory", "status", "format"]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        qs = ExportJob.objects.select_related("directory", "created_by")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        directory = serializer.validated_data["directory"]
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        job = serializer.save(created_by=self.request.user, status=ExportJob.Status.QUEUED)
        run_export_job.delay(job.id)
        job.refresh_from_db()

    def perform_destroy(self, instance):
        if instance.file:
            instance.file.delete(save=False)
        instance.delete()
