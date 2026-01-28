"""User preferences endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.preference_service import PreferenceService
from app.schemas.preferences import (
    PreferenceSummary,
    PreferencesResponse,
    PreferencesUpdate,
    PreferencesResetResponse,
)

router = APIRouter(prefix="/api/preferences", tags=["preferences"])


@router.get("/{user_id}", response_model=PreferencesResponse)
async def get_preferences(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get user preferences.
    
    Returns the current preference summary and feedback count.
    """
    service = PreferenceService(db)
    prefs = await service.get_or_create_preferences(user_id)
    summary = json.loads(prefs.preference_summary)
    
    return PreferencesResponse(
        user_id=user_id,
        preference_summary=PreferenceSummary(
            formatting=summary.get("formatting", ""),
            tone=summary.get("tone", ""),
            length=summary.get("length", ""),
            structure=summary.get("structure", ""),
            specific_rules=summary.get("specific_rules", []),
        ),
        feedback_count=prefs.feedback_count,
        last_interaction=prefs.updated_at,
    )


@router.put("/{user_id}", response_model=PreferencesResponse)
async def update_preferences(
    user_id: str,
    request: PreferencesUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Manually update user preferences.
    
    Allows direct override of preferences without going through feedback.
    """
    service = PreferenceService(db)
    
    new_summary = {
        "formatting": request.preference_summary.formatting,
        "tone": request.preference_summary.tone,
        "length": request.preference_summary.length,
        "structure": request.preference_summary.structure,
        "specific_rules": request.preference_summary.specific_rules,
    }
    
    updated = await service.update_preferences_manual(user_id, new_summary)
    prefs = await service.get_or_create_preferences(user_id)
    
    return PreferencesResponse(
        user_id=user_id,
        preference_summary=PreferenceSummary(
            formatting=updated.get("formatting", ""),
            tone=updated.get("tone", ""),
            length=updated.get("length", ""),
            structure=updated.get("structure", ""),
            specific_rules=updated.get("specific_rules", []),
        ),
        feedback_count=prefs.feedback_count,
        last_interaction=prefs.updated_at,
    )


@router.delete("/{user_id}", response_model=PreferencesResetResponse)
async def reset_preferences(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Reset user preferences to defaults.
    
    Clears all learned preferences and feedback history.
    """
    service = PreferenceService(db)
    await service.reset_preferences(user_id)
    
    return PreferencesResetResponse(
        reset=True,
        message="All preferences have been reset to defaults",
    )

