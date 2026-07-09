from abc import ABC, abstractmethod

from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.enums.tool_name import ToolName
from app.models.agent_context import AgentContext


class BaseAgent(ABC):
    """A single governed step in the multi-agent RAG pipeline."""

    role: AgentRole
    complexity: TaskComplexity
    required_tools: list[ToolName] = []

    @abstractmethod
    def run(self, context: AgentContext, model: ModelProvider) -> AgentContext:
        """Advance the pipeline state using the routed `model` and return the updated context."""
