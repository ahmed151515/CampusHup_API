import os
from google.genai import types

DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite-preview"
DEFAULT_REQUEST_TIMEOUT_MS = 30_000


def build_client_kwargs(
    api_key: str | None = None,
    timeout_ms: int = DEFAULT_REQUEST_TIMEOUT_MS,
) -> dict:
    """Return shared keyword arguments for initializing a ``google.genai.Client``."""
    return {
        "api_key": api_key or os.getenv("GEMINI_API_KEY"),
        "http_options": types.HttpOptions(timeout=timeout_ms),
    }
