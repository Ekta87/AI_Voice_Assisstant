# main.py
import logging
from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from schemas import TTSRequest, TTSResponse, EchoResponse, ChatResponse
from services.tts_service import murf_service
from services.stt_service import stt_service
from services.llm_service import gemini_service
from config import settings

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI()

# Static & template settings
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# In-memory chat history store
chat_histories = {}  # { session_id: [ {"role": "user"/"model", "parts": [...]} ] }

@app.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate-tts", response_model=TTSResponse)
def generate_tts(request: TTSRequest):
    logger.info(f"Received TTS request for text: '{request.text[:30]}...'")
    audio_url = murf_service.generate_main_speech(request.text)
    if not audio_url:
        # Try fallback audio on failure
        audio_url = murf_service.generate_fallback_speech()
        return TTSResponse(audio_url=audio_url, error="Failed to generate primary audio.")
    return TTSResponse(audio_url=audio_url)

@app.post("/tts/echo", response_model=EchoResponse)
async def tts_echo(file: UploadFile = File(...)):
    logger.info("Received request for TTS Echo.")
    transcript_text = stt_service.transcribe_audio(file.file)
    if not transcript_text:
        fallback_audio = murf_service.generate_fallback_speech()
        return EchoResponse(audio_url=fallback_audio, error="Failed to transcribe audio.")
    
    audio_url = murf_service.generate_main_speech(transcript_text)
    if not audio_url:
        audio_url = murf_service.generate_fallback_speech()

    return EchoResponse(audio_url=audio_url, transcript=transcript_text)

@app.post("/agent/chat/{session_id}", response_model=ChatResponse)
async def agent_chat(session_id: str, file: UploadFile = File(None), text: str = Form(None)):
    logger.info(f"Received chat request for session: {session_id}")
    
    user_input = text
    # Transcribe audio if provided
    if file and file.filename:
        user_input = stt_service.transcribe_audio(file.file)
        if not user_input:
            fallback_audio = murf_service.generate_fallback_speech()
            return ChatResponse(audio_url=fallback_audio, llm_text=settings.FALLBACK_MESSAGE, error="STT failed.")
    
    if not user_input:
        raise HTTPException(status_code=400, detail="No text or audio file provided.")

    # Initialize or retrieve chat history
    if session_id not in chat_histories:
        chat_histories[session_id] = []
    
    history = chat_histories[session_id]

    # Get LLM response
    llm_text = gemini_service.get_chat_response(history, user_input)
    
    # Update history
    history.append({"role": "user", "parts": [user_input]})
    history.append({"role": "model", "parts": [llm_text]})
    
    # Generate TTS for the response
    audio_url = murf_service.generate_main_speech(llm_text)
    if not audio_url:
        audio_url = murf_service.generate_fallback_speech()

    return ChatResponse(
        audio_url=audio_url,
        llm_text=llm_text,
        transcript=user_input
    )