from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.config.dependencies import get_orchestration_service
from app.models.trace import AgentTrace
from app.services.orchestration_service import OrchestrationService
from app.services.retrieval_service import DEFAULT_TOP_K

router = APIRouter()


class AgentQueryRequest(BaseModel):
    """A natural-language question to run through the governed agent pipeline."""

    query: str
    top_k: int = DEFAULT_TOP_K


@router.post("/agents/query")
def run_agent_query(
    request: AgentQueryRequest,
    orchestration_service: OrchestrationService = Depends(get_orchestration_service),
) -> AgentTrace:
    return orchestration_service.run(request.query, request.top_k)
