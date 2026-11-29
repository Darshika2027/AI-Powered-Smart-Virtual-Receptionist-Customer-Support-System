import httpx
from fastapi import HTTPException

from app.core.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.core.prompts import SYSTEM_PROMPT


async def generate_response(
    messages: list[dict[str, str]],
) -> str:
    ollama_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ] + messages[-8:]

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
