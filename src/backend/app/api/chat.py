from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ollama_service import generate_response
from app.core.config import OLLAMA_MODEL

router = APIRouter(prefix="/api/ai", tags=["AI Chat"])

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    answer = await generate_response(request.prompt)

    return ChatResponse(
        response=answer,
        model=OLLAMA_MODEL
    )
