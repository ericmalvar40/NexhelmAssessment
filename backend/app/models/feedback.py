"""Feedback model."""

from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.report import Report


class Feedback(Base):
    """
    Feedback model for storing user feedback on reports.
    Used for audit trail and history display.
    """
    
    __tablename__ = "feedback"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False
    )
    report_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("reports.id"), nullable=False
    )
    
    # Feedback content
    feedback_text: Mapped[str] = mapped_column(Text, nullable=False)
    
    # What changed from this feedback (JSON)
    changes_made: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="feedbacks")
    report: Mapped["Report"] = relationship("Report", back_populates="feedbacks")
    
    def __repr__(self) -> str:
        return f"<Feedback(id={self.id}, user_id={self.user_id})>"

