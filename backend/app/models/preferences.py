"""User preferences model."""

from datetime import datetime
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


# Default preference summary for new users
DEFAULT_PREFERENCES = {
    "formatting": "Use clear formatting with headers and bullet points where appropriate",
    "tone": "Professional and clear",
    "length": "Balanced - include key details without unnecessary verbosity",
    "structure": "Start with a summary, then provide details",
    "specific_rules": []
}


class UserPreferences(Base):
    """
    User preferences model using the Running Summary approach.
    Stores LLM-maintained preference summary and raw feedback log.
    """
    
    __tablename__ = "user_preferences"
    
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), primary_key=True
    )
    
    # LLM-maintained preference summary (JSON)
    preference_summary: Mapped[str] = mapped_column(
        Text, 
        default='{"formatting": "Use clear formatting with headers and bullet points where appropriate", "tone": "Professional and clear", "length": "Balanced - include key details without unnecessary verbosity", "structure": "Start with a summary, then provide details", "specific_rules": []}'
    )
    
    # Raw feedback log for audit and regeneration (JSON array)
    raw_feedback_log: Mapped[str] = mapped_column(Text, default='[]')
    
    # Counter for triggering full regeneration
    feedback_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="preferences")
    
    def __repr__(self) -> str:
        return f"<UserPreferences(user_id={self.user_id}, feedback_count={self.feedback_count})>"

