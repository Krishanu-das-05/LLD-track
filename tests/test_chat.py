from fastapi.testclient import TestClient
from app.main import app, provider

client = TestClient(app)

def test_chat_returns_an_answer():
    response = client.post("/chat", json={"model": "gpt", "prompt": "test"})
    assert response.status_code == 200
    assert "test" in response.json()["answer"]

def test_second_identical_chat_does_not_call_the_provider():
    before = provider.calls
    response1 = client.post("/chat", json={"model": "gpt", "prompt": "chat-test-2"})
    response2 = client.post("/chat", json={"model": "gpt", "prompt": "chat-test-2"})
    assert response1.status_code == 200
    assert response2.json() == response1.json()
    assert provider.calls == before + 1