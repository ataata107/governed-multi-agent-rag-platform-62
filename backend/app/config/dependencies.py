from functools import lru_cache

from app.agents.base_agent import BaseAgent
from app.agents.evidence_critic_agent import EvidenceCriticAgent
from app.agents.retriever_agent import RetrieverAgent
from app.agents.synthesizer_agent import SynthesizerAgent
from app.repositories.vector_store_repository import InMemoryVectorStoreRepository, VectorStoreRepository
from app.services.embedding_service import EmbeddingService, HashingEmbeddingService
from app.services.governance_service import GovernanceService
from app.services.ingestion_service import IngestionService
from app.services.model_router_service import ModelRouterService
from app.services.orchestration_service import OrchestrationService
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


@lru_cache
def get_governance_service() -> GovernanceService:
    return GovernanceService()


@lru_cache
def get_model_router_service() -> ModelRouterService:
    return ModelRouterService()


@lru_cache
def get_agent_pipeline() -> list[BaseAgent]:
    return [
        RetrieverAgent(get_retrieval_service()),
        EvidenceCriticAgent(),
        SynthesizerAgent(),
    ]


@lru_cache
def get_orchestration_service() -> OrchestrationService:
    return OrchestrationService(get_agent_pipeline(), get_governance_service(), get_model_router_service())
