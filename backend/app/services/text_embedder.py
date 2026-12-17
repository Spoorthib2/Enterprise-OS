from dataclasses import dataclass
from functools import lru_cache
from typing import Any


class EmbeddingError(Exception):
    """Raised when an embedding model cannot process text."""


@dataclass(frozen=True)
class EmbeddedText:
    """A text embedding retained only for the duration of the request."""

    index: int
    vector: list[float]


@lru_cache(maxsize=4)
def _load_model(model_name: str) -> Any:
    """Load and cache a local CPU model after its first use."""
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(model_name, device="cpu")
    except (OSError, RuntimeError, ValueError) as error:
        raise EmbeddingError("The embedding model could not be loaded.") from error


def embed_texts(texts: list[str], model_name: str) -> list[EmbeddedText]:
    """Encode ordered text values into normalized semantic vectors."""
    if not texts:
        return []

    try:
        vectors = _load_model(model_name).encode(texts, normalize_embeddings=True)
    except (OSError, RuntimeError, ValueError) as error:
        raise EmbeddingError("The text could not be embedded.") from error

    return [
        EmbeddedText(index=index, vector=vector.tolist())
        for index, vector in enumerate(vectors)
    ]
