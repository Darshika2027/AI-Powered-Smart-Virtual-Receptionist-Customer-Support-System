from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.chat import router as chat_router
from app.api.transcribe import router as transcribe_router
from app.api.tts import router as tts_router


app = FastAPI(
    title="Methmi Mobile AI Call Automation API",
    description="AI-powered multilingual customer support backend.",
    version="1.0.0"
)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(transcribe_router)
app.include_router(tts_router)


@app.get("/")
def root():
    return {
        "message": "Methmi Mobile AI Call Automation API",
        "status": "running"
    }
