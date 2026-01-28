"""Feedback submission endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.report import Report
from app.services.preference_service import PreferenceService
from app.schemas.feedback import FeedbackCreate, FeedbackResponse

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse)
async def submit_feedback(
    request: FeedbackCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Submit feedback on a generated report.
    
    Feedback is processed to update user preferences using the Running Summary approach.
    Returns acknowledgment with what preferences changed.
    """
    # Verify report exists
    result = await db.execute(
        select(Report).where(Report.id == request.report_id)
    )
    report = result.scalar_one_or_none()
    
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Process feedback
    preference_service = PreferenceService(db)
    
    feedback_id, changes_made, contradiction = await preference_service.process_feedback(
        user_id=request.user_id,
        report_id=request.report_id,
        feedback_text=request.feedback_text,
    )
    
    # Generate acknowledgment message
    if changes_made:
        message = f"Got it! {changes_made[0]}" if len(changes_made) == 1 else "Got it! I've updated your preferences."
    else:
        message = "Thanks for the feedback! I'll keep that in mind."
    
    return FeedbackResponse(
        feedback_id=feedback_id,
        message=message,
        changes_made=changes_made,
        contradiction_detected=contradiction,
    )


@router.get("/history/{user_id}")
async def get_feedback_history(
    user_id: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    """Get feedback history for a user."""
    from app.models.feedback import Feedback
    import json
    
    result = await db.execute(
        select(Feedback)
        .where(Feedback.user_id == user_id)
        .order_by(Feedback.created_at.desc())
        .limit(limit)
    )
    feedbacks = result.scalars().all()
    
    return {
        "user_id": user_id,
        "feedback_count": len(feedbacks),
        "history": [
            {
                "id": f.id,
                "report_id": f.report_id,
                "feedback_text": f.feedback_text,
                "changes_made": json.loads(f.changes_made) if f.changes_made else [],
                "created_at": f.created_at.isoformat(),
            }
            for f in feedbacks
        ],
    }

