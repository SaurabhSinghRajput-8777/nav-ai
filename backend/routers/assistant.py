"""AI Assistant API — real work tasks via natural language."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from services.ai_assistant import generate_dashboard_insights
from services.agent import process_agent_request

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


class ContextPayload(BaseModel):
    current_page: Optional[str] = None
    current_building: Optional[str] = None
    current_floor: Optional[int] = None
    current_room: Optional[str] = None
    active_hazards: list[str] = []
    user_profile: Optional[str] = None
    open_form: Optional[str] = None
    form_fields: list[str] = []
    selected_building: Optional[str] = None
    navigation_active: bool = False
    last_action: Optional[str] = None


class ConversationMessage(BaseModel):
    role: str
    content: str


class AssistantRequest(BaseModel):
    instruction: str
    context: ContextPayload = ContextPayload()
    conversation_history: list[ConversationMessage] = []


class AssistantAction(BaseModel):
    type: str
    field: Optional[str] = None
    value: Optional[object] = None


class AssistantResponse(BaseModel):
    response_text: str
    actions: list[dict] = []
    follow_up: Optional[str] = None
    work_done: bool = False


@router.post("/do", response_model=AssistantResponse)
async def do_task(req: AssistantRequest):
    """Execute an AI assistant work task."""
    result = await process_agent_request(
        instruction=req.instruction,
        context=req.context.model_dump(),
        conversation_history=[m.model_dump() for m in req.conversation_history],
    )
    return AssistantResponse(**result)


@router.get("/insights")
async def get_insights():
    """Get AI-generated insight cards for the admin dashboard."""
    insights = await generate_dashboard_insights()
    return {"insights": insights}
