from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.enums.task_complexity import TaskComplexity
from app.models.agent_context import AgentContext

NO_EVIDENCE_ANSWER = "No sufficiently relevant evidence was found for this query."


class SynthesizerAgent(BaseAgent):
    """Composes a final, citation-backed answer from the surviving evidence chunks."""

    role = AgentRole.SYNTHESIZER
    complexity = TaskComplexity.HIGH

    def run(self, context: AgentContext) -> AgentContext:
        if not context.filtered_chunks:
            context.final_answer = NO_EVIDENCE_ANSWER
            return context

        citations = [
            f"[doc:{retrieved.chunk.document_id} chunk:{retrieved.chunk.id}] {retrieved.chunk.text}"
            for retrieved in context.filtered_chunks
        ]
        context.final_answer = "Based on the retrieved evidence:\n" + "\n".join(citations)
        return context
