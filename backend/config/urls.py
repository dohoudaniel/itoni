from django.conf import settings
from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path


def build_urlpatterns(admin_path: str) -> list[URLPattern | URLResolver]:
    """Admin is routed only when admin_path is set (see settings.admin_path): off in production."""
    patterns: list[URLPattern | URLResolver] = [
        # /healthz is answered by config.health.HealthCheckMiddleware, before host checks.
        path("api/", include("instructions.api.urls")),
    ]
    if admin_path:
        patterns.insert(0, path(f"{admin_path}/", admin.site.urls))
    return patterns


urlpatterns = build_urlpatterns(settings.ADMIN_PATH)
