from uuid import uuid4

MAX_HISTORY_MESSAGES = 20

# Temporary in-memory conversation storage
_sessions: dict[str, list[dict[str, str]]] = {}


def create_session() -> str:
    conversation_id = str(uuid4())
    _sessions[conversation_id] = []
    return conversation_id


def get_history(conversation_id: str) -> list[dict[str, str]]:
    if conversation_id not in _sessions:
        raise KeyError("Conversation session not found.")

    return _sessions[conversation_id]


def add_message(conversation_id: str, role: str, content: str) -> None:
    history = get_history(conversation_id)

    history.append({
        "role": role,
        "content": content
    })

    if len(history) > MAX_HISTORY_MESSAGES:
        del history[:-MAX_HISTORY_MESSAGES]


def delete_session(conversation_id: str) -> bool:
    return _sessions.pop(conversation_id, None) is not None


def clear_all_sessions() -> None:
    _sessions.clear()
