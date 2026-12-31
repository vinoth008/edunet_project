from django.urls import path

from .views import ChargingRecommendView, ChargingSessionListView, ChargingSessionView

urlpatterns = [
    path("recommend/", ChargingRecommendView.as_view(), name="charging-recommend"),
    path("sessions/", ChargingSessionView.as_view(), name="charging-sessions-create"),
    path("sessions/<uuid:vehicle_id>/", ChargingSessionListView.as_view(), name="charging-sessions-list"),
]
