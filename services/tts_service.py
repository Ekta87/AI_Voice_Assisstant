# services/tts_service.py
import logging
from murf import Murf
from config import settings

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MurfService:
    def __init__(self, api_key: str):
        if not api_key:
            logger.warning("Murf API key is not configured. TTS service will be unavailable.")
            self.client = None
        else:
            self.client = Murf(api_key=api_key)

    def _generate_speech(self, text: str, voice_id: str) -> str | None:
        """Internal function to generate speech."""
        if not self.client:
            return None
        try:
            response = self.client.text_to_speech.generate(text=text, voice_id=voice_id)
            audio_url = getattr(response, "audio_file", None)
            if not audio_url:
                raise Exception("audio_file not found in Murf response.")
            return audio_url
        except Exception as e:
            logger.error(f"Murf TTS generation failed: {e}")
            return None

    def generate_main_speech(self, text: str) -> str | None:
        """Generates speech with the primary voice."""
        return self._generate_speech(text, voice_id="en-US-natalie")

    def generate_fallback_speech(self) -> str | None:
        """Generates fallback audio if primary generation fails."""
        logger.info("Generating fallback audio.")
        return self._generate_speech(settings.FALLBACK_MESSAGE, voice_id="en-UK-hazel")

# Create a single instance of the service
murf_service = MurfService(api_key=settings.MURF_API_KEY)