from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.chat import router as chat_router
from app.api.transcribe import router as transcribe_router
from app.api.tts import router as tts_router
from app.api.ari import router as ari_router
from app.api.audio import router as audio_router


app = FastAPI(
    title="Methmi Mobile AI Call Automation API",
    description="AI-powered multilingual customer support backend.",
    version="1.0.0"
)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(transcribe_router)
app.include_router(tts_router)
app.include_router(ari_router)
app.include_router(audio_router)


@app.get("/")
def root():
    return {
        "message": "Methmi Mobile AI Call Automation API",
        "status": "running"
    }


@app.on_event("startup")
async def start_ari_listener():
    from app.services.audiosocket_service import start_server
    from app.services.ari_service import start_listener
    await start_server()
    await start_listener()

@app.on_event("shutdown")
async def stop_ari_listener():
    from app.services.ari_service import stop_listener
    from app.services.audiosocket_service import stop_server
    await stop_listener()
    await stop_server()
