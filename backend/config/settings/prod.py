from .base import *
import dj_database_url

DEBUG = False

ALLOWED_HOSTS = ["*"]  # change later
CSRF_TRUSTED_ORIGINS = ["https://campus-hup-api--ahmedarafa20044.replit.app"]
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
]

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": getenv("REDIS_URL"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "TIMEOUT": 60,
    }
}


STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Prod: Redis-backed channel layer (uses same REDIS_URL as the cache)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [getenv("REDIS_URL", "redis://127.0.0.1:6379")],
        },
    }
}

# Prod: restrict CORS to known front-end origins
# CORS_ALLOWED_ORIGINS = [
#     "https://campus-hup-api--ahmedarafa20044.replit.app",
# ]
CORS_ALLOW_ALL_ORIGINS = True
