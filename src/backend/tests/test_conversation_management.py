import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api import chat as chat_module
from app.services.conversation_service import clear_all_sessions

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_sessions():
    clear_all_sessions()
    yield
    clear_all_sessions()


def test_create_conversation(monkeypatch):

    async def fake_generate(messages):
        return "Hello! How can I help you?"

    monkeypatch.setattr(
        chat_module,
        "generate_response",
        fake_generate
    )

    response = client.post(
        "/api/ai/chat",
        json={"prompt": "Hello"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"]
    assert data["response"] == "Hello! How can I help you?"


def test_conversation_remembers_previous_messages(monkeypatch):

    captured_messages = []

    async def fake_generate(messages):
        captured_messages.append([message.copy() for message in messages])
        return "Your previous question was about mobile accessories."

    monkeypatch.setattr(
        chat_module,
        "generate_response",
        fake_generate
    )

    first = client.post(
        "/api/ai/chat",
        json={"prompt": "Do you have mobile accessories?"}
    )

    conversation_id = first.json()["conversation_id"]

    second = client.post(
        "/api/ai/chat",
        json={
            "prompt": "What about chargers?",
            "conversation_id": conversation_id
        }
    )

    assert second.status_code == 200

    messages = captured_messages[1]

    assert len(messages) == 3
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Do you have mobile accessories?"
    assert messages[1]["role"] == "assistant"
    assert messages[2]["content"] == "What about chargers?"


def test_customer_sessions_are_separate(monkeypatch):

    captured_messages = []

    async def fake_generate(messages):
        captured_messages.append([message.copy() for message in messages])
        return "Test response"

    monkeypatch.setattr(
        chat_module,
        "generate_response",
        fake_generate
    )

    first = client.post(
        "/api/ai/chat",
        json={"prompt": "Customer one question"}
    )

    second = client.post(
        "/api/ai/chat",
        json={"prompt": "Customer two question"}
    )

    first_id = first.json()["conversation_id"]
    second_id = second.json()["conversation_id"]

    assert first_id != second_id
    assert len(captured_messages[1]) == 1
    assert captured_messages[1][0]["content"] == "Customer two question"


def test_invalid_conversation_session():

    response = client.post(
        "/api/ai/chat",
        json={
            "prompt": "Hello",
            "conversation_id": "invalid-session-id"
        }
    )

    assert response.status_code == 404


def test_empty_message_is_rejected():

    response = client.post(
        "/api/ai/chat",
        json={"prompt": ""}
    )

    assert response.status_code == 422


def test_end_conversation(monkeypatch):

    async def fake_generate(messages):
        return "Goodbye!"

    monkeypatch.setattr(
        chat_module,
        "generate_response",
        fake_generate
    )

    response = client.post(
        "/api/ai/chat",
        json={"prompt": "Goodbye"}
    )

    conversation_id = response.json()["conversation_id"]

    delete_response = client.delete(
        f"/api/ai/chat/{conversation_id}"
    )

    assert delete_response.status_code == 200

    follow_up = client.post(
        "/api/ai/chat",
        json={
            "prompt": "Are you there?",
            "conversation_id": conversation_id
        }
    )

    assert follow_up.status_code == 404
