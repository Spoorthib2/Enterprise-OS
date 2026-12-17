from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag_service import answer_question


router = APIRouter(prefix="/qa")


class QuestionRequest(BaseModel):
    question: str


class Citation(BaseModel):
    filename: str
    chunk_index: int


class Metrics(BaseModel):
    embedding_time: float
    retrieval_time: float
    reranking_time: float
    generation_time: float
    grounding_time: float
    total_time: float

    candidates_retrieved: int
    final_chunks_used: int

    grounding_status: str


class AnswerResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    metrics: Metrics


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest) -> AnswerResponse:
    """Answer a question using the EnterpriseOS RAG pipeline."""

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    try:
        result = answer_question(question)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer.",
        ) from error

    return AnswerResponse(
        question=question,
        answer=result["answer"],
        citations=[
            Citation(**citation)
            for citation in result["citations"]
        ],
        metrics=Metrics(**result["metrics"]),
    )