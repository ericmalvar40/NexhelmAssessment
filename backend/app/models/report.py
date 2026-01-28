"""Report model."""

from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING, Optional

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.document import Document
    from app.models.feedback import Feedback


class Report(Base):
    """
    Report model for storing generated reports.
    Includes a snapshot of preferences used during generation.
    """
    
    __tablename__ = "reports"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id"), nullable=False
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False
    )
    
    # Report content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sections: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON array
    
    # Preferences snapshot (JSON) - what preferences were applied
    preferences_snapshot: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    generated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="reports")
    document: Mapped["Document"] = relationship("Document", back_populates="reports")
    feedbacks: Mapped[list["Feedback"]] = relationship(
        "Feedback", back_populates="report", cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Report(id={self.id}, document_id={self.document_id})>"

