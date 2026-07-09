from unittest.mock import MagicMock, patch

from app.enums.model_provider import ModelProvider
from app.models.document import Chunk
from app.models.retrieval import RetrievedChunk
from app.services.llm_provider import AnthropicLLMProvider, ExtractiveLLMProvider

_CHUNKS = [
    RetrievedChunk(chunk=Chunk(id="c1", document_id="doc-1", text="Coverage requires an active policy."), score=0.9),
]


def test_extractive_provider_produces_citation_backed_answer():
    provider = ExtractiveLLMProvider()

    answer = provider.synthesize("does coverage require a policy", _CHUNKS, ModelProvider.CLAUDE_OPUS)

    assert "[doc:doc-1 chunk:c1]" in answer
    assert "Coverage requires an active policy." in answer


def test_anthropic_provider_calls_claude_with_routed_model_and_returns_text():
    text_block = MagicMock(type="text", text="Yes, an active policy is required.")
    mock_response = MagicMock(content=[text_block])
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response

    with patch("anthropic.Anthropic", return_value=mock_client):
        provider = AnthropicLLMProvider(api_key="test-key")
        answer = provider.synthesize("does coverage require a policy", _CHUNKS, ModelProvider.CLAUDE_SONNET)

    assert answer == "Yes, an active policy is required."
    _, kwargs = mock_client.messages.create.call_args
    assert kwargs["model"] == "claude-sonnet-5"
    assert "does coverage require a policy" in kwargs["messages"][0]["content"]
    assert "[doc:doc-1 chunk:c1]" in kwargs["messages"][0]["content"]


def test_anthropic_provider_falls_back_to_extractive_on_api_error():
    mock_client = MagicMock()
    mock_client.messages.create.side_effect = RuntimeError("api unavailable")

    with patch("anthropic.Anthropic", return_value=mock_client):
        provider = AnthropicLLMProvider(api_key="test-key")
        answer = provider.synthesize("does coverage require a policy", _CHUNKS, ModelProvider.CLAUDE_HAIKU)

    assert "[doc:doc-1 chunk:c1]" in answer
