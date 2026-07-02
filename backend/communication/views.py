from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from .models import ChatGroup, ChatMessage
from .serializers import ChatGroupSerializer, ChatMessageSerializer
from .docs import chat_group_list_schema, chat_message_list_schema


@chat_group_list_schema
class ChatGroupListView(generics.ListAPIView):
    """
    GET /api/v1/chat/
    Returns all chat groups the current user is a member of.
    """

    serializer_class = ChatGroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            ChatGroup.objects.filter(members__user=self.request.user)
            .select_related("course")
            .order_by("course__course_code")
        )


class ChatMessagePagination(PageNumberPagination):
    page_size = 50


@chat_message_list_schema
class ChatMessageListView(generics.ListAPIView):
    """
    GET /api/v1/chat/<course_code>/messages/
    Returns paginated messages for the course, newest first.
    Only members of that group may access this endpoint.
    """

    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = ChatMessagePagination

    def get_queryset(self):
        course_code = self.kwargs["course_code"]
        group = get_object_or_404(ChatGroup, course__course_code=course_code)

        # Membership gate — raises 403 so DRF handles it cleanly
        if not group.members.filter(user=self.request.user).exists():
            raise PermissionDenied("You are not a member of this chat group.")

        return (
            ChatMessage.objects.filter(group=group)
            .select_related("sender")
            .order_by("-created_at")
        )
