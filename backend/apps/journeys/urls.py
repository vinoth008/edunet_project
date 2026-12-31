from django.urls import path

from .views import JourneyHistoryView, JourneyPlanView, V2VMatchView

urlpatterns = [
    path("plan/", JourneyPlanView.as_view(), name="journey-plan"),
    path("v2v-match/", V2VMatchView.as_view(), name="journey-v2v-match"),
    path("<uuid:vehicle_id>/", JourneyHistoryView.as_view(), name="journey-history"),
]
