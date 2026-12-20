import httpx
from fastapi import HTTPException

from app.core.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.core.prompts import SYSTEM_PROMPT


LANGUAGE_INSTRUCTIONS = {
    "si": (
        "You are the Methmi Mobile telephone assistant. "
        "Respond ONLY in Sinhala language using Sinhala script. "
        "Understand the caller's Sinhala speech and answer naturally, "
        "politely, clearly and professionally in Sinhala. "
        "Do not switch to English or Tamil unless the caller explicitly "
        "requests a language change."
    ),
    "ta": (
        "நீங்கள் மெத்மி மொபைலின் தொலைபேசி உதவியாளர். "
        "தமிழ் மொழியில் மட்டும், தமிழ் எழுத்துக்களைப் பயன்படுத்தி பதிலளிக்கவும். "
        "அழைப்பவரிடம் மரியாதையாகவும் தெளிவாகவும் இயல்பாகவும் பேசவும். "
        "அழைப்பவர் மொழியை மாற்றக் கோராவிட்டால் ஆங்கிலம் அல்லது சிங்களத்திற்கு மாற வேண்டாம்."
    ),
    "en": (
        "You are the Methmi Mobile telephone assistant. "
        "Respond ONLY in English. Be polite, natural, clear and professional. "
        "Do not switch to Sinhala or Tamil unless the caller explicitly "
        "requests a language change."
    ),
}


async def generate_response(
    messages: list[dict[str, str]],
    language: str | None = None,
) -> str:
    ollama_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    language_instruction = LANGUAGE_INSTRUCTIONS.get(language)

    if language_instruction:
        ollama_messages.append({
            "role": "system",
            "content": language_instruction,
        })

    ollama_messages.extend(messages[-8:])

    try:
        timeout = httpx.Timeout(60.0, connect=5.0)

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "messages": ollama_messages,
                    "stream": False,
                    "keep_alive": "10m",
                    "options": {
                        "temperature": 0.2,
                        "top_p": 0.8,
                        "num_predict": 80,
                        "num_ctx": 2048,
                    },
                },
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Ollama returned an error.",
            )

        result = response.json()
        answer = result.get("message", {}).get("content", "").strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="AI returned an empty response.",
            )

        return answer

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Ollama service is not available.",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI response timed out.",
        )
