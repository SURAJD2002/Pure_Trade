def test_research_api(client, integration_ready):
    response = client.post(
        "/api/v1/research/query",
        json={"query": "What is the latest price for RELIANCE?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] in {"local", "anthropic"}
    assert "session_id" in body
    assert len(body["answer"]) > 0
