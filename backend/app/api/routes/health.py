from fastapi import APIRouter


router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    """Report whether the API process is available."""
    return {"status": "ok"}
