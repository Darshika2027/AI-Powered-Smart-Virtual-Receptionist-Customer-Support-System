import httpx
from fastapi import HTTPException
from app.core.config import OLLAMA_BASE_URL, OLLAMA_MODEL

async def generate_response(prompt: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False
                }
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Ollama returned an error."
            )

        result = response.json()
        answer = result.get("response", "").strip()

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
