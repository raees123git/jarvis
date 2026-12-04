from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()  # Loads variables from .env

# TavilyClient automatically detects TAVILY_API_KEY from the environment
client = TavilyClient()