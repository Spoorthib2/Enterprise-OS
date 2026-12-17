from fastapi import APIRouter

from app.api.routes import documents, embeddings, health, qa


api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(documents.router, tags=["documents"])
api_router.include_router(embeddings.router, tags=["embeddings"])
api_router.include_router(qa.router, tags=["qa"])