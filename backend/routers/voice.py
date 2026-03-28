"""Voice understanding API — Transform natural language to NavAI UI Actions."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

from services.nlp_engine import process_voice_input

router = APIRouter(prefix="/api/voice", tags=["voice"])


class VoiceRequest(BaseModel):
    text: str
    context: Optional[str] = None


class ActionPayload(BaseModel):
    type: str
    payload: Dict[str, Any]


class VoiceResponse(BaseModel):
    intent: str
    confidence: float
    entities: dict
    action: ActionPayload
    spoken_response: str
    requires_confirmation: bool


@router.post("/understand", response_model=VoiceResponse)
async def understand_voice(req: VoiceRequest):
    """Parse natural language and return structured intent + action."""
    result = process_voice_input(req.text, req.context)
    return result
