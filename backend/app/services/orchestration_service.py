import time

from app.agents.base_agent import BaseAgent
from app.enums.agent_role import AgentRole
from app.models.agent_context import AgentContext
from app.models.trace import AgentStepTrace, AgentTrace
from app.services.model_router_service import ModelRouterService


def _word_count(text: str) -> int:
    return len(text.split())


def _chunks_text(context: AgentContext, chunks: str) -> str:
    return " ".join(rc.chunk.text for rc in getattr(context, chunks))


class OrchestrationService:
    """Runs a governed, observable sequence of agents against a shared context.

    Governance is enforced by the ToolGatewayService at the moment each agent
    actually invokes a tool (see BaseAgent implementations), not declaratively
    here. This service routes each step to a model provider by task
    complexity and times/measures it into an AgentStepTrace, recording the
    tool calls the agent actually made (via AgentContext.tool_calls) rather
    than the tools it merely declares it might use, so the full pipeline
    produces an auditable AgentTrace that reflects real execution.
    """

    def __init__(
        self,
        agents: list[BaseAgent],
        model_router: ModelRouterService,
    ):
        self._agents = agents
        self._model_router = model_router

    def run(self, query: str, top_k: int) -> AgentTrace:
        context = AgentContext(query=query, top_k=top_k)
        trace = AgentTrace(query=query)

        for agent in self._agents:
            model = self._model_router.route(agent.complexity)

            input_text = self._input_text(agent.role, context)
            tool_calls_before = len(context.tool_calls)
            started_at = time.perf_counter()
            context = agent.run(context, model)
            latency_ms = (time.perf_counter() - started_at) * 1000
            output_text = self._output_text(agent.role, context)
            step_tool_calls = context.tool_calls[tool_calls_before:]

            trace.steps.append(
                AgentStepTrace(
                    role=agent.role,
                    model_used=model,
                    latency_ms=latency_ms,
                    input_tokens=_word_count(input_text),
                    output_tokens=_word_count(output_text),
                    tool_calls=[tool.value for tool in step_tool_calls],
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
