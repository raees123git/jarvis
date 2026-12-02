from google import genai
from google.genai import types
from config import MODEL
from src.prompts.prompt import MAIN_AGENT_PROMPT
from src.models.genai_client import client
from src.tools.tools import tools_list
from src.schemas.main_agent_response import AgentResponse


# load_dotenv(override=True)


# api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
# print(api_key)


chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        system_instruction=MAIN_AGENT_PROMPT,
        tools=tools_list,
        response_mime_type= 'application/json',
        response_schema=AgentResponse,
    ),

)
