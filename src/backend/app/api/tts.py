import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.schemas.tts import TextToSpeechRequest
from app.services.tts_service import generate_speech

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai", tags=["Text-to-Speech"])


@router.post("/tts")
def text_to_speech(request: TextToSpeechRequest):
    try:
        audio = generate_speech(request.text, request.language)

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition": "attachment; filename=speech.wav"
            }
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="The requested voice model is unavailable."
        )

    except Exception:
        logger.exception("Text-to-speech generation failed")
        raise HTTPException(
            status_code=500,
            detail="Speech generation failed."
        )
