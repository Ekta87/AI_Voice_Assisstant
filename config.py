# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    MURF_API_KEY: str = os.getenv("MURF_API_KEY")
    ASSEMBLYAI_API_KEY: str = os.getenv("ASSEMBLYAI_API_KEY")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")
    FALLBACK_MESSAGE: str = "I'm having trouble connecting right now"

# Create a single instance of the settings
settings = Settings()