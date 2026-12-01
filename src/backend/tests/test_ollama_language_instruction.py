from app.services.ollama_service import LANGUAGE_INSTRUCTIONS


def test_ollama_has_instructions_for_all_supported_languages():
    assert set(LANGUAGE_INSTRUCTIONS) == {"si", "ta", "en"}


def test_sinhala_instruction_requires_sinhala_script():
    assert "Sinhala" in LANGUAGE_INSTRUCTIONS["si"]
    assert "Sinhala script" in LANGUAGE_INSTRUCTIONS["si"]


def test_tamil_instruction_requires_tamil():
    assert "தமிழ்" in LANGUAGE_INSTRUCTIONS["ta"]


def test_english_instruction_requires_english():
    assert "ONLY in English" in LANGUAGE_INSTRUCTIONS["en"]
