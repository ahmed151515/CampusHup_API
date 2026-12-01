import os

_embedding_model = None


def get_embedding_model():
    """
    Lazy-loads the shared SentenceTransformer model to avoid importing/loading
    weights at module import time (which slows down Django startup and commands).
    """
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer

        # all-MiniLM-L6-v2 is fast, free, produces 384d vectors, and has no API rate limits.
        _embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _embedding_model


# Eagerly load model on import if in production
if os.getenv("ENV") == "prod":
    get_embedding_model()
