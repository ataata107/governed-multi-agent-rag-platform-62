import math
from abc import ABC, abstractmethod

from app.models.document import Chunk


class VectorStoreRepository(ABC):
    """Abstraction over persistence + similarity search for chunk embeddings."""

    @abstractmethod
    def add_chunks(self, chunks: list[Chunk]) -> None:
        raise NotImplementedError

    @abstractmethod
    def search(self, query_embedding: list[float], top_k: int) -> list[tuple[Chunk, float]]:
        raise NotImplementedError


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class InMemoryVectorStoreRepository(VectorStoreRepository):
    """In-process vector store, standing in for a real store (e.g. pgvector)."""

    def __init__(self):
        self._chunks: list[Chunk] = []

    def add_chunks(self, chunks: list[Chunk]) -> None:
        self._chunks.extend(chunks)

    def search(self, query_embedding: list[float], top_k: int) -> list[tuple[Chunk, float]]:
        scored = [
            (chunk, _cosine_similarity(query_embedding, chunk.embedding))
            for chunk in self._chunks
        ]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return scored[:top_k]
