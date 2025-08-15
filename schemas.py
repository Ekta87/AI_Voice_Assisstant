# schemas.py
from pydantic import BaseModel
from typing import Optional

# Request Schemas
class TTSRequest(BaseModel):
    text: str

# Response Schemas
class BaseResponse(BaseModel):
    error: Optional[str] = None

class TTSResponse(BaseResponse):
    audio_url: Optional[str] = None

class EchoResponse(BaseResponse):
    audio_url: Optional[str] = None
    transcript: Optional[str] = None

class ChatResponse(BaseResponse):
    audio_url: Optional[str] = None
    llm_text: str
    transcript: Optional[str] = None