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
