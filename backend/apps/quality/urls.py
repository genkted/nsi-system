from rest_framework.routers import DefaultRouter

from .views import (
    DuplicateCandidateViewSet,
    QualityRuleViewSet,
    ValidationIssueViewSet,
    ValidationRunViewSet,
)

router = DefaultRouter()
router.register("rules", QualityRuleViewSet, basename="quality-rule")
router.register("runs", ValidationRunViewSet, basename="validation-run")
router.register("issues", ValidationIssueViewSet, basename="validation-issue")
router.register("duplicates", DuplicateCandidateViewSet, basename="duplicate")

urlpatterns = router.urls
