from app.services.weaviate_connection import connect_to_weaviate
from weaviate.classes.config import Configure, DataType, Property


COLLECTION_NAME = "EnterpriseDocumentChunk"


def create_collection() -> str:
    client = connect_to_weaviate()

    try:
        if client.collections.exists(COLLECTION_NAME):
            return "Collection already exists."

        client.collections.create(
            name=COLLECTION_NAME,
            vector_config=Configure.Vectors.self_provided(),
            properties=[
                Property(
                    name="filename",
                    data_type=DataType.TEXT,
                ),
                Property(
                    name="chunk_index",
                    data_type=DataType.INT,
                ),
                Property(
                    name="text",
                    data_type=DataType.TEXT,
                ),
                Property(
                    name="embedding_model",
                    data_type=DataType.TEXT,
                ),
                Property(
                    name="embedding_dimension",
                    data_type=DataType.INT,
                ),
            ],
        )

        return "Collection created successfully."

    finally:
        client.close()


def store_chunk(
    filename: str,
    chunk_index: int,
    text: str,
    embedding: list[float],
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
) -> str:
    client = connect_to_weaviate()

    try:
        collection = client.collections.get(COLLECTION_NAME)

        collection.data.insert(
            properties={
                "filename": filename,
                "chunk_index": chunk_index,
                "text": text,
                "embedding_model": embedding_model,
                "embedding_dimension": len(embedding),
            },
            vector=embedding,
        )

        return "Chunk stored successfully."

    finally:
        client.close()

def search_chunks(
    query: str,
    query_embedding: list[float],
    limit: int = 5,
    alpha: float = 0.5,
) -> list[dict]:
    """Perform hybrid search using vector + BM25 retrieval."""

    client = connect_to_weaviate()

    try:
        collection = client.collections.get(COLLECTION_NAME)

        response = collection.query.hybrid(
            query=query,
            vector=query_embedding,
            alpha=alpha,
            limit=limit,
        )

        results = []

        for item in response.objects:
            results.append(
                {
                    "filename": item.properties.get("filename"),
                    "chunk_index": item.properties.get("chunk_index"),
                    "text": item.properties.get("text"),
                }
            )

        return results

    finally:
        client.close()