from rest_framework.routers import DefaultRouter

from .views import (
    DirectoryAttributeViewSet,
    DirectoryViewSet,
    RecordLinkViewSet,
    RecordViewSet,
)

router = DefaultRouter()
router.register("directories", DirectoryViewSet, basename="directory")
router.register("attributes", DirectoryAttributeViewSet, basename="attribute")
router.register("records", RecordViewSet, basename="record")
router.register("record-links", RecordLinkViewSet, basename="record-link")

urlpatterns = router.urls
