from django.urls import path

from .views import (
    BookingListView,
    BookingProposalCreateView,
    BookingReleaseView,
    BookingRespondView,
    BookingSubmitWorkView,
)

app_name = "bookings"

urlpatterns = [
    path("", BookingListView.as_view(), name="list"),
    path("proposal/<int:conversation_id>/", BookingProposalCreateView.as_view(), name="proposal"),
    path("<int:pk>/respond/", BookingRespondView.as_view(), name="respond"),
    path("<int:pk>/submit/", BookingSubmitWorkView.as_view(), name="submit"),
    path("<int:pk>/release/", BookingReleaseView.as_view(), name="release"),
]
