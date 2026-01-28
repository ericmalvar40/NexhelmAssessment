"""Feedback schemas."""

from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    """Request to submit feedback on a report."""
    
    user_id: str = Field(..., min_length=36, max_length=36)
    report_id: str = Field(..., min_length=36, max_length=36)
    feedback_text: str = Field(..., min_length=1, max_length=2000)


class FeedbackResponse(BaseModel):
    """Response after submitting feedback."""
    
    feedback_id: str
    message: str = Field(..., description="Acknowledgment message")
    changes_made: list[str] = Field(default=[], description="What preferences changed")
    contradiction_detected: bool = False

