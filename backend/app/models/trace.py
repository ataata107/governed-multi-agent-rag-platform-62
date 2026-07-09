from pydantic import BaseModel, Field

from app.enums.agent_role import AgentRole
from app.enums.model_provider import ModelProvider


class AgentStepTrace(BaseModel):
    """Observability record for a single agent's execution step."""

    role: AgentRole
    model_used: ModelProvider
    latency_ms: float
    input_tokens: int
    output_tokens: int
    tool_calls: list[str] = Field(default_factory=list)


class AgentTrace(BaseModel):
    """Full observability trace for one end-to-end query."""

    query: str
    steps: list[AgentStepTrace] = Field(default_factory=list)
    final_answer: str | None = None
