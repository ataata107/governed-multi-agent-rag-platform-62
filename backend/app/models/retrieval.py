from pydantic import BaseModel

from app.models.document import Chunk


class RetrievedChunk(BaseModel):
    """A chunk returned from retrieval, alongside its similarity score."""

    chunk: Chunk
    score: float
