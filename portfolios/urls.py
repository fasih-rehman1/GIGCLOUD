from django.urls import path

from .views import (
    FreelancerProfileDetailView,
    FreelancerProfileListView,
    FreelancerProfileUpdateView,
)

app_name = "portfolios"

urlpatterns = [
    path("me/edit/", FreelancerProfileUpdateView.as_view(), name="edit"),
    path("", FreelancerProfileListView.as_view(), name="list"),
    path("<int:pk>/", FreelancerProfileDetailView.as_view(), name="detail"),
]
