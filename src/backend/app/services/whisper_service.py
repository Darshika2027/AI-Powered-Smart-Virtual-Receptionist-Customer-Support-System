import os
import tempfile
from functools import lru_cache

from faster_whisper import WhisperModel

MODEL_SIZE = os.getenv("METHMI_WHISPER_MODEL", "base")

SUPPORTED_LANGUAGES = {
    "si": "Sinhala",
    "ta": "Tamil",
    "en": "English",
}

SUPPORTED_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".webm", ".ogg", ".flac"
}


@lru_cache(maxsize=1)
def get_whisper_model():
    return WhisperModel(
        MODEL_SIZE,
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        num_workers=1,
    )


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language: str | None = None,
) -> tuple[str, str]:

    extension = os.path.splitext(filename)[1].lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported audio file format.")

    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False,
        ) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name

        model = get_whisper_model()

        segments, info = model.transcribe(
            temp_path,
            language=language,
            beam_size=1,
            best_of=1,
            temperature=0.0,
            vad_filter=False,
            condition_on_previous_text=False,
            without_timestamps=True,
        )

        transcript = " ".join(
            segment.text.strip()
            for segment in segments
            if segment.text.strip()
        ).strip()

        detected_language = info.language or language or "en"

        return transcript, detected_language

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
