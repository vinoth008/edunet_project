from django.contrib import admin
from django.db import connection
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.registry import ModelRegistry


class HealthView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "ev-intelligence-api"})


class ReadyView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False
        ml = ModelRegistry.status()
        return Response({"database": db_ok, "ml_registry": ml, "ready": db_ok and ml["all_loaded"]})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthView.as_view(), name="health"),
    path("api/v1/ready/", ReadyView.as_view(), name="ready"),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.vehicles.urls")),
    path("api/v1/battery/", include("apps.battery.urls")),
    path("api/v1/charging/", include("apps.charging.urls")),
    path("api/v1/maintenance/", include("apps.maintenance.urls")),
    path("api/v1/journeys/", include("apps.journeys.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/assistant/", include("apps.assistant.urls")),
]
