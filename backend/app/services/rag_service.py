import time

from app.services.ollama_client import generate_answer
from app.services.reranker import rerank_chunks
from app.services.text_embedder import embed_texts
from app.services.weaviate_storage import search_chunks
from app.services.grounding_checker import check_grounding
from app.services.observability import RAGMetrics


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

CANDIDATE_LIMIT = 10
FINAL_CONTEXT_LIMIT = 3


def answer_question(
    question: str,
    limit: int = FINAL_CONTEXT_LIMIT,
) -> dict:
    """Answer a question using the complete EnterpriseOS RAG pipeline."""

    # ---------------------------------------------------------
    # Start observability
    # ---------------------------------------------------------

    metrics = RAGMetrics(question=question)

    # ---------------------------------------------------------
    # 1. Convert question into embedding
    # ---------------------------------------------------------

    start_time = time.perf_counter()

    embedded = embed_texts(
        [question],
        EMBEDDING_MODEL,
    )

    query_embedding = embedded[0].vector

    metrics.embedding_time = time.perf_counter() - start_time

    # ---------------------------------------------------------
    # 2. Hybrid Search
    # ---------------------------------------------------------

    start_time = time.perf_counter()

    chunks = search_chunks(
        query=question,
        query_embedding=query_embedding,
        limit=CANDIDATE_LIMIT,
        alpha=0.5,
    )

    metrics.retrieval_time = time.perf_counter() - start_time
    metrics.candidates_retrieved = len(chunks)

    if not chunks:
        metrics.finish()
        metrics.display()

        return {
            "answer": (
                "I could not find relevant information "
                "in the uploaded documents."
            ),
            "citations": [],
            "metrics": metrics.to_dict(),
        }

    # ---------------------------------------------------------
    # 3. Reranking
    # ---------------------------------------------------------

    start_time = time.perf_counter()

    reranked_chunks = rerank_chunks(
        query=question,
        chunks=chunks,
        top_k=limit,
    )

    metrics.reranking_time = time.perf_counter() - start_time
    metrics.final_chunks_used = len(reranked_chunks)

    if not reranked_chunks:
        metrics.finish()
        metrics.display()

        return {
            "answer": (
                "I could not find relevant information "
                "in the uploaded documents."
            ),
            "citations": [],
            "metrics": metrics.to_dict(),
        }

    # ---------------------------------------------------------
    # 4. Build context
    # ---------------------------------------------------------

    context_parts = []

    for chunk in reranked_chunks:
        context_parts.append(
            f"Source: {chunk['filename']}\n"
            f"Chunk: {chunk['chunk_index']}\n"
            f"Content: {chunk['text']}"
        )

    context = "\n\n".join(context_parts)

    # ---------------------------------------------------------
    # 5. Generate answer using local LLM
    # ---------------------------------------------------------

    prompt = f"""
You are an enterprise document assistant.

Answer the user's question using ONLY the provided
document context.

If the answer is not present in the context, say:

"I could not find the answer in the provided documents."

Do not invent information.

Document context:
{context}

User question:
{question}

Answer:
"""

    start_time = time.perf_counter()

    answer = generate_answer(prompt).strip()

    metrics.generation_time = time.perf_counter() - start_time

    # ---------------------------------------------------------
    # 6. Grounding check
    # ---------------------------------------------------------

    start_time = time.perf_counter()

    grounding_result = check_grounding(
        question=question,
        context=context,
        answer=answer,
    )

    metrics.grounding_time = time.perf_counter() - start_time
    metrics.grounding_status = grounding_result["status"]

    # ---------------------------------------------------------
    # 7. Create unique citations
    # ---------------------------------------------------------

    citations = []

    for chunk in reranked_chunks:
        citation = {
            "filename": chunk["filename"],
            "chunk_index": chunk["chunk_index"],
        }

        if citation not in citations:
            citations.append(citation)

    # ---------------------------------------------------------
    # 8. Finish metrics
    # ---------------------------------------------------------

    metrics.finish()
    metrics.display()

    # ---------------------------------------------------------
    # 9. Accept or reject answer
    # ---------------------------------------------------------

    if grounding_result["status"] == "NOT_GROUNDED":
        return {
            "answer": (
                "I could not verify this answer from the "
                "provided documents."
            ),
            "citations": citations,
            "metrics": metrics.to_dict(),
        }

    return {
        "answer": answer,
        "citations": citations,
        "metrics": metrics.to_dict(),
    }