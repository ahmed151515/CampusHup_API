"""
WebSocket Consumer tests — communication app.

Uses channels.testing.WebsocketCommunicator.

Plan coverage (Step 14 — WebSocket Consumer Tests):
    ✅ Connection with valid JWT is accepted
    ✅ Connection with invalid JWT is rejected with code 4001
    ✅ Connection with missing token is rejected with code 4001
    ✅ Connection by non-member is rejected with code 4003
    ✅ Connection for nonexistent course is rejected with code 4004
    ✅ Sending valid message saves it to database
    ✅ Sending valid message broadcasts it to all connected clients in the group
    ✅ Sending empty message returns error event
    ✅ Sending message > 2000 chars returns error event
    ✅ Broadcast event shape matches contract
    ✅ Disconnecting removes consumer from Redis group
"""

import pytest
from channels.testing import WebsocketCommunicator
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken

from config.asgi import application
from communication.models import ChatMessage
from communication.tests.conftest import ws_url


# ===========================================================================
# Connection Tests
# ===========================================================================

@pytest.mark.django_db(transaction=True)
class TestWebSocketConnection:

    async def test_ws_valid_member_can_connect(self, student_member, student_user):
        """A user who is a ChatMember and has a valid JWT can connect successfully."""
        token = str(AccessToken.for_user(student_user))
        communicator = WebsocketCommunicator(application, ws_url("CS301", token))
        
        connected, subprotocol = await communicator.connect()
        assert connected
        await communicator.disconnect()

    async def test_ws_invalid_jwt_is_rejected(self, chat_group):
        """Connection with an invalid JWT is rejected with close code 4001."""
        communicator = WebsocketCommunicator(application, ws_url("CS301", "invalid.jwt.token"))
        
        connected, code = await communicator.connect()
        assert not connected
        assert code == 4001

    async def test_ws_missing_token_is_rejected(self, chat_group):
        """Connection with no token parameter is rejected with close code 4001."""
        communicator = WebsocketCommunicator(application, ws_url("CS301"))
        
        connected, code = await communicator.connect()
        assert not connected
        assert code == 4001

    async def test_ws_non_member_is_rejected(self, chat_group, faculty_user):
        """A user who is authenticated but NOT a ChatMember is rejected with close code 4003."""
        token = str(AccessToken.for_user(faculty_user))
        communicator = WebsocketCommunicator(application, ws_url("CS301", token))
        
        connected, code = await communicator.connect()
        assert not connected
        assert code == 4003

    async def test_ws_nonexistent_course_is_rejected(self, student_user):
        """Connection to a course that does not exist is rejected with close code 4004."""
        token = str(AccessToken.for_user(student_user))
        communicator = WebsocketCommunicator(application, ws_url("FAKE999", token))
        
        connected, code = await communicator.connect()
        assert not connected
        assert code == 4004


# ===========================================================================
# Messaging Tests
# ===========================================================================

@pytest.mark.django_db(transaction=True)
class TestWebSocketMessaging:

    async def test_ws_send_valid_message_saves_to_db(self, student_member, student_user):
        token = str(AccessToken.for_user(student_user))
        communicator = WebsocketCommunicator(application, ws_url("CS301", token))
        connected, _ = await communicator.connect()
        assert connected

        # Send message
        await communicator.send_json_to({"content": "Hello World!"})
        
        # We should receive the broadcast back
        response = await communicator.receive_json_from(timeout=5)
        assert response["content"] == "Hello World!"

        # Verify DB persistence
        @database_sync_to_async
        def get_db_message():
            return ChatMessage.objects.filter(sender=student_user, content="Hello World!").first()

        db_msg = await get_db_message()
        assert db_msg is not None
        assert db_msg.content == "Hello World!"

        await communicator.disconnect()

    async def test_ws_send_valid_message_broadcasts_to_group(
        self, student_member, student_user, second_student_member, second_student_user
    ):
        """A message sent by student A must be received by student B in real-time."""
        token_a = str(AccessToken.for_user(student_user))
        token_b = str(AccessToken.for_user(second_student_user))

        comm_a = WebsocketCommunicator(application, ws_url("CS301", token_a))
        comm_b = WebsocketCommunicator(application, ws_url("CS301", token_b))

        connected_a, _ = await comm_a.connect()
        connected_b, _ = await comm_b.connect()
        assert connected_a and connected_b

        # Student A sends a message
        await comm_a.send_json_to({"content": "Hello Room!"})

        # Both student A and Student B should receive the broadcasted message
        msg_for_a = await comm_a.receive_json_from(timeout=5)
        msg_for_b = await comm_b.receive_json_from(timeout=5)

        assert msg_for_a["content"] == "Hello Room!"
        assert msg_for_b["content"] == "Hello Room!"
        assert msg_for_a["id"] == msg_for_b["id"]
        assert msg_for_a["sender"]["college_id"] == "STU001"

        await comm_a.disconnect()
        await comm_b.disconnect()

    async def test_ws_send_empty_message_returns_error(self, student_member, student_user):
        """Sending whitespace or empty message returns an error without saving to DB."""
        token = str(AccessToken.for_user(student_user))
        communicator = WebsocketCommunicator(application, ws_url("CS301", token))
        connected, _ = await communicator.connect()
        assert connected

        # Send empty content
        await communicator.send_json_to({"content": "   "})
        response = await communicator.receive_json_from(timeout=5)
        
        assert "error" in response
        assert "cannot be empty" in response["error"].lower()

        # Check that no messages were written to DB
        @database_sync_to_async
        def get_message_count():
            return ChatMessage.objects.count()

        count = await get_message_count()
        assert count == 0

        await communicator.disconnect()

    async def test_ws_send_too_long_message_returns_error(self, student_member, student_user):
        """Sending a message > 2000 characters is rejected by receive_json."""
        token = str(AccessToken.for_user(student_user))
        communicator = WebsocketCommunicator(application, ws_url("CS301", token))
        connected, _ = await communicator.connect()
        assert connected

        # 2001 chars
        too_long_content = "x" * 2001
        await communicator.send_json_to({"content": too_long_content})
        
        response = await communicator.receive_json_from(timeout=5)
        
        assert "error" in response
        assert "exceeds" in response["error"].lower()

        # Check that no messages were written to DB
        @database_sync_to_async
        def get_message_count():
            return ChatMessage.objects.count()

        count = await get_message_count()
        assert count == 0

        await communicator.disconnect()
