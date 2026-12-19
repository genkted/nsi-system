from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import accessible_directories
from apps.common.serializers import StatsSerializer


class StatsView(APIView):
    """Сводка для дашборда."""

    serializer_class = StatsSerializer

    def get(self, request):
        from apps.audit.models import AuditLog
        from apps.directories.models import Record
        from apps.quality.models import DuplicateCandidate, ValidationIssue

        directories = accessible_directories(request.user)
        records = Record.objects.alive().filter(directory__in=directories)
        issues = ValidationIssue.objects.filter(
            status="open", record__directory__in=directories
        )
        return Response(
            {
                "directories": directories.count(),
                "records": records.count(),
                "approved": records.filter(status="approved").count(),
                "in_review": records.filter(status="review").count(),
                "drafts": records.filter(status="draft").count(),
                "critical_issues": issues.filter(severity="critical").count(),
                "open_issues": issues.count(),
                "duplicates_pending": DuplicateCandidate.objects.filter(
                    status="pending", directory__in=directories
                ).count(),
                "audit_events_24h": AuditLog.objects.filter(
                    created_at__gte=self._day_ago()
                ).count(),
            }
        )

    @staticmethod
    def _day_ago():
        from django.utils import timezone
        from datetime import timedelta

        return timezone.now() - timedelta(days=1)
