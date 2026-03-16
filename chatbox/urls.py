from django.urls import path

from .views import (
    ConversationListView,
    ConversationRoomView,
    MessageListAjaxView,
    SendMessageAjaxView,
    StartConversationView,
)

app_name = "chatbox"

urlpatterns = [
    path("", ConversationListView.as_view(), name="list"),
    path("start/<int:gig_id>/", StartConversationView.as_view(), name="start"),
    path("room/<int:pk>/", ConversationRoomView.as_view(), name="room"),
    path("room/<int:pk>/messages/", MessageListAjaxView.as_view(), name="messages"),
    path("room/<int:pk>/send/", SendMessageAjaxView.as_view(), name="send"),
]
