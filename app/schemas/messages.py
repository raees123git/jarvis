from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    chat_id: str | None = Field(default=None, min_length=1)


class ChatResponse(BaseModel):
    message: str
    chat_id: str
