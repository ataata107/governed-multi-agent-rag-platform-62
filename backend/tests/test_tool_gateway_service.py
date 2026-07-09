import pytest

from app.enums.agent_role import AgentRole
from app.enums.tool_name import ToolName
from app.services.governance_service import GovernanceService, ToolAccessDeniedError
from app.services.tool_gateway_service import ToolGatewayService, ToolNotRegisteredError


def test_invoke_calls_the_registered_handler_and_returns_its_result():
    gateway = ToolGatewayService(GovernanceService())
    gateway.register(ToolName.VECTOR_SEARCH, lambda query, top_k: f"{query}:{top_k}")

    result = gateway.invoke(AgentRole.RETRIEVER, ToolName.VECTOR_SEARCH, "hello", 3)

    assert result == "hello:3"


def test_invoke_denies_a_role_not_authorized_for_the_tool():
    gateway = ToolGatewayService(GovernanceService())
    gateway.register(ToolName.VECTOR_SEARCH, lambda: "should not run")

    with pytest.raises(ToolAccessDeniedError):
        gateway.invoke(AgentRole.SYNTHESIZER, ToolName.VECTOR_SEARCH)


def test_invoke_raises_when_no_handler_is_registered_for_an_authorized_tool():
    gateway = ToolGatewayService(GovernanceService())

    with pytest.raises(ToolNotRegisteredError):
        gateway.invoke(AgentRole.RETRIEVER, ToolName.VECTOR_SEARCH, "hello", 3)
