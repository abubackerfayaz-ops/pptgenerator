from fastapi import APIRouter

from app.models.schemas import VoiceAnalyzeRequest, VoiceAnalyzeResponse
from app.services.voice_service import analyze_transcript

router = APIRouter(prefix="/api/v1", tags=["voice"])


@router.post("/voice/analyze", response_model=VoiceAnalyzeResponse)
def analyze_voice(request: VoiceAnalyzeRequest):
    return analyze_transcript(request.transcript, request.slide_count)
