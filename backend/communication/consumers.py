"""
WebSocket consumer for real-time course chat.

Connection URL:
    ws://host/ws/chat/<course_code>/?token=<access_token>

Flow
----
connect()
    1. Read course_code from URL route kwargs.
    2. Reject if not authenticated (AnonymousUser).
    3. Reject if no ChatGroup exists for the course.
    4. Reject if the user is not a ChatMember of that group.
    5. Join the Redis channel group.
    6. Accept the connection.

receive_json(content)
    Expects: {"content": "<message text>"}
    1. Validate payload (non-empty content).
    2. Persist ChatMessage to DB.
    3. Serialize with ChatMessageSerializer.
    4. Broadcast event to Redis channel group.

chat_message(event)
    Forward the event payload to the connected WebSocket client.

disconnect()
    Leave the Redis channel group.
"""

import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth.models import AnonymousUser


class ChatConsumer(AsyncJsonWebsocketConsumer):
    # ------------------------------------------------------------------ #
    # Helpers                                                             #
    # ------------------------------------------------------------------ #

    @database_sync_to_async
    def _get_group(self, course_code: str):
        """Return the ChatGroup for the given course_code, or None if not found."""
        from communication.models import ChatGroup

        try:
            return ChatGroup.objects.get(course__course_code=course_code)
        except ChatGroup.DoesNotExist:
            return None

    @database_sync_to_async
    def _is_member(self, group, user) -> bool:
        """Return True if the user is a ChatMember of the group."""
        return group.members.filter(user=user).exists()

    @database_sync_to_async
    def _save_message(self, group, user, content: str):
        """Persist a ChatMessage and return the serialized dict."""
        from communication.models import ChatMessage
        from communication.serializers import ChatMessageSerializer

        msg = ChatMessage.objects.create(group=group, sender=user, content=content)
        # Re-fetch with select_related so the serializer can access sender fields
        msg = ChatMessage.objects.select_related("sender").get(pk=msg.pk)
        return ChatMessageSerializer(msg).data

    # ------------------------------------------------------------------ #
    # connect                                                              #
    # ------------------------------------------------------------------ #

    async def connect(self):
        self.course_code = self.scope["url_route"]["kwargs"]["course_code"]
        self.channel_group_name = f"chat_{self.course_code}"
        user = self.scope.get("user")

        # 1 — authentication
        if isinstance(user, AnonymousUser) or user is None:
            await self.close(code=4001)
            return

        # 2 — group existence (4004 if course/group not found)
        self.group = await self._get_group(self.course_code)
        if self.group is None:
            await self.close(code=4004)
            return

        # 3 — membership check (4003 if not a member)
        if not await self._is_member(self.group, user):
            await self.close(code=4003)
            return

        # 4 — join group
        await self.channel_layer.group_add(self.channel_group_name, self.channel_name)

        # 5 — accept
        await self.accept()

    # ------------------------------------------------------------------ #
    # disconnect                                                           #
    # ------------------------------------------------------------------ #

    async def disconnect(self, close_code):
        if hasattr(self, "channel_group_name"):
            await self.channel_layer.group_discard(
                self.channel_group_name, self.channel_name
            )

    # ------------------------------------------------------------------ #
    # receive_json                                                         #
    # ------------------------------------------------------------------ #

    async def receive_json(self, content, **kwargs):
        message_text = (content.get("content") or "").strip()
        if not message_text:
            await self.send_json({"error": "Message content cannot be empty."})
            return

        if len(message_text) > 2000:
            await self.send_json({"error": "Message exceeds maximum length of 2000 characters."})
            return

        user = self.scope["user"]
        serialized = await self._save_message(self.group, user, message_text)

        # Broadcast to all members in the Redis channel group
        await self.channel_layer.group_send(
            self.channel_group_name,
            {
                "type": "chat_message",
                "message": serialized,
            },
        )

    # ------------------------------------------------------------------ #
    # chat_message  (Redis group event handler)                            #
    # ------------------------------------------------------------------ #

    async def chat_message(self, event):
        """Forward the broadcasted message to this WebSocket client."""
        await self.send_json(event["message"])
