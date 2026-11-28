from fastapi.testclient import TestClient

from app.main import app
from app.api import transcribe as transcribe_module


client = TestClient(app)


def fake_transcribe(audio_bytes, filename, language=None):
    return "Test transcription", language or "en"


def test_audio_transcription(monkeypatch):
    monkeypatch.setattr(
        transcribe_module,
        "transcribe_audio",
        fake_transcribe
    )

    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": ("customer.wav", b"fake audio", "audio/wav")
        },
        data={"language": "si"}
    )

    assert response.status_code == 200
    assert response.json()["text"] == "Test transcription"
    assert response.json()["language"] == "si"


def test_auto_language_detection(monkeypatch):
    monkeypatch.setattr(
        transcribe_module,
        "transcribe_audio",
        fake_transcribe
    )

    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": ("customer.wav", b"fake audio", "audio/wav")
        },
        data={"language": "auto"}
    )

    assert response.status_code == 200


def test_unsupported_audio_format():
    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": ("customer.txt", b"fake audio", "text/plain")
        }
    )

    assert response.status_code == 400


def test_empty_audio_file():
    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": ("customer.wav", b"", "audio/wav")
        }
    )

    assert response.status_code == 400


def test_oversized_audio_file():
    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": (
                "customer.wav",
                b"x" * (15 * 1024 * 1024 + 1),
                "audio/wav"
            )
        }
    )

    assert response.status_code == 413


def test_invalid_language():
    response = client.post(
        "/api/ai/transcribe",
        files={
            "file": ("customer.wav", b"fake audio", "audio/wav")
        },
        data={"language": "fr"}
    )

    assert response.status_code == 422
