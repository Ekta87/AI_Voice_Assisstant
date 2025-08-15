# services/stt_service.py
import logging
import assemblyai as aai
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AssemblyAIService:
    def __init__(self, api_key: str):
        if not api_key:
            logger.warning("AssemblyAI API key not configured. STT service will be unavailable.")
            self.is_configured = False
        else:
            aai.settings.api_key = api_key
            self.transcriber = aai.Transcriber()
            self.is_configured = True

    def transcribe_audio(self, audio_file) -> str | None:
        if not self.is_configured:
            logger.error("Cannot transcribe: AssemblyAI service is not configured.")
            return None
        try:
            transcript = self.transcriber.transcribe(audio_file)
            if transcript.status == aai.TranscriptStatus.error:
                raise Exception(transcript.error)
            return transcript.text
        except Exception as e:
            logger.error(f"AssemblyAI transcription failed: {e}")
            return None

# Create a single instance of the service
stt_service = AssemblyAIService(api_key=settings.ASSEMBLYAI_API_KEY)