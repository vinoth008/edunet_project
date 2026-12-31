from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlertListView, AlertMarkReadView, VehicleViewSet

router = DefaultRouter()
router.register(r"vehicles", VehicleViewSet, basename="vehicle")

urlpatterns = [
    path("", include(router.urls)),
    path("alerts/", AlertListView.as_view(), name="alerts-list"),
    path("alerts/<uuid:pk>/read/", AlertMarkReadView.as_view(), name="alert-mark-read"),
]
