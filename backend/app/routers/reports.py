"""Report generation endpoints."""

import uuid
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.document import Document
from app.models.report import Report
from app.services.report_generator import ReportGenerator
from app.services.preference_service import PreferenceService
from app.services.pdf_generator import PDFGenerator
from app.schemas.report import (
    ReportGenerateRequest, 
    ReportRegenerateRequest,
    ReportStoreRequest,
    ReportResponse, 
    ReportMetadata,
)

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportGenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Generate a personalized report from an uploaded document.
    
    Applies user preferences to customize the report format, tone, and structure.
    """
    # Get document
    result = await db.execute(
        select(Document).where(Document.id == request.document_id)
    )
    document = result.scalar_one_or_none()
    
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="Document has no extracted text")
    
    # Generate report
    generator = ReportGenerator(db)
    generation_result = await generator.generate_report(
        user_id=request.user_id,
        document_text=document.extracted_text,
    )
    
    # Get preferences snapshot
    preference_service = PreferenceService(db)
    preferences = await preference_service.get_summary_dict(request.user_id)
    
    # Store report
    report_id = str(uuid.uuid4())
    report = Report(
        id=report_id,
        document_id=request.document_id,
        user_id=request.user_id,
        content=generation_result.content,
        sections=json.dumps(generation_result.sections),
        preferences_snapshot=json.dumps(preferences),
    )
    db.add(report)
    await db.flush()
    
    # Update document detected type
    if generation_result.document_type:
        document.detected_type = generation_result.document_type
        await db.flush()
    
    return ReportResponse(
        report_id=report_id,
        content=generation_result.content,
        sections=[
            {"id": s["id"], "title": s["title"], "content": s["content"]}
            for s in generation_result.sections
        ],
        metadata=ReportMetadata(
            document_type_detected=generation_result.document_type,
            preferences_applied=generation_result.preferences_applied,
            generation_time_ms=generation_result.generation_time_ms,
        ),
        generated_at=report.generated_at,
    )


@router.get("/{report_id}")
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a previously generated report."""
    result = await db.execute(
        select(Report).where(Report.id == report_id)
    )
    report = result.scalar_one_or_none()
    
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    
    sections = json.loads(report.sections) if report.sections else []
    preferences = json.loads(report.preferences_snapshot) if report.preferences_snapshot else {}
    
    return {
        "report_id": report.id,
        "document_id": report.document_id,
        "content": report.content,
        "sections": sections,
        "preferences_applied": list(preferences.keys()),
        "generated_at": report.generated_at.isoformat(),
    }


@router.get("/{report_id}/export/pdf")
async def export_report_pdf(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Export a report as a PDF file.
    
    Returns the PDF as a downloadable file.
    """
    result = await db.execute(
        select(Report).where(Report.id == report_id)
    )
    report = result.scalar_one_or_none()
    
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Get document filename for the PDF name
    doc_result = await db.execute(
        select(Document).where(Document.id == report.document_id)
    )
    document = doc_result.scalar_one_or_none()
    filename = document.filename.rsplit('.', 1)[0] if document else "report"
    
    # Generate PDF
    pdf_generator = PDFGenerator()
    pdf_bytes = pdf_generator.generate_pdf(report.content, filename)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}_report.pdf"'
        }
    )


@router.post("/regenerate", response_model=ReportResponse)
async def regenerate_report(
    request: ReportRegenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Regenerate a report with current preferences and optional context.
    
    When last_report_content and last_feedback are provided, the LLM uses them
    as reference points for comparative adjustments (e.g., "more concise" means
    more concise than the previous report).
    
    Does NOT store the regenerated report (it's just for preview).
    """
    # Get document
    result = await db.execute(
        select(Document).where(Document.id == request.document_id)
    )
    document = result.scalar_one_or_none()
    
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="Document has no extracted text")
    
    # Generate report with current preferences and context (don't store)
    generator = ReportGenerator(db)
    generation_result = await generator.generate_report(
        user_id=request.user_id,
        document_text=document.extracted_text,
        last_report_content=request.last_report_content,
        last_feedback=request.last_feedback,
    )
    
    # Get current preferences
    preference_service = PreferenceService(db)
    preferences = await preference_service.get_summary_dict(request.user_id)
    
    return ReportResponse(
        report_id="preview",  # Not stored, just a preview
        content=generation_result.content,
        sections=[
            {"id": s["id"], "title": s["title"], "content": s["content"]}
            for s in generation_result.sections
        ],
        metadata=ReportMetadata(
            document_type_detected=generation_result.document_type,
            preferences_applied=generation_result.preferences_applied,
            generation_time_ms=generation_result.generation_time_ms,
        ),
        generated_at=document.uploaded_at,  # Use document date as placeholder
    )


@router.post("/store", response_model=ReportResponse)
async def store_report(
    request: ReportStoreRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Store an existing report content (e.g., from a preview).
    
    This is used when the user accepts a preview report and wants to keep it.
    The exact content is stored without regeneration, ensuring what they saw
    is exactly what gets saved.
    """
    # Verify document exists
    result = await db.execute(
        select(Document).where(Document.id == request.document_id)
    )
    document = result.scalar_one_or_none()
    
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get preferences snapshot
    preference_service = PreferenceService(db)
    preferences = await preference_service.get_summary_dict(request.user_id)
    
    # Store the report with the exact content provided
    report_id = str(uuid.uuid4())
    report = Report(
        id=report_id,
        document_id=request.document_id,
        user_id=request.user_id,
        content=request.content,
        sections=json.dumps(request.sections),
        preferences_snapshot=json.dumps(preferences),
    )
    db.add(report)
    await db.flush()
    
    # Update document detected type if provided
    if request.document_type:
        document.detected_type = request.document_type
        await db.flush()
    
    return ReportResponse(
        report_id=report_id,
        content=request.content,
        sections=[
            {"id": s.get("id", str(uuid.uuid4())), "title": s.get("title", ""), "content": s.get("content", "")}
            for s in request.sections
        ],
        metadata=ReportMetadata(
            document_type_detected=request.document_type,
            preferences_applied=list(preferences.keys()),
            generation_time_ms=0,  # Not generated, stored directly
        ),
        generated_at=report.generated_at,
    )

