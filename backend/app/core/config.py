from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[2] / ".env")


@dataclass(frozen=True)
class Settings:
    """Application settings kept dependency-free for the initial MVP."""

    app_name: str = "EnterpriseOS API"
    api_v1_prefix: str = "/api/v1"
    uploads_directory: Path = Path(__file__).resolve().parents[3] / "data" / "uploads"
    embedding_model_name: str = os.getenv(
        "EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2"
    )
    weaviate_url: str | None = os.getenv("WEAVIATE_URL")
    weaviate_api_key: str | None = os.getenv("WEAVIATE_API_KEY")


settings = Settings()
