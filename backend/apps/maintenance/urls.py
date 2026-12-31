from django.urls import path

from .views import MaintenanceHistoryView, MaintenancePredictView

urlpatterns = [
    path("predict/", MaintenancePredictView.as_view(), name="maintenance-predict"),
    path("reports/<uuid:vehicle_id>/", MaintenanceHistoryView.as_view(), name="maintenance-reports"),
]
