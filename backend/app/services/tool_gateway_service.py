from typing import Any, Callable

from app.enums.agent_role import AgentRole
from app.enums.tool_name import ToolName
from app.services.governance_service import GovernanceService


class ToolNotRegisteredError(Exception):
    """Raised when an agent invokes a tool that has no registered handler."""


class ToolGatewayService:
    """The single call-site through which agents may invoke governed tools.

    This is the real enforcement boundary (an MCP-style tool gateway): unlike a
    declarative allow-list that is only consulted before a step runs, every
    tool invocation is authorized against the role's allow-list at the moment
    of the call, so a rogue or buggy agent cannot bypass governance simply by
    calling a service directly instead of declaring the tool it uses.
    """

    def __init__(self, governance_service: GovernanceService):
        self._governance_service = governance_service
        self._handlers: dict[ToolName, Callable[..., Any]] = {}

    def register(self, tool_name: ToolName, handler: Callable[..., Any]) -> None:
        self._handlers[tool_name] = handler

    def invoke(self, role: AgentRole, tool_name: ToolName, *args: Any, **kwargs: Any) -> Any:
        self._governance_service.authorize(role, [tool_name])
        handler = self._handlers.get(tool_name)
        if handler is None:
            raise ToolNotRegisteredError(f"no handler registered for tool '{tool_name.value}'")
        return handler(*args, **kwargs)
