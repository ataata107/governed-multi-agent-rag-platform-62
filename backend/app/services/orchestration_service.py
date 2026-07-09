import time

from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.models.agent_context import AgentContext
from app.models.trace import AgentStepTrace, AgentTrace
from app.services.governance_service import GovernanceService
from app.services.model_router_service import ModelRouterService


def _word_count(text: str) -> int:
    return len(text.split())


def _chunks_text(context: AgentContext, chunks: str) -> str:
    return " ".join(rc.chunk.text for rc in getattr(context, chunks))


class OrchestrationService:
    """Runs a governed, observable sequence of agents against a shared context.

    Each step is authorized against the governance allow-list before it runs,
    routed to a model provider by task complexity, and timed/measured into an
    AgentStepTrace so the full pipeline produces an auditable AgentTrace.
    """

    def __init__(
        self,
        agents: list[BaseAgent],
        governance_service: GovernanceService,
        model_router: ModelRouterService,
    ):
        self._agents = agents
        self._governance_service = governance_service
        self._model_router = model_router

    def run(self, query: str, top_k: int) -> AgentTrace:
        context = AgentContext(query=query, top_k=top_k)
        trace = AgentTrace(query=query)

        for agent in self._agents:
            self._governance_service.authorize(agent.role, agent.required_tools)
            model = self._model_router.route(agent.complexity)

            input_text = self._input_text(agent.role, context)
            started_at = time.perf_counter()
            context = agent.run(context, model)
            latency_ms = (time.perf_counter() - started_at) * 1000
            output_text = self._output_text(agent.role, context)

            trace.steps.append(
                AgentStepTrace(
                    role=agent.role,
                    model_used=model,
                    latency_ms=latency_ms,
                    input_tokens=_word_count(input_text),
                    output_tokens=_word_count(output_text),
                    tool_calls=[tool.value for tool in agent.required_tools],
                )
            )

        trace.final_answer = context.final_answer
        return trace

    def _input_text(self, role: AgentRole, context: AgentContext) -> str:
        if role == AgentRole.RETRIEVER:
            return context.query
        if role == AgentRole.EVIDENCE_CRITIC:
            return _chunks_text(context, "retrieved_chunks")
        return _chunks_text(context, "filtered_chunks")

    def _output_text(self, role: AgentRole, context: AgentContext) -> str:
        if role == AgentRole.RETRIEVER:
            return _chunks_text(context, "retrieved_chunks")
        if role == AgentRole.EVIDENCE_CRITIC:
            return _chunks_text(context, "filtered_chunks")
        return context.final_answer or ""
