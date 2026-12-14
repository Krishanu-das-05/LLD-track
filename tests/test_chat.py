from fastapi.testclient import TestClient
from app.main import app, provider


client = TestClient(app)


def test_chat_returns_answer():
    response = client.post(
        "/chat",
        json={"model": "gpt", "prompt": "hello-1"},
        headers={"X-API-Key": "key-one"},
    )
    assert response.status_code == 200
    assert response.json() == {"answer": "Fake answer to: hello-1"}


def test_same_prompt_hits_cache():
    body = {"model": "gpt", "prompt": "same-prompt"}
    headers = {"X-API-Key": "key-two"}
    before = provider.calls
    first = client.post("/chat", json=body, headers=headers)
    second = client.post("/chat", json=body, headers=headers)
    assert first.json() == second.json()
    assert provider.calls == before + 1


def test_too_many_requests_gets_429():
    headers = {"X-API-Key": "key-fast"}
    body = {"model": "gpt", "prompt": "rate test"}
    codes = [client.post("/chat", json=body, headers=headers).status_code for _ in range(6)]
    assert codes == [200, 200, 200, 200, 200, 429]


def test_other_key_is_not_limited():
    body = {"model": "gpt", "prompt": "other key test"}
    for _ in range(6):
        client.post("/chat", json=body, headers={"X-API-Key": "key-heavy"})
    response = client.post("/chat", json=body, headers={"X-API-Key": "key-light"})
    assert response.status_code == 200