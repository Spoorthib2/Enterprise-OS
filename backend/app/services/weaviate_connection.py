from typing import Any

from app.core.config import settings


class WeaviateConfigurationError(Exception):
    """Raised when required Weaviate connection settings are absent."""


def connect_to_weaviate() -> Any:
    """Create an authenticated Weaviate Cloud client."""

    if not settings.weaviate_url or not settings.weaviate_api_key:
        raise WeaviateConfigurationError(
            "WEAVIATE_URL and WEAVIATE_API_KEY must be configured."
        )

    import weaviate
    from weaviate.classes.init import Auth, AdditionalConfig, Timeout

    return weaviate.connect_to_weaviate_cloud(
        cluster_url=settings.weaviate_url,
        auth_credentials=Auth.api_key(settings.weaviate_api_key),
        additional_config=AdditionalConfig(
            timeout=Timeout(
                init=30,
                query=60,
                insert=120,
            )
        ),
    )