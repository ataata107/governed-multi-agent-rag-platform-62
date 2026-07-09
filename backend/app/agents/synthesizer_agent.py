from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.models.agent_context import AgentContext
from app.services.llm_provider import LLMProvider

NO_EVIDENCE_ANSWER = "No sufficiently relevant evidence was found for this query."


class SynthesizerAgent(BaseAgent):
    """Composes a final, citation-backed answer from the surviving evidence chunks.

    Delegates the actual generation to an injected LLMProvider so this agent stays
    agnostic to whether that's a real Claude call or the offline extractive fallback.
    """

    role = AgentRole.SYNTHESIZER
    complexity = TaskComplexity.HIGH

    def __init__(self, llm_provider: LLMProvider):
        self._llm_provider = llm_provider

    def run(self, context: AgentContext, model: ModelProvider) -> AgentContext:
        if not context.filtered_chunks:
            context.final_answer = NO_EVIDENCE_ANSWER
            return context

        context.final_answer = self._llm_provider.synthesize(context.query, context.filtered_chunks, model)
        return context
