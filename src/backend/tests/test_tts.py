from fastapi.testclient import TestClient

from app.main import app
import app.api.tts as tts_api

client = TestClient(app)


def mock_speech(text, language):
    return b"fake-wav-audio"


def test_tts_english(monkeypatch):
    monkeypatch.setattr(tts_api, "generate_speech", mock_speech)
    response = client.post(
        "/api/ai/tts",
        json={"text": "Hello customer", "language": "en"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.content == b"fake-wav-audio"


def test_tts_sinhala(monkeypatch):
    monkeypatch.setattr(tts_api, "generate_speech", mock_speech)
    response = client.post(
        "/api/ai/tts",
        json={"text": "ආයුබෝවන්", "language": "si"}
    )
    assert response.status_code == 200


def test_tts_tamil(monkeypatch):
    monkeypatch.setattr(tts_api, "generate_speech", mock_speech)
    response = client.post(
        "/api/ai/tts",
        json={"text": "வணக்கம்", "language": "ta"}
    )
    assert response.status_code == 200


def test_tts_empty_text():
    response = client.post(
        "/api/ai/tts",
        json={"text": "", "language": "en"}
    )
    assert response.status_code == 422


def test_tts_unsupported_language():
    response = client.post(
        "/api/ai/tts",
        json={"text": "Hello", "language": "fr"}
    )
    assert response.status_code == 422


def test_tts_text_too_long():
    response = client.post(
        "/api/ai/tts",
        json={"text": "a" * 2001, "language": "en"}
    )
    assert response.status_code == 422
