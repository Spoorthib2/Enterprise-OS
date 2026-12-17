from functools import lru_cache

from sentence_transformers import CrossEncoder


RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


@lru_cache(maxsize=1)
def get_reranker() -> CrossEncoder:
    """
    Load the reranker model once and reuse it.
    """

    print("\nLoading reranker model...")

    model = CrossEncoder(
        RERANKER_MODEL,
        device="cpu",
    )

    print("Reranker model loaded successfully.\n")

    return model


def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_k: int = 3,
) -> list[dict]:
    """
    Rerank retrieved chunks according to their relevance
    to the user's question.
    """

    if not chunks:
        return []

    model = get_reranker()

    pairs = [
        [query, chunk["text"]]
        for chunk in chunks
    ]

    scores = model.predict(pairs)

    scored_chunks = []

    for chunk, score in zip(chunks, scores):
        reranked_chunk = dict(chunk)
        reranked_chunk["rerank_score"] = float(score)

        scored_chunks.append(reranked_chunk)

    scored_chunks.sort(
        key=lambda item: item["rerank_score"],
        reverse=True,
    )

    return scored_chunks[:top_k]