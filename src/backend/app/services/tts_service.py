from functools import lru_cache
from pathlib import Path
from io import BytesIO
import wave

from piper import PiperVoice, SynthesisConfig

BASE_DIR = Path(__file__).resolve().parents[4]
MODEL_DIR = BASE_DIR / "models" / "piper"

VOICE_MODELS = {
    "en": "en_US-hfc_male-medium.onnx",
    "si": "si_LK-ashoka-medium.onnx",
    "ta": "ta_IN-rasa_male-medium.onnx",
}

# Higher value = slower speech
SPEECH_LENGTH_SCALE = 1.20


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

    speech_config = SynthesisConfig(
        length_scale=SPEECH_LENGTH_SCALE
    )

    with wave.open(audio_buffer, "wb") as wav_file:
        voice.synthesize_wav(
            text,
            wav_file,
            syn_config=speech_config
        )

    return audio_buffer.getvalue()
