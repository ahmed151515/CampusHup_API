from django.core.validators import MaxLengthValidator, MinLengthValidator
from django.db import models
from django.conf import settings


class ChatGroup(models.Model):
    """One chat group per course — created automatically via signal."""

    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="chat_group",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Chat Group"
        verbose_name_plural = "Chat Groups"

    def __str__(self) -> str:
        return f"ChatGroup({self.course.course_code})"


class ChatMember(models.Model):
    """Membership record — users can only read/send messages if they are members."""

    group = models.ForeignKey(
        ChatGroup,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_memberships",
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("group", "user")
        indexes = [
            models.Index(fields=["group", "user"]),
        ]
        verbose_name = "Chat Member"
        verbose_name_plural = "Chat Members"

    def __str__(self) -> str:
        return f"ChatMember(group={self.group_id}, user={self.user_id})"


class ChatMessage(models.Model):
    """A single message inside a course chat group."""

    group = models.ForeignKey(
        ChatGroup,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
    )
    content = models.TextField(
        validators=[
            MinLengthValidator(1),
            MaxLengthValidator(2000),
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["group", "-created_at"]),
        ]
        ordering = ["-created_at"]
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"

    def __str__(self) -> str:
        return f"ChatMessage(group={self.group_id}, sender={self.sender_id})"
