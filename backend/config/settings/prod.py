from .base import *
import dj_database_url

DEBUG = False

ALLOWED_HOSTS = [
    host.strip()
    for host in getenv("ALLOWED_HOSTS", "").split(",")
    if host.strip()
] or ["localhost", "127.0.0.1"]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
] or [
    "https://campus-hup-api--ahmedarafa20044.replit.app",
    "https://neon-speculoos-9799ac.netlify.app",
]
DATABASES = {
    "default": dj_database_url.parse(
        getenv("DATABASE_URL"), conn_max_age=600, conn_health_checks=True
    )
}
SPECTACULAR_SETTINGS["SERVERS"] = [
    {
        "url": "https://campus-hup-api--ahmedarafa20044.replit.app",
        "description": "Production",
    },
    {
        "url": "http://127.0.0.1:8000/",
        "description": "Local",
    },
]

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": getenv("REDIS_URL"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "TIMEOUT": 5000,
    }
}


STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Prod: Redis-backed channel layer (uses same REDIS_URL as the cache)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [
                {
                    "address": getenv("REDIS_URL", "redis://127.0.0.1:6379"),
                    "socket_timeout": 30,
                    "socket_connect_timeout": 10,
                    "retry_on_timeout": True,
                    "health_check_interval": 25,  # keeps the connection alive
                }
            ],
        },
    }
}

# Prod: restrict CORS to known front-end origins
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
] or ([FRONTEND_URL] if FRONTEND_URL else ["http://localhost:5173"])

# ---------------------------------------------------------------------------
# Logging (console-only for container / PaaS compatibility)
# ---------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} {message}",
            "style": "{",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
        "AI": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
