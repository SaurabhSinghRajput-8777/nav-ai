"""Feedback ORM model + Pydantic schemas."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel
from sqlalchemy import Float, String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base


# ── Enums ───────────────────────────────────────────────
class FeedbackCategory(str, Enum):
    ROUTE_ISSUE = "route_issue"
    OBSTACLE = "obstacle"
    ACCESSIBILITY_RATING = "accessibility_rating"
    GENERAL = "general"


# ── ORM Model ──────────────────────────────────────────
class Feedback(Base):
    """A single piece of user feedback stored in the database."""

    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0)
    sentiment_label: Mapped[str] = mapped_column(String(10), default="neutral")
    latitude: Mapped[float | None] = mapped_column(Float, default=None)
    longitude: Mapped[float | None] = mapped_column(Float, default=None)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# ── Pydantic Schemas ───────────────────────────────────
class FeedbackCreate(BaseModel):
    text: str
    category: FeedbackCategory
    latitude: float | None = None
    longitude: float | None = None


class FeedbackResponse(BaseModel):
    id: int
    text: str
    category: FeedbackCategory
    sentiment_score: float
    sentiment_label: str
    latitude: float | None
    longitude: float | None
    created_at: datetime

    model_config = {"from_attributes": True}
