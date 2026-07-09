from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity

_ROUTING_TABLE: dict[TaskComplexity, ModelProvider] = {
    TaskComplexity.LOW: ModelProvider.CLAUDE_HAIKU,
    TaskComplexity.MEDIUM: ModelProvider.CLAUDE_SONNET,
    TaskComplexity.HIGH: ModelProvider.CLAUDE_OPUS,
}


class ModelRouterService:
    """Selects which model provider handles an agent step, based on task complexity."""

    def route(self, complexity: TaskComplexity) -> ModelProvider:
        return _ROUTING_TABLE[complexity]
