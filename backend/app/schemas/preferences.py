"""Preferences schemas."""

from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.base import BaseSchema


class PreferenceSummary(BaseSchema):
    """User preference summary structure."""
    
    formatting: str = Field(default="", description="Formatting preferences")
    tone: str = Field(default="", description="Tone preferences")
    length: str = Field(default="", description="Length/verbosity preferences")
    structure: str = Field(default="", description="Report structure preferences")
    specific_rules: list[str] = Field(default=[], description="Specific rules")


class PreferencesResponse(BaseSchema):
    """Response containing user preferences."""
    
    user_id: str
    preference_summary: PreferenceSummary
    feedback_count: int
    last_interaction: datetime | None = None


class PreferencesUpdate(BaseModel):
    """Request to manually update preferences."""
    
    preference_summary: PreferenceSummary


class PreferencesResetResponse(BaseModel):
    """Response after resetting preferences."""
    
    reset: bool = True
    message: str = "All preferences have been reset to defaults"

