from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.models.agent_context import AgentContext

DEFAULT_MIN_SCORE = 0.0


class EvidenceCriticAgent(BaseAgent):
    """Discards retrieved chunks too weakly related to the query to be cited as evidence."""

    role = AgentRole.EVIDENCE_CRITIC
    complexity = TaskComplexity.MEDIUM

    def __init__(self, min_score: float = DEFAULT_MIN_SCORE):
        self._min_score = min_score

    def run(self, context: AgentContext, model: ModelProvider) -> AgentContext:
        context.filtered_chunks = [rc for rc in context.retrieved_chunks if rc.score >= self._min_score]
        return context
