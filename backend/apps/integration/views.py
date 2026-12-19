from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from apps.common.permissions import accessible_directories, is_admin, user_can

from .models import ApiClient, RecordUsage, Webhook
from .serializers import ApiClientSerializer, RecordUsageSerializer, WebhookSerializer


class RecordUsageViewSet(viewsets.ModelViewSet):
    serializer_class = RecordUsageSerializer
    permission_classes = [IsAuthenticated]
    queryset = RecordUsage.objects.none()
    filterset_fields = ["record", "source_system", "period"]
    ordering_fields = ["last_used_at", "ref_count"]

    def get_queryset(self):
        qs = RecordUsage.objects.select_related("record")
        if is_admin(self.request.user):
            return qs
        return qs.filter(
            record__directory_id__in=accessible_directories(self.request.user).values("id")
        )

    def perform_create(self, serializer):
        record = serializer.validated_data["record"]
        if not user_can(self.request.user, record.directory, "edit"):
            raise PermissionDenied("Недостаточно прав")
        usage, _ = RecordUsage.objects.update_or_create(
            record=record,
            source_system=serializer.validated_data["source_system"],
            period=serializer.validated_data["period"],
            defaults={
                "ref_count": serializer.validated_data.get("ref_count", 0),
                "last_used_at": timezone.now(),
            },
        )
        serializer.instance = usage


class ApiClientViewSet(viewsets.ModelViewSet):
    queryset = ApiClient.objects.select_related("created_by")
    serializer_class = ApiClientSerializer
    permission_classes = [IsAdminUser]


class WebhookViewSet(viewsets.ModelViewSet):
    queryset = Webhook.objects.all()
    serializer_class = WebhookSerializer
    permission_classes = [IsAdminUser]
