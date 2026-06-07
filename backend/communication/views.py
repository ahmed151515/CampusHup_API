from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.pagination import PageNumberPagination
from .models import ChatGroup, ChatMessage
from .serializers import ChatGroupSerializer, ChatMessageSerializer

_COURSE_CODE_PARAM = OpenApiParameter(
    name="course_code",
    location=OpenApiParameter.PATH,
    description="The unique code of the course (e.g. CS301).",
    required=True,
    type=OpenApiTypes.STR,
)


@extend_schema(
    summary="List my course chat groups",
    description=(
        "Returns all course chat groups the authenticated user belongs to. "
        "**Access:** Any authenticated user."
    ),
    responses={200: ChatGroupSerializer(many=True)},
    tags=["Chat"],
)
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


@extend_schema(
    summary="List messages for a course chat group",
    description=(
        "Returns paginated messages (newest first) for the given course's chat group. "
        "**Access:** Only members of that chat group."
    ),
    parameters=[_COURSE_CODE_PARAM],
    responses={
        200: ChatMessageSerializer(many=True),
        403: OpenApiResponse(description="Not a member of this group."),
        404: OpenApiResponse(description="Course or group not found."),
    },
    tags=["Chat"],
)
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
