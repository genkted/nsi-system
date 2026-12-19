from django.db.models import Q
from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import log_action
from apps.common.permissions import accessible_directories, is_admin, user_can
from apps.directories.models import Directory

from .models import DuplicateCandidate, QualityRule, ValidationIssue, ValidationRun
from .serializers import (
    DuplicateCandidateSerializer,
    QualityRuleSerializer,
    ValidationIssueSerializer,
    ValidationRunSerializer,
)
from .services import (
    merge_duplicate,
    reject_duplicate,
    run_validation,
)


class QualityRuleViewSet(viewsets.ModelViewSet):
    serializer_class = QualityRuleSerializer
    permission_classes = [IsAuthenticated]
    queryset = QualityRule.objects.none()
    filterset_fields = ["directory", "rule_type", "severity", "is_active"]
    search_fields = ["code", "name"]
    ordering_fields = ["code", "severity", "created_at"]

    def get_queryset(self):
        qs = QualityRule.objects.select_related("directory", "attribute")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            Q(directory__isnull=True)
            | Q(directory_id__in=accessible_directories(self.request.user).values("id"))
        )

    def _check_edit(self, directory):
        if directory is None:
            if not is_admin(self.request.user):
                raise PermissionDenied("Глобальные правила может менять администратор")
            return
        if not user_can(self.request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав для справочника")

    def perform_create(self, serializer):
        directory = serializer.validated_data.get("directory")
        self._check_edit(directory)
        rule = serializer.save(created_by=self.request.user)
        log_action(
            actor=self.request.user,
            action="create",
            entity_type="quality_rule",
            entity_id=rule.id,
            after={"code": rule.code, "rule_type": rule.rule_type},
            request=self.request,
        )

    def perform_update(self, serializer):
        self._check_edit(serializer.validated_data.get("directory", serializer.instance.directory))
        serializer.save()

    def perform_destroy(self, instance):
        self._check_edit(instance.directory)
        instance.delete()


class ValidationRunViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ValidationRunSerializer
    permission_classes = [IsAuthenticated]
    queryset = ValidationRun.objects.none()
    filterset_fields = ["directory", "status", "trigger"]
    ordering_fields = ["started_at"]

    def get_queryset(self):
        qs = ValidationRun.objects.select_related("directory", "triggered_by")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def create(self, request, *args, **kwargs):
        directory_id = request.data.get("directory")
        if not directory_id:
            raise ValidationError({"directory": "Обязательное поле"})
        try:
            directory = Directory.objects.alive().get(pk=directory_id)
        except Directory.DoesNotExist:
            raise ValidationError({"directory": "Справочник не найден"})
        if not user_can(request.user, directory, "edit"):
            raise PermissionDenied("Недостаточно прав для запуска проверки")
        run = run_validation(
            directory,
            actor=request.user,
            trigger=request.data.get("trigger", "manual"),
        )
        return Response(
            ValidationRunSerializer(run).data, status=status.HTTP_201_CREATED
        )


class ValidationIssueViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ValidationIssueSerializer
    permission_classes = [IsAuthenticated]
    queryset = ValidationIssue.objects.none()
    filterset_fields = ["run", "record", "rule", "severity", "status"]
    search_fields = ["message", "record__code", "record__name"]
    ordering_fields = ["created_at", "severity"]

    def get_queryset(self):
        qs = ValidationIssue.objects.select_related("record", "rule", "run")
        directory_id = self.request.query_params.get("directory")
        if directory_id:
            qs = qs.filter(record__directory_id=directory_id)
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            record__directory_id__in=accessible_directories(self.request.user).values("id")
        )

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        issue = self.get_object()
        if not user_can(request.user, issue.record.directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        issue.status = ValidationIssue.Status.RESOLVED
        issue.resolved_by = request.user
        issue.resolved_at = timezone.now()
        issue.save(update_fields=["status", "resolved_by", "resolved_at"])
        return Response(ValidationIssueSerializer(issue).data)


class DuplicateCandidateViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = DuplicateCandidateSerializer
    permission_classes = [IsAuthenticated]
    queryset = DuplicateCandidate.objects.none()
    filterset_fields = ["directory", "status"]
    ordering_fields = ["score", "created_at"]

    def get_queryset(self):
        qs = DuplicateCandidate.objects.select_related(
            "directory", "record_a", "record_b"
        )
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            directory_id__in=accessible_directories(self.request.user).values("id")
        )

    @action(detail=True, methods=["post"])
    def merge(self, request, pk=None):
        candidate = self.get_object()
        if not user_can(request.user, candidate.directory, "approve"):
            raise PermissionDenied("Требуется право утверждения")
        merge_duplicate(candidate, actor=request.user, request=request)
        return Response(DuplicateCandidateSerializer(candidate).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        candidate = self.get_object()
        if not user_can(request.user, candidate.directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        reject_duplicate(candidate, actor=request.user)
        return Response(DuplicateCandidateSerializer(candidate).data)
