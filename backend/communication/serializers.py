from rest_framework import serializers

from .models import ChatGroup, ChatMessage


class SenderSerializer(serializers.Serializer):
    """Lightweight user representation embedded in message payloads."""

    college_id = serializers.CharField()
    full_name = serializers.SerializerMethodField()

    def get_full_name(self, user) -> str:
        return f"{user.first_name} {user.last_name}".strip() or user.college_id


class ChatGroupSerializer(serializers.ModelSerializer):
    """Course chat-group listing (used by the REST discovery endpoint)."""

    course_code = serializers.CharField(source="course.course_code", read_only=True)
    course_name = serializers.CharField(source="course.course_name", read_only=True)

    class Meta:
        model = ChatGroup
        fields = ["id", "course_code", "course_name"]


class ChatMessageSerializer(serializers.ModelSerializer):
    """Full message representation — shared by REST and WebSocket consumers."""

    sender = SenderSerializer(read_only=True)

    class Meta:
        model = ChatMessage
        fields = ["id", "content", "sender", "created_at"]
        read_only_fields = ["id", "sender", "created_at"]
