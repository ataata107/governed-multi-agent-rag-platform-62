from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ingest_then_search_via_api():
    ingest_response = client.post(
        "/documents",
        json={
            "id": "api-doc-1",
            "title": "Underwriting Guidelines",
            "text": "Underwriting guidelines describe how risk is assessed before issuing a policy.",
        },
    )

    assert ingest_response.status_code == 200
    ingest_body = ingest_response.json()
    assert ingest_body["document_id"] == "api-doc-1"
    assert ingest_body["chunk_count"] >= 1

    search_response = client.get("/search", params={"q": "risk assessment underwriting"})

    assert search_response.status_code == 200
    results = search_response.json()
    assert len(results) >= 1
    assert results[0]["chunk"]["document_id"] == "api-doc-1"
