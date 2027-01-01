import pytest
from fastapi.testclient import TestClient
import anthropic
from api import app

client = TestClient(app)


async def fake_stream_agent(question, messages):
    messages.append({"role": "user", "content": question})
    yield f"{len(messages)} question(s) so far"


@pytest.fixture(autouse=True)
def use_fakes(monkeypatch, tmp_path):
    monkeypatch.setattr("src.claims_agent.stream_agent", fake_stream_agent)
    monkeypatch.setattr("api.CHATS", tmp_path)


def test_get_claim():
    response = client.get("/claims/c101")
    assert response.status_code == 200
    assert response.json()["amount"] == 4200


def test_unknown_claim_gives_404():
    response = client.get("/claims/C999")
    assert response.status_code == 404


def test_same_chat_id_remembers():
    first = client.post("/ask", json={"question": "Hello"}).json()
    second = client.post(
        "/ask", json={"question": "Again", "chat_id": first["chat_id"]}
    ).json()
    assert second["answer"] == "2 question(s) so far"


def test_new_chat_starts_empty():
    client.post("/ask", json={"question": "Hello"})
    other = client.post("/ask", json={"question": "Hi"}).json()
    assert other["answer"] == "1 question(s) so far"


def test_empty_question_is_rejected():
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 422


def test_model_down_gives_503(monkeypatch):
    async def failing_stream_agent(question, messages):
        raise anthropic.APIConnectionError(request=None)
        yield

    monkeypatch.setattr("src.claims_agent.stream_agent", failing_stream_agent)

    response = client.post("/ask", json={"question": "Is C103 open?"})

    assert response.status_code == 503
    assert "Sorry" in response.json()["detail"]
