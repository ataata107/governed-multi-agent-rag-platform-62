from app.models.document import Document
from app.repositories.vector_store_repository import InMemoryVectorStoreRepository
from app.services.embedding_service import HashingEmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.retrieval_service import RetrievalService


def _build_pipeline():
    embedding_service = HashingEmbeddingService()
    vector_store = InMemoryVectorStoreRepository()
    ingestion_service = IngestionService(embedding_service, vector_store)
    retrieval_service = RetrievalService(embedding_service, vector_store)
    return ingestion_service, retrieval_service


def test_ingested_chunks_are_retrievable_by_relevant_query():
    ingestion_service, retrieval_service = _build_pipeline()

    claims_doc = Document(
        id="doc-1",
        title="Claims Adjudication Policy",
        text="Insurance claims adjudication requires verifying policy coverage before payout.",
    )
    weather_doc = Document(
        id="doc-2",
        title="Weather Report",
        text="Tomorrow will be sunny with a light breeze and mild temperatures.",
    )
    ingestion_service.ingest_document(claims_doc)
    ingestion_service.ingest_document(weather_doc)

    results = retrieval_service.retrieve("insurance claims policy coverage", top_k=1)

    assert len(results) == 1
    assert results[0].chunk.document_id == "doc-1"
    assert results[0].score > 0


def test_retrieve_respects_top_k():
    ingestion_service, retrieval_service = _build_pipeline()
    long_text = " ".join(f"topic{i} detail" for i in range(400))
    ingestion_service.ingest_document(Document(id="doc-3", title="Long Doc", text=long_text))

    results = retrieval_service.retrieve("topic detail", top_k=2)

    assert len(results) == 2


def test_retrieve_on_empty_store_returns_no_results():
    _, retrieval_service = _build_pipeline()

    assert retrieval_service.retrieve("anything") == []
