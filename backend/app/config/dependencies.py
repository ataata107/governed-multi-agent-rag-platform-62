from functools import lru_cache

from app.repositories.vector_store_repository import InMemoryVectorStoreRepository, VectorStoreRepository
from app.services.embedding_service import EmbeddingService, HashingEmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.retrieval_service import RetrievalService


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return HashingEmbeddingService()


@lru_cache
def get_vector_store_repository() -> VectorStoreRepository:
    return InMemoryVectorStoreRepository()


@lru_cache
def get_ingestion_service() -> IngestionService:
    return IngestionService(get_embedding_service(), get_vector_store_repository())


@lru_cache
def get_retrieval_service() -> RetrievalService:
    return RetrievalService(get_embedding_service(), get_vector_store_repository())
