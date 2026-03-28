"""API routers package."""

from routers.routes import router as routes_router
from routers.feedback import router as feedback_router
from routers.accessibility import router as accessibility_router
from routers.buildings import router as buildings_router
from routers.users import router as users_router
from routers.voice import router as voice_router
from routers.assistant import router as assistant_router

__all__ = ["routes_router", "feedback_router", "accessibility_router", "buildings_router", "users_router", "voice_router", "assistant_router"]

