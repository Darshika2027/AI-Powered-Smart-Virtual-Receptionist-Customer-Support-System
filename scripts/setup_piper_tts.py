from pathlib import Path

root = Path.cwd()
backend = root / "src" / "backend"

files = {
    "app/services/tts_service.py": '''
from functools import lru_cache
from pathlib import Path
from io import BytesIO
import wave

from piper import PiperVoice

BASE_DIR = Path(__file__).resolve().parents[4]
MODEL_DIR = BASE_DIR / "models" / "piper"

VOICE_MODELS = {
    "en": "en_US-lessac-medium.onnx",
    "si": "si_LK-ashoka-medium.onnx",
    "ta": "ta_IN-rasa-female-medium.onnx",
}


@lru_cache(maxsize=3)
def load_voice(language: str):
    model_name = VOICE_MODELS.get(language)

    if not model_name:
        raise ValueError("Unsupported language")

    model_path = MODEL_DIR / model_name

    if not model_path.is_file():
        raise FileNotFoundError(f"Voice model not found: {model_path}")

    return PiperVoice.load(str(model_path))


def generate_speech(text: str, language: str) -> bytes:
    voice = load_voice(language)

    audio_buffer = BytesIO()

    with wave.open(audio_buffer, "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)

    return audio_buffer.getvalue()
''',

    "app/schemas/tts.py": '''
from typing import Literal
from pydantic import BaseModel, Field


class TextToSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: Literal["en", "si", "ta"] = "en"
''',

    "app/api/tts.py": '''
import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.schemas.tts import TextToSpeechRequest
from app.services.tts_service import generate_speech

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai", tags=["Text-to-Speech"])


@router.post("/tts")
def text_to_speech(request: TextToSpeechRequest):
    try:
        audio = generate_speech(request.text, request.language)

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition": "attachment; filename=speech.wav"
            }
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="The requested voice model is unavailable."
        )

    except Exception:
        logger.exception("Text-to-speech generation failed")
        raise HTTPException(
            status_code=500,
            detail="Speech generation failed."
        )
''',

    "tests/test_tts.py": '''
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
''',

    "scripts/generate_tts_samples.py": '''
from pathlib import Path

from app.services.tts_service import generate_speech

output_dir = Path("outputs/tts_samples")
output_dir.mkdir(parents=True, exist_ok=True)

samples = {
    "en": "Hello! Welcome to Methmi customer support. How can I help you?",
    "si": "ආයුබෝවන්! මෙත්මි පාරිභෝගික සේවාවට සාදරයෙන් පිළිගනිමු.",
    "ta": "வணக்கம்! மெத்மி வாடிக்கையாளர் சேவைக்கு உங்களை வரவேற்கிறோம்.",
}

for language, text in samples.items():
    audio = generate_speech(text, language)
    output_file = output_dir / f"sample_{language}.wav"
    output_file.write_bytes(audio)
    print(f"Generated: {output_file} ({len(audio)} bytes)")
'''
}

for relative_path, content in files.items():
    path = (backend / relative_path) if relative_path.startswith(("app/", "tests/")) else (root / relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print("Created:", path.relative_to(root))

# Register the TTS router in FastAPI
main_path = backend / "app" / "main.py"
main = main_path.read_text(encoding="utf-8")

if "from app.api.tts import router as tts_router" not in main:
    main = main.replace(
        "from app.api.transcribe import router as transcribe_router",
        "from app.api.transcribe import router as transcribe_router\nfrom app.api.tts import router as tts_router"
    )

if "app.include_router(tts_router)" not in main:
    main = main.replace(
        "app.include_router(transcribe_router)",
        "app.include_router(transcribe_router)\napp.include_router(tts_router)"
    )

main_path.write_text(main, encoding="utf-8")
print("Updated: src/backend/app/main.py")

# Add Piper to backend requirements
requirements = backend / "requirements.txt"
content = requirements.read_text(encoding="utf-8")

if "piper-tts" not in content:
    requirements.write_text(content.rstrip() + "\n\npiper-tts\n", encoding="utf-8")

print("Updated: src/backend/requirements.txt")

# Keep large voice models and generated audio out of Git
gitignore = root / ".gitignore"
content = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""

for entry in ["models/", "outputs/"]:
    if entry not in content.splitlines():
        content += "\n" + entry

gitignore.write_text(content.rstrip() + "\n", encoding="utf-8")
print("Updated: .gitignore")
