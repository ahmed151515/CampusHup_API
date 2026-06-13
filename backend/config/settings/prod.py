from .base import *
import dj_database_url

DEBUG = False

ALLOWED_HOSTS = ["*"]  # change later
CSRF_TRUSTED_ORIGINS = [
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
# CORS_ALLOWED_ORIGINS = [
#     "https://campus-hup-api--ahmedarafa20044.replit.app",
# ]
CORS_ALLOW_ALL_ORIGINS = True
DEBUG = True


# # ---------------------------------------------------------------------------
# # Logging
# # ---------------------------------------------------------------------------
# LOGS_DIR = BASE_DIR / "logs"
# LOGS_DIR.mkdir(exist_ok=True)

# IS_REPLIT = os.getenv("REPL_ID") is not None  # Replit always sets this env var

# LOGGING = {
#     "version": 1,
#     "disable_existing_loggers": False,
#     "formatters": {
#         "verbose": {
#             "format": "[{asctime}] {levelname} {name} {message}",
#             "style": "{",
#             "datefmt": "%Y-%m-%d %H:%M:%S",
#         },
#     },
#     "handlers": {
#         "console": {
#             "class": "logging.StreamHandler",
#             "formatter": "verbose",
#         },
#         **(
#             {}
#             if IS_REPLIT
#             else {
#                 "error_file": {
#                     "class": "logging.handlers.RotatingFileHandler",
#                     "filename": str(LOGS_DIR / "errors.log"),
#                     "maxBytes": 5 * 1024 * 1024,
#                     "backupCount": 5,
#                     "level": "ERROR",
#                     "formatter": "verbose",
#                 },
#                 "request_file": {
#                     "class": "logging.handlers.RotatingFileHandler",
#                     "filename": str(LOGS_DIR / "requests.log"),
#                     "maxBytes": 10 * 1024 * 1024,
#                     "backupCount": 5,
#                     "level": "INFO",
#                     "formatter": "verbose",
#                 },
#             }
#         ),
#     },
#     "loggers": {
#         "django": {
#             "handlers": ["console"],
#             "level": "WARNING",
#             "propagate": False,
#         },
#         "django.db.backends": {
#             "handlers": ["console"],
#             "level": "ERROR",
#             "propagate": False,
#         },
#         "api.requests": {
#             "handlers": ["console"],
#             "level": "INFO",
#             "propagate": False,
#         },
#     },
# }

# # Add file handlers when not on Replit
# if not IS_REPLIT:
#     LOGGING["loggers"]["django"]["handlers"].append("error_file")
#     LOGGING["loggers"]["django.db.backends"]["handlers"].append("error_file")
#     LOGGING["loggers"]["api.requests"]["handlers"].append("request_file")
# MIDDLEWARE += ["config.middleware.RequestLoggingMiddleware"]
