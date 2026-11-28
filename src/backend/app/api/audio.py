from fastapi import APIRouter
from app.services.audiosocket_service import get_audio_status

router = APIRouter(prefix="/api/audio", tags=["AudioSocket"])

@router.get("/status")
async def audio_status():
    return get_audio_status()
