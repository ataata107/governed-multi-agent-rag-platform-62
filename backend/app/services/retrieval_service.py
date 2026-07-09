from app.models.retrieval import RetrievedChunk
from app.repositories.vector_store_repository import VectorStoreRepository
from app.services.embedding_service import EmbeddingService

DEFAULT_TOP_K = 5


class RetrievalService:
    """Embeds a query and retrieves the most similar chunks from the vector store."""

    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStoreRepository):
        self._embedding_service = embedding_service
        self._vector_store = vector_store

    def retrieve(self, query: str, top_k: int = DEFAULT_TOP_K) -> list[RetrievedChunk]:
        query_embedding = self._embedding_service.embed(query)
        results = self._vector_store.search(query_embedding, top_k)
        return [RetrievedChunk(chunk=chunk, score=score) for chunk, score in results]
