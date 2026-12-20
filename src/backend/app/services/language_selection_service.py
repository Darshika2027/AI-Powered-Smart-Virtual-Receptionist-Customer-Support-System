LANGUAGE_OPTIONS = {
    "1": "si",
    "2": "ta",
    "3": "en",
}

LANGUAGE_ORDER = ("si", "ta", "en")

MENU_MESSAGES = {
    "si": (
        "ආයුබෝවන්. මෙත්මි මොබයිල් වෙත සාදරයෙන් පිළිගනිමු. "
        "සිංහල භාෂාවෙන් කතා කිරීමට අංක 1 ඔබන්න. "
        "தமிழ் மொழியில் பேச 2 ஐ அழுத்தவும். "
        "To speak in English, press 3."
    ),
    "ta": (
        "வணக்கம். மெத்மி மொபைலுக்கு உங்களை வரவேற்கிறோம். "
        "சிங்களத்தில் பேச 1 ஐ அழுத்தவும். "
        "தமிழில் பேச 2 ஐ அழுத்தவும். "
        "ஆங்கிலத்தில் பேச 3 ஐ அழுத்தவும்."
    ),
    "en": (
        "Hello. Welcome to Methmi Mobile. "
        "To speak in Sinhala, press 1. "
        "To speak in Tamil, press 2. "
        "To speak in English, press 3."
    ),
}

CONFIRMATION_MESSAGES = {
    "si": "ඔබ සිංහල භාෂාව තෝරාගෙන ඇත. දැන් ඔබට කතා කළ හැකියි.",
    "ta": "நீங்கள் தமிழைத் தேர்ந்தெடுத்துள்ளீர்கள். இப்போது பேசலாம்.",
    "en": "You selected English. You can speak now.",
}

DEFAULT_MESSAGE = (
    "No valid language selection was received. "
    "We will continue in English."
)

ERROR_MESSAGES = {
    "si": "සමාවන්න. තාක්ෂණික ගැටලුවක් ඇතිවී තිබේ. නැවත උත්සාහ කරන්න.",
    "ta": "மன்னிக்கவும். தொழில்நுட்ப சிக்கல் ஏற்பட்டுள்ளது. மீண்டும் முயற்சிக்கவும்.",
    "en": "Sorry, I am having a technical problem. Please try again.",
}

SELECTION_ATTEMPTS = 3
SELECTION_TIMEOUT_SECONDS = 8


def get_language_for_digit(digit: str) -> str | None:
    return LANGUAGE_OPTIONS.get(digit)


def get_menu_messages() -> tuple[tuple[str, str], ...]:
    return tuple(
        (language, MENU_MESSAGES[language])
        for language in LANGUAGE_ORDER
    )


def get_confirmation_message(language: str) -> str:
    return CONFIRMATION_MESSAGES.get(language, CONFIRMATION_MESSAGES["en"])


def get_default_message() -> str:
    return DEFAULT_MESSAGE


def get_error_message(language: str) -> str:
    return ERROR_MESSAGES.get(language, ERROR_MESSAGES["en"])
