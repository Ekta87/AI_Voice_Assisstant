# services/llm_service.py
import logging
import google.generativeai as genai
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str):
        self.model = None
        if not api_key:
            logger.warning("Gemini API key not configured. LLM service will be unavailable.")
        else:
            genai.configure(api_key=api_key)
            system_instruction = (
                "You are a friendly and helpful voice assistant. Your responses must be direct, "
                "concise, and conversational. Do not act like a chatbot that presents a list of options. "
                "Just answer naturally. Keep answers short."
            )
            self.model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=system_instruction
            )

    def get_chat_response(self, history: list, user_message: str) -> str:
        if not self.model:
            logger.error("Cannot get chat response: Gemini service is not configured.")
            return settings.FALLBACK_MESSAGE
        try:
            # The last message is the new user prompt, which shouldn't be in the history yet.
            chat_session = self.model.start_chat(history=history)
            response = chat_session.send_message(user_message)
            return response.text
        except Exception as e:
            logger.error(f"Gemini LLM call failed: {e}")
            return settings.FALLBACK_MESSAGE

# Create a single instance of the service
gemini_service = GeminiService(api_key=settings.GEMINI_API_KEY)