from fastapi import APIRouter, HTTPException

from app.dependencies.auth import CurrentUserId
from app.schemas.messages import ChatRequest, ChatResponse, ConversationMessage, ConversationSummary
from app.services.conversation_service import (
    conversation_belongs_to_user,
    create_conversation,
    handle_new_message,
    list_conversations,
    read_conversation,
)

router = APIRouter(prefix="/v1")


@router.post("/messages", response_model=ChatResponse)
def send_message(request: ChatRequest, user_id: CurrentUserId) -> ChatResponse:
    chat_id = request.chat_id

    if chat_id is None:
        chat_id = create_conversation(user_id=user_id, source="web", first_message=request.message)
    elif not conversation_belongs_to_user(chat_id, user_id):
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = handle_new_message(request.message, chat_id, user_id)
    if result.parsed is None:
        raise HTTPException(status_code=502, detail="Jarvis returned no parsed answer")

    return ChatResponse(message=result.parsed.answer, chat_id=chat_id)


@router.get("/conversations", response_model=list[ConversationSummary])
def get_conversations(user_id: CurrentUserId):
    return list_conversations(user_id)


@router.get("/conversations/{chat_id}", response_model=list[ConversationMessage])
def get_conversation(chat_id: str, user_id: CurrentUserId):
    transcript = read_conversation(chat_id, user_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return transcript
