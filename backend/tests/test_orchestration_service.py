from app.agents.evidence_critic_agent import EvidenceCriticAgent
from app.agents.retriever_agent import RetrieverAgent
from app.agents.synthesizer_agent import SynthesizerAgent
from app.agents.synthesizer_agent import NO_EVIDENCE_ANSWER
from app.enums.agent_role import AgentRole
from app.models.document import Document
from app.repositories.vector_store_repository import InMemoryVectorStoreRepository
from app.services.embedding_service import HashingEmbeddingService
from app.services.governance_service import GovernanceService
from app.services.ingestion_service import IngestionService
from app.services.llm_provider import ExtractiveLLMProvider
from app.services.model_router_service import ModelRouterService
from app.services.orchestration_service import OrchestrationService
from app.services.retrieval_service import RetrievalService
from app.enums.tool_name import ToolName
from app.services.tool_gateway_service import ToolGatewayService


def _build_orchestration_service():
    embedding_service = HashingEmbeddingService()
    vector_store = InMemoryVectorStoreRepository()
    ingestion_service = IngestionService(embedding_service, vector_store)
    retrieval_service = RetrievalService(embedding_service, vector_store)

    tool_gateway = ToolGatewayService(GovernanceService())
    tool_gateway.register(ToolName.VECTOR_SEARCH, retrieval_service.retrieve)

    agents = [
        RetrieverAgent(tool_gateway),
        EvidenceCriticAgent(),
        SynthesizerAgent(ExtractiveLLMProvider()),
    ]
    orchestration_service = OrchestrationService(agents, ModelRouterService())
    return ingestion_service, orchestration_service


def test_pipeline_produces_a_cited_answer_and_full_trace():
    ingestion_service, orchestration_service = _build_orchestration_service()
    ingestion_service.ingest_document(
        Document(
            id="doc-1",
            title="Claims Policy",
            text="Insurance claims adjudication requires verifying policy coverage before payout.",
        )
    )

    trace = orchestration_service.run("insurance claims policy coverage", top_k=3)

    assert trace.query == "insurance claims policy coverage"
    assert [step.role for step in trace.steps] == [
        AgentRole.RETRIEVER,
        AgentRole.EVIDENCE_CRITIC,
        AgentRole.SYNTHESIZER,
    ]
    assert all(step.latency_ms >= 0 for step in trace.steps)
    assert trace.final_answer is not None
    assert "doc-1" in trace.final_answer


def test_pipeline_on_empty_store_yields_no_evidence_answer():
    _, orchestration_service = _build_orchestration_service()

    trace = orchestration_service.run("anything at all", top_k=3)

    assert trace.final_answer == NO_EVIDENCE_ANSWER
    assert trace.steps[0].tool_calls == ["vector_search"]
    assert trace.steps[1].tool_calls == []
    assert trace.steps[2].tool_calls == []
