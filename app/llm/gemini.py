from google.genai import types
from app.core.config import MODEL
from app.prompts.prompt import MAIN_AGENT_PROMPT
from app.clients.genai_client import client
from app.tools.tools import tools_list
from app.schemas.main_agent_response import AgentResponse


def chat_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        system_instruction=MAIN_AGENT_PROMPT,
        tools=tools_list,
        response_mime_type="application/json",
        response_schema=AgentResponse,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=30
        ),
    )


# response = client.models.generate_content()
# response = client.models.generate_content()


def send_message(contents, model= MODEL, config= chat_config()):
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=config
    )

    print(f"[DEBUG] LLM response: {response}")

    return response
