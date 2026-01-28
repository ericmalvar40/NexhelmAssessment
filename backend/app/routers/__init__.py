"""API routers."""

from app.routers.documents import router as documents_router
from app.routers.reports import router as reports_router
from app.routers.feedback import router as feedback_router
from app.routers.preferences import router as preferences_router

__all__ = [
    "documents_router",
    "reports_router", 
    "feedback_router",
    "preferences_router",
]

