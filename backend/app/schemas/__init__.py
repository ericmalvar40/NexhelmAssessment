"""Pydantic schemas for API request/response validation."""

from app.schemas.user import UserCreate, UserResponse
from app.schemas.document import DocumentUploadResponse, DocumentError
from app.schemas.report import ReportGenerateRequest, ReportResponse
from app.schemas.feedback import FeedbackCreate, FeedbackResponse
from app.schemas.preferences import PreferenceSummary, PreferencesResponse, PreferencesUpdate

__all__ = [
    "UserCreate",
    "UserResponse",
    "DocumentUploadResponse",
    "DocumentError",
    "ReportGenerateRequest",
    "ReportResponse",
    "FeedbackCreate",
    "FeedbackResponse",
    "PreferenceSummary",
    "PreferencesResponse",
    "PreferencesUpdate",
]

