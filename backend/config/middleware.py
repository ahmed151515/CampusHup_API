import logging
import time

logger = logging.getLogger("api.requests")


class RequestLoggingMiddleware:
    """
    Logs every inbound API request and the corresponding response.

    Log format (INFO):
        [timestamp] INFO api.requests  METHOD /path | user=<id|anonymous> | status=<code> | <ms>ms

    Exceptions are re-raised after being logged at ERROR level so Django's
    own error handling (500 pages, Sentry, etc.) can still process them.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()

        try:
            response = self.get_response(request)
        except Exception as exc:
            elapsed = int((time.monotonic() - start) * 1000)
            user = self._get_user(request)
            logger.error(
                "%s %s | user=%s | UNHANDLED EXCEPTION (%dms): %s",
                request.method,
                request.get_full_path(),
                user,
                elapsed,
                exc,
                exc_info=True,
            )
            raise

        elapsed = int((time.monotonic() - start) * 1000)
        user = self._get_user(request)

        level = logging.WARNING if response.status_code >= 400 else logging.INFO
        logger.log(
            level,
            "%s %s | user=%s | status=%d | %dms",
            request.method,
            request.get_full_path(),
            user,
            response.status_code,
            elapsed,
        )

        return response

    @staticmethod
    def _get_user(request) -> str:
        """Return the authenticated user's college_id, or 'anonymous'."""
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            return getattr(user, "college_id", str(user.pk))
        return "anonymous"
