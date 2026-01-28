"""Document upload and processing endpoints."""

import uuid
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.document import Document
from app.services.document_processor import DocumentProcessor
from app.schemas.document import DocumentUploadResponse, DocumentError
from app.config import get_settings

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    responses={400: {"model": DocumentError}},
)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a PDF document for processing.
    
    Validates the file, extracts text, and stores metadata.
    Returns document ID and preview of extracted text.
    """
    settings = get_settings()
    processor = DocumentProcessor()
    
    # Validate file
    file_content = await file.read()
    file_size = len(file_content)
    
    is_valid, error_code, error_message = processor.validate_file(
        filename=file.filename or "unknown",
        file_size=file_size,
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail={
                "error": error_code,
                "message": error_message,
                "max_size_mb": settings.max_file_size_mb,
            },
        )
    
    # Extract text
    result = processor.extract_text(file_content)
    
    if not result.success:
        raise HTTPException(
            status_code=400,
            detail={
                "error": result.error_code,
                "message": result.error_message,
            },
        )
    
    # Ensure user exists
    from sqlalchemy import select
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if user is None:
        user = User(id=user_id)
        db.add(user)
        await db.flush()
    
    # Create document record
    document_id = str(uuid.uuid4())
    document = Document(
        id=document_id,
        user_id=user_id,
        filename=file.filename or "document.pdf",
        file_type="pdf",
        file_size=file_size,
        page_count=result.page_count,
        extracted_text=result.text,
    )
    db.add(document)
    await db.flush()
    
    # Get preview
    preview = processor.get_preview(result.text, max_chars=500)
    
    return DocumentUploadResponse(
        document_id=document_id,
        filename=file.filename or "document.pdf",
        file_type="pdf",
        page_count=result.page_count,
        extracted_text_preview=preview,
        processing_status="ready",
    )


@router.get("/{document_id}")
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get document metadata and extracted text."""
    from sqlalchemy import select
    
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    processor = DocumentProcessor()
    preview = processor.get_preview(document.extracted_text or "", max_chars=500)
    
    return {
        "document_id": document.id,
        "filename": document.filename,
        "file_type": document.file_type,
        "page_count": document.page_count,
        "extracted_text_preview": preview,
        "uploaded_at": document.uploaded_at.isoformat(),
    }

