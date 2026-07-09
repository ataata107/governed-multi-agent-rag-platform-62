import pytest

from app.enums.agent_role import AgentRole
from app.enums.tool_name import ToolName
from app.services.governance_service import GovernanceService, ToolAccessDeniedError


def test_retriever_may_use_vector_search():
    GovernanceService().authorize(AgentRole.RETRIEVER, [ToolName.VECTOR_SEARCH])


def test_retriever_may_not_use_web_fetch():
    with pytest.raises(ToolAccessDeniedError):
        GovernanceService().authorize(AgentRole.RETRIEVER, [ToolName.WEB_FETCH])


def test_synthesizer_has_no_tool_access():
    with pytest.raises(ToolAccessDeniedError):
        GovernanceService().authorize(AgentRole.SYNTHESIZER, [ToolName.VECTOR_SEARCH])


def test_authorize_with_no_requested_tools_never_raises():
    GovernanceService().authorize(AgentRole.EVIDENCE_CRITIC, [])
