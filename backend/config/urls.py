from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.accounts.views import AuthTokenView, LogoutView, MeView
from apps.common.views import StatsView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", AuthTokenView.as_view(), name="auth-login"),
    path("api/auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("api/auth/me/", MeView.as_view(), name="auth-me"),
    path("api/stats/", StatsView.as_view(), name="stats"),
    path("api/", include("apps.directories.urls")),
    path("api/quality/", include("apps.quality.urls")),
    path("api/", include("apps.imports.urls")),
    path("api/", include("apps.integration.urls")),
    path("api/audit/", include("apps.audit.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
