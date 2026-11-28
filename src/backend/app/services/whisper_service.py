import os
import tempfile
from functools import lru_cache

from faster_whisper import WhisperModel


MODEL_SIZE = "base"

SUPPORTED_LANGUAGES = {
    "si": "Sinhala",
    "ta": "Tamil",
    "en": "English"
}

SUPPORTED_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".webm", ".ogg", ".flac"
}


@lru_cache(maxsize=1)
def get_whisper_model():
    return WhisperModel(
        MODEL_SIZE,
        device="cpu",
        compute_type="int8"
    )


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language: str | None = None
) -> tuple[str, str]:

    extension = os.path.splitext(filename)[1].lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported audio file format.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name

        model = get_whisper_model()

        segments, info = model.transcribe(
            temp_path,
            language=language,
            beam_size=5,
            vad_filter=True
        )

        transcript = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        return transcript, info.language

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
