from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_agent_query_returns_full_trace_with_answer():
    client.post(
        "/documents",
        json={
            "id": "agent-api-doc-1",
            "title": "Reinsurance Treaty Terms",
            "text": "Reinsurance treaties allocate catastrophic loss exposure between the ceding insurer and reinsurer.",
        },
    )

    response = client.post("/agents/query", json={"query": "reinsurance treaty catastrophic loss exposure", "top_k": 2})

    assert response.status_code == 200
    body = response.json()
    assert body["query"] == "reinsurance treaty catastrophic loss exposure"
    assert [step["role"] for step in body["steps"]] == ["retriever", "evidence_critic", "synthesizer"]
    assert body["final_answer"] is not None
    assert "agent-api-doc-1" in body["final_answer"]
    for step in body["steps"]:
        assert step["model_used"] in {"claude-haiku", "claude-sonnet", "claude-opus", "oss-local"}
        assert step["latency_ms"] >= 0
