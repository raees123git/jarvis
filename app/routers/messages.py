from fastapi import APIRouter, HTTPException

from app.schemas.messages import ChatRequest, ChatResponse
from app.services.chat import send_message as send_chat_message
from app.services.conversation_service import create_conversation, save_message


router = APIRouter(prefix="/v1")


@router.post("/messages", response_model=ChatResponse)
def send_message(request: ChatRequest) -> ChatResponse:
    result = send_chat_message(request.message)
    if result.parsed is None:
        raise HTTPException(status_code=502, detail="Jarvis returned no parsed answer")

    chat_id = request.chat_id
    if chat_id is None:
        chat_id = create_conversation(user_id="user_001", source="web")

    try:
        save_message(chat_id, request.message, result.parsed.answer)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return ChatResponse(message=result.parsed.answer, chat_id=chat_id)