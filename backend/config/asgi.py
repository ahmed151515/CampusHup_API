"""
ASGI config for config project.

Architecture:
    WebSocket  →  JWTAuthMiddlewareStack  →  URLRouter  →  ChatConsumer
    HTTP       →  Django ASGI application
"""

import os

import django
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402
from communication.middleware import JWTAuthMiddlewareStack  # noqa: E402
from communication.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": get_asgi_application(),
        "websocket": JWTAuthMiddlewareStack(
            URLRouter(websocket_urlpatterns)
        ),
    }
)
