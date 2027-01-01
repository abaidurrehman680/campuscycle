from __future__ import annotations

from app.services.rag import analytics_answer, classify_question


def test_numeric_questions_route_to_analytics():
    assert classify_question("How many total rentals are in 2012?") == "analytics"
    assert classify_question("What factors drive bike-share demand?") == "knowledge"


def test_analytics_answer_uses_dataset_functions():
    result = analytics_answer("How many total rentals are in 2012?")
    assert result["route"] == "analytics"
    assert "analytics functions" in result["answer"]
    assert result["sources"][0]["title"] == "CampusCycle analytics API"


def test_rag_ask_numeric_endpoint(client):
    res = client.post("/api/rag/ask", json={"question": "How many total rentals are in 2012?"})
    assert res.status_code == 200
    body = res.json()
    assert "analytics functions" in body["answer"]
    assert body["sources"]


def test_rag_knowledge_answer_is_english_and_not_insufficient(client):
    res = client.post("/api/rag/ask", json={"question": "What factors commonly drive bike-share demand?"})
    assert res.status_code == 200
    body = res.json()
    answer = body["answer"].lower()
    assert body["sources"]
    assert "insufficient evidence" not in answer
    assert "enough evidence" not in answer
    assert "groq_api_key is not configured" not in answer
