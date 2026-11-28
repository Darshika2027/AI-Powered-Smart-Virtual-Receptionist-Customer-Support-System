from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ollama_service import generate_response
from app.services.conversation_service import (
    create_session,
    get_history,
    add_message,
    delete_session
)
from app.core.config import OLLAMA_MODEL

router = APIRouter(prefix="/api/ai", tags=["AI Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    # Create a new conversation or retrieve an existing one
    if request.conversation_id:
        try:
            history = get_history(request.conversation_id)
        except KeyError:
            raise HTTPException(
                status_code=404,
                detail="Conversation session not found."
            )

        conversation_id = request.conversation_id

    else:
        conversation_id = create_session()
        history = get_history(conversation_id)

    # Add the customer's message
    add_message(
        conversation_id,
        "user",
        request.prompt
    )

    try:
        # Send complete conversation history to Ollama
        answer = await generate_response(history)

        # Store AI response
        add_message(
            conversation_id,
            "assistant",
            answer
        )

    except Exception:
        # Remove the latest customer message if AI request fails
        if history and history[-1]["role"] == "user":
            history.pop()
        raise

    return ChatResponse(
        response=answer,
        model=OLLAMA_MODEL,
        conversation_id=conversation_id
    )


@router.delete("/chat/{conversation_id}")
def end_conversation(conversation_id: str):

    deleted = delete_session(conversation_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    return {
        "message": "Conversation ended successfully."
    }
