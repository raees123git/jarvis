from fastapi import APIRouter, HTTPException, status
from app.dependencies.auth import CurrentUserId
from app.schemas.messages import ChatRequest, ChatResponse, ConversationMessage, ConversationSummary
from app.services.conversation_service import (
    create_conversation_and_reply,
    list_conversations,
    read_conversation,
    send_message_in_conversation,
)

router = APIRouter(prefix="/v1")


@router.post("/conversations", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
def start_conversation(request: ChatRequest, user_id: CurrentUserId) -> ChatResponse:
    return create_conversation_and_reply(
        user_id=user_id,
        message=request.message,
        source="web",
    )


@router.post("/conversations/{chat_id}/messages", response_model=ChatResponse)
def post_message(
    chat_id: str,
    request: ChatRequest,
    user_id: CurrentUserId,
) -> ChatResponse:
    return send_message_in_conversation(
        chat_id=chat_id,
        user_id=user_id,
        message=request.message,
    )


@router.get("/conversations", response_model=list[ConversationSummary])
def get_conversations(user_id: CurrentUserId):
    return list_conversations(user_id)


@router.get("/conversations/{chat_id}", response_model=list[ConversationMessage])
def get_conversation(chat_id: str, user_id: CurrentUserId):
    transcript = read_conversation(chat_id, user_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return transcript