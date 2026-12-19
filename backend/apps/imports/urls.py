from rest_framework.routers import DefaultRouter

from .views import ExportJobViewSet, ImportJobViewSet, MappingProfileViewSet

router = DefaultRouter()
router.register("mapping-profiles", MappingProfileViewSet, basename="mapping-profile")
router.register("import-jobs", ImportJobViewSet, basename="import-job")
router.register("export-jobs", ExportJobViewSet, basename="export-job")

urlpatterns = router.urls
