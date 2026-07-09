from app.enums.agent_role import AgentRole
from app.enums.tool_name import ToolName

_ALLOWED_TOOLS: dict[AgentRole, frozenset[ToolName]] = {
    AgentRole.RETRIEVER: frozenset({ToolName.VECTOR_SEARCH}),
    AgentRole.EVIDENCE_CRITIC: frozenset(),
    AgentRole.SYNTHESIZER: frozenset(),
}


class ToolAccessDeniedError(Exception):
    """Raised when an agent requests a tool outside its governed allow-list."""


class GovernanceService:
    """Enforces a per-role tool allow-list before an agent step is permitted to run."""

    def authorize(self, role: AgentRole, tools: list[ToolName]) -> None:
        allowed = _ALLOWED_TOOLS.get(role, frozenset())
        for tool in tools:
            if tool not in allowed:
                raise ToolAccessDeniedError(f"{role.value} is not authorized to use tool '{tool.value}'")
