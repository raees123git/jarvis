from google.genai import types
from app.core.config import MODEL
from app.prompts.prompt import MAIN_AGENT_PROMPT
from app.clients.genai_client import client
from app.tools.tools import get_tools_list
from app.schemas.main_agent_response import AgentResponse


def _chat_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=MAIN_AGENT_PROMPT,
        tools=get_tools_list(),
        response_mime_type= 'application/json',
        response_schema=AgentResponse,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=30
        ),
    )


chat = client.chats.create(model=MODEL)


def send_message(message: str):
    return chat.send_message(message, config=_chat_config())
