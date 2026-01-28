"""User schemas."""

from datetime import datetime
from pydantic import Field
from app.schemas.base import BaseSchema


class UserCreate(BaseSchema):
    """Schema for creating a new user."""
    
    id: str = Field(..., min_length=36, max_length=36, description="UUID for user")


class UserResponse(BaseSchema):
    """Schema for user response."""
    
    id: str
    created_at: datetime
    last_seen_at: datetime

