from fastapi import FastAPI
from app.api.health import router as health_router

app = FastAPI(
    title="Methmi Mobile AI Call Automation API",
    description="Backend API for AI-powered customer call automation.",
    version="1.0.0"
)

app.include_router(health_router)

@app.get("/")
def root():
    return {
        "message": "Methmi Mobile AI Call Automation API",
        "status": "running"
    }
