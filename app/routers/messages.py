from fastapi import APIRouter, HTTPException

from app.schemas.messages import ChatRequest, ChatResponse
from app.services.chat import send_message as send_chat_message


router = APIRouter(prefix="/v1")


@router.post("/messages", response_model=ChatResponse)
def send_message(request: ChatRequest) -> ChatResponse:
    result = send_chat_message(request.message)
    if result.parsed is None:
        raise HTTPException(status_code=502, detail="Jarvis returned no parsed answer")

    return ChatResponse(message=result.parsed.answer)