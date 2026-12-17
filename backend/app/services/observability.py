import time
from dataclasses import dataclass, field


@dataclass
class RAGMetrics:
    question: str

    embedding_time: float = 0.0
    retrieval_time: float = 0.0
    reranking_time: float = 0.0
    generation_time: float = 0.0
    grounding_time: float = 0.0
    total_time: float = 0.0

    candidates_retrieved: int = 0
    final_chunks_used: int = 0

    grounding_status: str = "UNKNOWN"

    _start_time: float = field(
        default_factory=time.perf_counter,
        repr=False,
    )

    def finish(self) -> None:
        """Calculate total RAG pipeline latency."""
        self.total_time = time.perf_counter() - self._start_time

    def display(self) -> None:
        """Print RAG metrics to the terminal."""

        print("\n================ RAG METRICS ================")
        print(f"Question: {self.question}")
        print()

        print(f"Embedding time:       {self.embedding_time:.3f} sec")
        print(f"Retrieval time:       {self.retrieval_time:.3f} sec")
        print(f"Reranking time:       {self.reranking_time:.3f} sec")
        print(f"LLM generation time:  {self.generation_time:.3f} sec")
        print(f"Grounding time:       {self.grounding_time:.3f} sec")

        print("----------------------------------------------")

        print(f"Total latency:        {self.total_time:.3f} sec")
        print(f"Candidates retrieved: {self.candidates_retrieved}")
        print(f"Final chunks used:    {self.final_chunks_used}")
        print(f"Grounding:            {self.grounding_status}")

        print("==============================================\n")

    def to_dict(self) -> dict:
        """Convert metrics into a JSON-friendly dictionary."""

        return {
            "embedding_time": round(self.embedding_time, 3),
            "retrieval_time": round(self.retrieval_time, 3),
            "reranking_time": round(self.reranking_time, 3),
            "generation_time": round(self.generation_time, 3),
            "grounding_time": round(self.grounding_time, 3),
            "total_time": round(self.total_time, 3),
            "candidates_retrieved": self.candidates_retrieved,
            "final_chunks_used": self.final_chunks_used,
            "grounding_status": self.grounding_status,
        }