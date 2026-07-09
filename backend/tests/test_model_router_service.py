from app.enums.model_provider import ModelProvider
from app.enums.task_complexity import TaskComplexity
from app.services.model_router_service import ModelRouterService


def test_low_complexity_routes_to_haiku():
    assert ModelRouterService().route(TaskComplexity.LOW) == ModelProvider.CLAUDE_HAIKU


def test_medium_complexity_routes_to_sonnet():
    assert ModelRouterService().route(TaskComplexity.MEDIUM) == ModelProvider.CLAUDE_SONNET


def test_high_complexity_routes_to_opus():
    assert ModelRouterService().route(TaskComplexity.HIGH) == ModelProvider.CLAUDE_OPUS
