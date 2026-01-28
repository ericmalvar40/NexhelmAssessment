"""
Document Intelligence Agent - FastAPI Application

A single-page application backend that:
- Processes PDF documents
- Generates personalized reports
- Learns from user feedback using the Running Summary approach
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import (
    documents_router,
    reports_router,
    feedback_router,
    preferences_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler - runs on startup and shutdown."""
    # Startup
    await init_db()
    yield
    # Shutdown (nothing to clean up for now)


# Create FastAPI app
app = FastAPI(
    title="Document Intelligence Agent",
    description="Extract information from documents and generate personalized reports",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents_router)
app.include_router(reports_router)
app.include_router(feedback_router)
app.include_router(preferences_router)


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": "Document Intelligence Agent",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "documents": "/api/documents",
            "reports": "/api/reports",
            "feedback": "/api/feedback",
            "preferences": "/api/preferences",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

