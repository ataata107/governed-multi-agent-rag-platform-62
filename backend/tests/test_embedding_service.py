import math

from app.services.embedding_service import HashingEmbeddingService


def test_embed_is_deterministic():
    service = HashingEmbeddingService()

    first = service.embed("insurance claims retrieval")
    second = service.embed("insurance claims retrieval")

    assert first == second


def test_embed_is_unit_normalized():
    service = HashingEmbeddingService()

    vector = service.embed("multi agent orchestration")
    norm = math.sqrt(sum(value * value for value in vector))

    assert math.isclose(norm, 1.0, abs_tol=1e-6)


def test_embed_differs_for_different_text():
    service = HashingEmbeddingService()

    assert service.embed("agentic rag platform") != service.embed("completely unrelated text")


def test_embed_empty_text_returns_zero_vector():
    service = HashingEmbeddingService(dimensions=16)

    assert service.embed("") == [0.0] * 16
