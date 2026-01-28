"""Report schemas."""

from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.base import BaseSchema


class ReportGenerateRequest(BaseModel):
    """Request to generate a report from a document."""
    
    document_id: str = Field(..., min_length=36, max_length=36)
    user_id: str = Field(..., min_length=36, max_length=36)


class ReportRegenerateRequest(BaseModel):
    """Request to regenerate a report with context from previous report and feedback."""
    
    document_id: str = Field(..., min_length=36, max_length=36)
    user_id: str = Field(..., min_length=36, max_length=36)
    last_report_content: str | None = Field(
        None, 
        description="The content of the previous report (for comparative adjustments)"
    )
    last_feedback: str | None = Field(
        None, 
        description="The user's feedback on the previous report"
    )


class ReportStoreRequest(BaseModel):
    """Request to store an existing report content (e.g., from a preview)."""
    
    document_id: str = Field(..., min_length=36, max_length=36)
    user_id: str = Field(..., min_length=36, max_length=36)
    content: str = Field(..., description="The report content to store")
    sections: list[dict] = Field(default=[], description="Parsed sections")
    document_type: str | None = Field(None, description="Detected document type")


class ReportSection(BaseSchema):
    """A section of the generated report."""
    
    id: str
    title: str
    content: str


class ReportMetadata(BaseSchema):
    """Metadata about report generation."""
    
    document_type_detected: str | None = None
    preferences_applied: list[str] = []
    generation_time_ms: int = 0


class ReportResponse(BaseSchema):
    """Response containing the generated report."""
    
    report_id: str
    content: str = Field(..., description="Markdown formatted report")
    sections: list[ReportSection] = []
    metadata: ReportMetadata
    generated_at: datetime

