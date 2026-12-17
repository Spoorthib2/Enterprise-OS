from pydantic import BaseModel, model_validator
from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.services.text_embedder import EmbeddingError, embed_texts


router = APIRouter(prefix="/embeddings")


class EmbeddingRequest(BaseModel):
    """One text value or an ordered set of chunk texts to embed."""

    text: str | None = None
    chunks: list[str] | None = None

    @model_validator(mode="after")
    def validate_input(self) -> "EmbeddingRequest":
        if (self.text is None) == (self.chunks is None):
            raise ValueError("Provide either text or chunks, but not both.")

        values = [self.text] if self.text is not None else self.chunks or []
        if any(not value.strip() for value in values):
            raise ValueError("Text and chunks must not be empty.")

        return self


@router.post("")
def create_embeddings(request: EmbeddingRequest) -> dict[str, str | int | list[dict[str, int | list[float]]]]:
    """Generate in-memory embedding summaries without storing vectors."""
    texts = [request.text] if request.text is not None else request.chunks or []

    try:
        embeddings = embed_texts(texts, settings.embedding_model_name)
    except EmbeddingError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Embedding model is unavailable.",
        ) from error

    dimension = len(embeddings[0].vector) if embeddings else 0
    return {
        "model": settings.embedding_model_name,
        "embedding_dimension": dimension,
        "embeddings": [
            {
                "index": embedding.index,
                "vector_dimension": len(embedding.vector),
                "vector_preview": embedding.vector[:5],
            }
            for embedding in embeddings
        ],
    }
