"""
JWT WebSocket middleware.

Reads the token from the WebSocket query-string:
    ws://host/ws/chat/CS301/?token=<access_token>

Validates it using SimpleJWT, loads the User, and stores the user
in ``scope["user"]``.  Unauthenticated connections receive
scope["user"] = AnonymousUser(); the consumer is responsible for
enforcing membership.

Responsibilities of this middleware:
    ✔ Read token from query string
    ✔ Validate token
    ✔ Load user
    ✔ Set scope["user"]

NOT responsible for:
    ✗ Checking membership
    ✗ Checking permissions
    ✗ Checking course access
"""

from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import AccessToken


@database_sync_to_async
def _get_user(token_key: str):
    """Validate the access token and return the corresponding User or None."""
    from django.contrib.auth import get_user_model

    User = get_user_model()
    try:
        validated = AccessToken(token_key)
        college_id = validated["college_id"]
        return User.objects.get(college_id=college_id)
    except (InvalidToken, TokenError, User.DoesNotExist, KeyError):
        return None


class JWTAuthMiddleware:
    """ASGI middleware that authenticates WebSocket connections via JWT."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        # Only process WebSocket connections
        if scope["type"] == "websocket":
            query_string = scope.get("query_string", b"").decode()
            params = parse_qs(query_string)
            token_list = params.get("token", [])

            if token_list:
                user = await _get_user(token_list[0])
                scope["user"] = user if user is not None else AnonymousUser()
            else:
                scope["user"] = AnonymousUser()

        return await self.app(scope, receive, send)


def JWTAuthMiddlewareStack(app):
    """Convenience wrapper — use this in asgi.py instead of the raw class."""
    return JWTAuthMiddleware(app)
