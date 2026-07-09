from fastapi import APIRouter, Depends

from app.config.dependencies import get_retrieval_service
from app.models.retrieval import RetrievedChunk
from app.services.retrieval_service import DEFAULT_TOP_K, RetrievalService

router = APIRouter()


@router.get("/search")
def search(
    q: str,
    top_k: int = DEFAULT_TOP_K,
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
) -> list[RetrievedChunk]:
    return retrieval_service.retrieve(q, top_k)
