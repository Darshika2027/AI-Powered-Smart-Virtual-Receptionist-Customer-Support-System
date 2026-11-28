from fastapi import APIRouter
from app.services.ari_service import get_status

router = APIRouter(prefix="/api/ari", tags=["Asterisk ARI"])

@router.get("/status")
async def ari_status():
    return get_status()
