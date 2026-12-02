from google import genai
from dotenv import load_dotenv

load_dotenv(override=True)

client = genai.Client()