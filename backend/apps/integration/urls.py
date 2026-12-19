from rest_framework.routers import DefaultRouter

from .views import ApiClientViewSet, RecordUsageViewSet, WebhookViewSet

router = DefaultRouter()
router.register("usage", RecordUsageViewSet, basename="record-usage")
router.register("api-clients", ApiClientViewSet, basename="api-client")
router.register("webhooks", WebhookViewSet, basename="webhook")

urlpatterns = router.urls
