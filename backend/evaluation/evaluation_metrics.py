import time
from sentence_transformers import SentenceTransformer


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def calculate_semantic_similarity(
    model: SentenceTransformer,
    expected_answer: str,
    actual_answer: str,
) -> float:
    """
    Calculate semantic similarity between the expected
    answer and the actual RAG answer.
    """

    embeddings = model.encode(
        [expected_answer, actual_answer],
        normalize_embeddings=True,
    )

    score = float(embeddings[0] @ embeddings[1])

    return max(0.0, min(1.0, score))


def evaluate_answer(
    model: SentenceTransformer,
    expected_answer: str,
    actual_answer: str,
) -> dict[str, float]:

    similarity = calculate_semantic_similarity(
        model,
        expected_answer,
        actual_answer,
    )

    return {
        "semantic_similarity": round(similarity, 4),
    }