from django.urls import path
from .views import ChatGroupListView, ChatMessageListView

app_name = "communication"

urlpatterns = [
    path("", ChatGroupListView.as_view(), name="group-list"),
    path("<str:course_code>/messages/", ChatMessageListView.as_view(), name="message-list"),
]
