from fastapi.testclient import TestClient
from app.main import app, provider, VALID_KEYS, map_key

client = TestClient(app)

for k in ["key-one", "key-two", "key-fast", "key-heavy", "key-light",
          "key-idem-1", "key-idem-2", "key-a", "key-b"]:
    VALID_KEYS[k] = "test"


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


def test_unknown_key_gets_401():
    response = client.post(
        "/chat",
        json={"model": "gpt", "prompt": "auth-1"},
        headers={"X-API-Key": "nobody"},
    )
    assert response.status_code == 401


def test_missing_header_gets_422():
    response = client.post("/chat", json={"model": "gpt", "prompt": "hello-1"})
    assert response.status_code == 422


def test_unknown_key_creates_no_bucket():
    before = len(map_key)
    response = client.post(
        "/chat",
        json={"model": "gpt", "prompt": "hello-1"},
        headers={"X-API-Key": "unknown-key"},
    )
    assert response.status_code == 401
    assert len(map_key) == before


def test_replay_returns_same_response():
    body = {"model": "gpt", "prompt": "idem-1"}
    headers = {"X-API-Key": "key-idem-1", "Idempotency-Key": "abc"}
    first = client.post("/chat", json=body, headers=headers)
    second = client.post("/chat", json=body, headers=headers)
    assert first.status_code == 200
    assert first.json() == second.json()


def test_replays_do_not_spend_tokens():
    body = {"model": "gpt", "prompt": "replay-test"}
    headers = {"X-API-Key": "key-idem-2", "Idempotency-Key": "r1"}
    codes = [client.post("/chat", json=body, headers=headers).status_code for _ in range(10)]
    assert codes == [200] * 10


def test_idempotency_is_per_api_key():
    a = client.post(
        "/chat",
        json={"model": "gpt", "prompt": "from-a"},
        headers={"X-API-Key": "key-a", "Idempotency-Key": "same-id"},
    )
    b = client.post(
        "/chat",
        json={"model": "gpt", "prompt": "from-b"},
        headers={"X-API-Key": "key-b", "Idempotency-Key": "same-id"},
    )
    assert "from-a" in a.json()["answer"]
    assert "from-b" in b.json()["answer"]