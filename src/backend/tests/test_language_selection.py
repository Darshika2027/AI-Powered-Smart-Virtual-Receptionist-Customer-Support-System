from app.services.language_selection_service import (
    LANGUAGE_OPTIONS,
    LANGUAGE_ORDER,
    MENU_MESSAGES,
    CONFIRMATION_MESSAGES,
    get_language_for_digit,
    get_menu_messages,
    get_confirmation_message,
    get_default_message,
    get_error_message,
)


def test_keypad_language_mapping():
    assert get_language_for_digit("1") == "si"
    assert get_language_for_digit("2") == "ta"
    assert get_language_for_digit("3") == "en"


def test_invalid_keypad_digits():
    assert get_language_for_digit("0") is None
    assert get_language_for_digit("4") is None
    assert get_language_for_digit("*") is None
    assert get_language_for_digit("#") is None
    assert get_language_for_digit("") is None


def test_all_three_menu_messages_exist():
    messages = get_menu_messages()

    assert len(messages) == 3
    assert tuple(language for language, _ in messages) == LANGUAGE_ORDER

    for language, message in messages:
        assert language in ("si", "ta", "en")
        assert isinstance(message, str)
        assert len(message) > 10


def test_menu_messages_are_in_expected_order():
    assert LANGUAGE_ORDER == ("si", "ta", "en")
    assert set(MENU_MESSAGES) == {"si", "ta", "en"}


def test_confirmation_messages_exist():
    for language in ("si", "ta", "en"):
        assert get_confirmation_message(language)
        assert isinstance(get_confirmation_message(language), str)


def test_unknown_confirmation_uses_english():
    assert (
        get_confirmation_message("unknown")
        == CONFIRMATION_MESSAGES["en"]
    )


def test_default_message_exists():
    assert "English" in get_default_message()


def test_error_messages_support_all_languages():
    for language in ("si", "ta", "en"):
        assert get_error_message(language)


def test_unknown_error_language_uses_english():
    assert get_error_message("unknown") == get_error_message("en")
