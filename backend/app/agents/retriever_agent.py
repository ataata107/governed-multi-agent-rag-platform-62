from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.enums.tool_name import ToolName
from app.models.agent_context import AgentContext
from app.services.retrieval_service import RetrievalService


class RetrieverAgent(BaseAgent):
    """Fetches candidate evidence chunks for the query via vector search."""

    role = AgentRole.RETRIEVER
    complexity = TaskComplexity.LOW
    required_tools = [ToolName.VECTOR_SEARCH]

    def __init__(self, retrieval_service: RetrievalService):
        self._retrieval_service = retrieval_service

    def run(self, context: AgentContext, model: ModelProvider) -> AgentContext:
        context.retrieved_chunks = self._retrieval_service.retrieve(context.query, context.top_k)
        return context
