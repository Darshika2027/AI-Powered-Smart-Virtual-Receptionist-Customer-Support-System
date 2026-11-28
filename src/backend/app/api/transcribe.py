from typing import Literal
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from starlette.concurrency import run_in_threadpool

from app.services.whisper_service import (
    transcribe_audio,
    SUPPORTED_EXTENSIONS,
    SUPPORTED_LANGUAGES,
    MODEL_SIZE
)

from app.schemas.transcription import TranscriptionResponse


router = APIRouter(prefix="/api/ai", tags=["Speech to Text"])

MAX_AUDIO_SIZE = 15 * 1024 * 1024


@router.post(
    "/transcribe",
    response_model=TranscriptionResponse
)
async def transcribe_customer_audio(
    file: UploadFile = File(...),
    language: Literal["auto", "si", "ta", "en"] = Form("auto")
):

    filename = file.filename or ""

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )

    audio_bytes = await file.read(MAX_AUDIO_SIZE + 1)

    if not audio_bytes:
        raise HTTPException(
            status_code=400,
            detail="Audio file is empty."
        )

    if len(audio_bytes) > MAX_AUDIO_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Audio file exceeds the 15 MB limit."
        )

    selected_language = None if language == "auto" else language

    try:
        text, detected_language = await run_in_threadpool(
            transcribe_audio,
            audio_bytes,
            filename,
            selected_language
        )

        if not text:
            raise HTTPException(
                status_code=422,
                detail="No speech could be recognized."
            )

        return TranscriptionResponse(
            text=text,
            language=detected_language,
            language_name=SUPPORTED_LANGUAGES.get(
                detected_language,
                "Unknown"
            ),
            model=MODEL_SIZE
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed."
        )
