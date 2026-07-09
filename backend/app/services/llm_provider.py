from abc import ABC, abstractmethod

from app.enums.model_provider import ModelProvider
from app.models.retrieval import RetrievedChunk
from app.prompts.synthesizer_prompt import SYNTHESIZER_SYSTEM_PROMPT, build_user_prompt

_ANTHROPIC_MODEL_IDS: dict[ModelProvider, str] = {
    ModelProvider.CLAUDE_OPUS: "claude-opus-4-8",
    ModelProvider.CLAUDE_SONNET: "claude-sonnet-5",
    ModelProvider.CLAUDE_HAIKU: "claude-haiku-4-5-20251001",
}


class LLMProvider(ABC):
    """Generates a synthesized, evidence-grounded answer for a routed model."""

    @abstractmethod
    def synthesize(self, query: str, chunks: list[RetrievedChunk], model: ModelProvider) -> str:
        """Return a final answer for `query` given the surviving evidence `chunks`."""


class ExtractiveLLMProvider(LLMProvider):
    """Dependency-free fallback: composes a citation-backed answer without calling an LLM.

    Used when no API key is configured, and as the resilience fallback if a real
    provider call fails, so the pipeline always produces an answer offline.
    """

    def synthesize(self, query: str, chunks: list[RetrievedChunk], model: ModelProvider) -> str:
        citations = [
            f"[doc:{rc.chunk.document_id} chunk:{rc.chunk.id}] {rc.chunk.text}" for rc in chunks
        ]
        return "Based on the retrieved evidence:\n" + "\n".join(citations)


class AnthropicLLMProvider(LLMProvider):
    """Calls the Claude API to synthesize the final answer from evidence chunks.

    Degrades to `ExtractiveLLMProvider` on any API failure so the demo stays
    functional even if the key is invalid, rate-limited, or the network is down -
    the same graceful-degradation pattern a production governed pipeline needs.
    """

    def __init__(self, api_key: str):
        import anthropic

        self._client = anthropic.Anthropic(api_key=api_key)
        self._fallback = ExtractiveLLMProvider()

    def synthesize(self, query: str, chunks: list[RetrievedChunk], model: ModelProvider) -> str:
        model_id = _ANTHROPIC_MODEL_IDS.get(model)
        if model_id is None:
            return self._fallback.synthesize(query, chunks, model)

        try:
            response = self._client.messages.create(
                model=model_id,
                max_tokens=1024,
                system=SYNTHESIZER_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": build_user_prompt(query, chunks)}],
            )
            return "".join(block.text for block in response.content if block.type == "text")
        except Exception:
            return self._fallback.synthesize(query, chunks, model)
