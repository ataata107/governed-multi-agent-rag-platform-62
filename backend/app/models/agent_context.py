from pydantic import BaseModel, Field

from app.models.retrieval import RetrievedChunk


class AgentContext(BaseModel):
    """Mutable state threaded through the multi-agent pipeline for one query."""

    query: str
    top_k: int
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    filtered_chunks: list[RetrievedChunk] = Field(default_factory=list)
    final_answer: str | None = None
