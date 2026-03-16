from django.urls import path

from .views import (
    GigContactEmailView,
    GigCreateView,
    GigDetailView,
    GigListView,
    GigUpdateView,
    MyGigListView,
)

app_name = "gigs"

urlpatterns = [
    path("", GigListView.as_view(), name="list"),
    path("my/", MyGigListView.as_view(), name="my"),
    path("create/", GigCreateView.as_view(), name="create"),
    path("<int:pk>/", GigDetailView.as_view(), name="detail"),
    path("<int:pk>/contact/", GigContactEmailView.as_view(), name="contact"),
    path("<int:pk>/edit/", GigUpdateView.as_view(), name="edit"),
]
