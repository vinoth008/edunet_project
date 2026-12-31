from django.urls import path

from .views import BatteryDigitalTwinView, BatteryPredictView, BatteryReportHistoryView

urlpatterns = [
    path("predict/", BatteryPredictView.as_view(), name="battery-predict"),
    path("digital-twin/", BatteryDigitalTwinView.as_view(), name="battery-digital-twin"),
    path("reports/<uuid:vehicle_id>/", BatteryReportHistoryView.as_view(), name="battery-reports"),
]
