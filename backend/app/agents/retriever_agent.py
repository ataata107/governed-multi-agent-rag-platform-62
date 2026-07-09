from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.enums.tool_name import ToolName
from app.models.agent_context import AgentContext
from app.services.tool_gateway_service import ToolGatewayService


class RetrieverAgent(BaseAgent):
    """Fetches candidate evidence chunks for the query via vector search."""

    role = AgentRole.RETRIEVER
    complexity = TaskComplexity.LOW
    required_tools = [ToolName.VECTOR_SEARCH]

    def __init__(self, tool_gateway: ToolGatewayService):
        self._tool_gateway = tool_gateway

    def run(self, context: AgentContext, model: ModelProvider) -> AgentContext:
        context.retrieved_chunks = self._tool_gateway.invoke(
            self.role, ToolName.VECTOR_SEARCH, context.query, context.top_k
        )
        context.tool_calls.append(ToolName.VECTOR_SEARCH)
        return context
