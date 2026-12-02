from google import genai
from dotenv import load_dotenv
import os

load_dotenv(override=True)

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
print(api_key)

client = genai.Client(api_key=api_key)