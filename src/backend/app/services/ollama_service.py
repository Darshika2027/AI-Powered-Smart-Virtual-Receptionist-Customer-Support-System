import httpx
from fastapi import HTTPException

from app.core.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.core.prompts import SYSTEM_PROMPT


async def generate_response(prompt: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": SYSTEM_PROMPT
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 150
                    }
                }
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Ollama returned an error."
            )

        result = response.json()
        answer = result.get("message", {}).get("content", "").strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="AI returned an empty response."
            )

        return answer

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Ollama service is not available."
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI response timed out."
        )
