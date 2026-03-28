"""User ORM model."""

from datetime import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base


class User(Base):
    """Registered user with a disability profile."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    disability_profile: Mapped[str | None] = mapped_column(
        String(50), default=None
    )  # blind | deaf | mobility | none
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")
    high_contrast: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
