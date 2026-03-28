"""Feedback API — submit and query user feedback."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from models.feedback import (
    Feedback,
    FeedbackCreate,
    FeedbackResponse,
)
from services.sentiment import analyze_sentiment

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("/", response_model=FeedbackResponse)
async def submit_feedback(
    payload: FeedbackCreate,
    db: AsyncSession = Depends(get_db),
):
    """Submit user feedback with automatic sentiment analysis."""
    sentiment = analyze_sentiment(payload.text)

    record = Feedback(
        text=payload.text,
        category=payload.category.value,
        sentiment_score=sentiment["score"],
        sentiment_label=sentiment["label"],
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


@router.get("/", response_model=list[FeedbackResponse])
async def list_feedback(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List recent feedback entries."""
    result = await db.execute(
        select(Feedback).order_by(Feedback.created_at.desc()).limit(limit)
    )
    return result.scalars().all()


@router.get("/admin/summary")
async def admin_summary(db: AsyncSession = Depends(get_db)):
    """Aggregated data for the admin dashboard."""
    # 1. Total feedback
    total = await db.scalar(select(func.count(Feedback.id)))
    
    # 2. Sentiment Trends
    sentiment_result = await db.execute(
        select(Feedback.sentiment_label, func.count(Feedback.id))
        .group_by(Feedback.sentiment_label)
    )
    sentiment_trends = {row[0]: row[1] for row in sentiment_result.all()}
    
    # Ensure all labels exist
    for label in ["positive", "neutral", "negative"]:
        if label not in sentiment_trends:
            sentiment_trends[label] = 0

    # 3. Top Reported Issues (by category)
    issues_result = await db.execute(
        select(Feedback.category, func.count(Feedback.id))
        .group_by(Feedback.category)
        .order_by(func.count(Feedback.id).desc())
    )
    # Convert Enum to string for output handling or use it directly
    top_issues = [{"category": row[0], "count": row[1]} for row in issues_result.all()]

    return {
        "total_count": total or 0,
        "sentiment_trends": sentiment_trends,
        "top_issues": top_issues,
    }
