"""Document schemas."""

from typing import Literal
from pydantic import BaseModel, Field
from app.schemas.base import BaseSchema


class DocumentUploadResponse(BaseSchema):
    """Response after successful document upload."""
    
    document_id: str
    filename: str
    file_type: Literal["pdf"] = "pdf"
    page_count: int
    extracted_text_preview: str = Field(..., description="First 500 chars of extracted text")
    processing_status: Literal["ready"] = "ready"


class DocumentError(BaseModel):
    """Error response for document upload failures."""
    
    error: Literal[
        "INVALID_FILE_TYPE",
        "FILE_TOO_LARGE", 
        "EMPTY_FILE",
        "PASSWORD_PROTECTED",
        "CORRUPT_FILE",
        "EXTRACTION_FAILED"
    ]
    message: str
    max_size_mb: int | None = None

