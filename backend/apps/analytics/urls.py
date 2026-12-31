from django.urls import path

from .views import AdminOverviewView, DriverAnalyzeView, DriverHistoryView, SustainabilityView

urlpatterns = [
    path("driver/analyze/", DriverAnalyzeView.as_view(), name="driver-analyze"),
    path("driver/<uuid:vehicle_id>/", DriverHistoryView.as_view(), name="driver-history"),
    path("sustainability/<uuid:vehicle_id>/", SustainabilityView.as_view(), name="sustainability"),
    path("admin/overview/", AdminOverviewView.as_view(), name="admin-overview"),
]
