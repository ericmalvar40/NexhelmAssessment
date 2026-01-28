"""
Preference service for managing user preferences.
Implements the Running Summary approach for learning from feedback.
"""

import json
from datetime import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.preferences import UserPreferences, DEFAULT_PREFERENCES
from app.models.feedback import Feedback
from app.services.llm_service import LLMService, LLMError
from app.config import get_settings
from app.utils.prompt_templates import (
    INCREMENTAL_MERGE_PROMPT,
    FULL_REGENERATION_PROMPT,
)


class PreferenceService:
    """
    Service for managing user preferences using the Running Summary approach.
    
    Handles:
    - Fetching preferences for report generation
    - Updating preferences from feedback (incremental merge)
    - Full regeneration from raw feedback log
    - Preference reset
    """
    
    def __init__(self, db: AsyncSession, llm_service: LLMService | None = None):
        self.db = db
        self.llm = llm_service or LLMService()
        self.settings = get_settings()
    
    async def get_or_create_preferences(self, user_id: str) -> UserPreferences:
        """
        Get user preferences, creating default if not exists.
        
        Args:
            user_id: The user's UUID
            
        Returns:
            UserPreferences instance
        """
        result = await self.db.execute(
            select(UserPreferences).where(UserPreferences.user_id == user_id)
        )
        prefs = result.scalar_one_or_none()
        
        if prefs is None:
            prefs = UserPreferences(
                user_id=user_id,
                preference_summary=json.dumps(DEFAULT_PREFERENCES),
                raw_feedback_log=json.dumps([]),
                feedback_count=0,
            )
            self.db.add(prefs)
            await self.db.flush()
        
        return prefs
    
    async def get_summary_dict(self, user_id: str) -> dict[str, Any]:
        """
        Get preference summary as a dictionary.
        
        Args:
            user_id: The user's UUID
            
        Returns:
            Preference summary dictionary
        """
        prefs = await self.get_or_create_preferences(user_id)
        return json.loads(prefs.preference_summary)
    
    async def process_feedback(
        self, 
        user_id: str, 
        report_id: str,
        feedback_text: str
    ) -> tuple[str, list[str], bool]:
        """
        Process user feedback and update preferences.
        
        Uses incremental merge by default, triggers full regeneration
        when feedback_count reaches threshold.
        
        Args:
            user_id: The user's UUID
            report_id: The report this feedback is for
            feedback_text: The free-form feedback text
            
        Returns:
            Tuple of (feedback_id, changes_made, contradiction_detected)
        """
        import uuid
        
        prefs = await self.get_or_create_preferences(user_id)
        current_summary = json.loads(prefs.preference_summary)
        raw_log = json.loads(prefs.raw_feedback_log)
        
        # Append to raw feedback log
        raw_log.append({
            "text": feedback_text,
            "timestamp": datetime.utcnow().isoformat(),
            "report_id": report_id,
        })
        
        # Trim if too large
        if len(raw_log) > self.settings.max_raw_feedback:
            raw_log = raw_log[-self.settings.max_raw_feedback:]
        
        prefs.raw_feedback_log = json.dumps(raw_log)
        prefs.feedback_count += 1
        
        # Decide: incremental merge or full regeneration
        if prefs.feedback_count % self.settings.regeneration_threshold == 0:
            # Full regeneration
            updated_summary, changes_made, contradiction = await self._full_regeneration(raw_log)
        else:
            # Incremental merge
            updated_summary, changes_made, contradiction = await self._incremental_merge(
                current_summary, feedback_text
            )
        
        # Apply size limits to specific_rules
        if len(updated_summary.get("specific_rules", [])) > self.settings.max_specific_rules:
            updated_summary["specific_rules"] = updated_summary["specific_rules"][-self.settings.max_specific_rules:]
        
        prefs.preference_summary = json.dumps(updated_summary)
        prefs.updated_at = datetime.utcnow()
        
        # Create feedback record
        feedback_id = str(uuid.uuid4())
        feedback = Feedback(
            id=feedback_id,
            user_id=user_id,
            report_id=report_id,
            feedback_text=feedback_text,
            changes_made=json.dumps(changes_made),
        )
        self.db.add(feedback)
        
        await self.db.flush()
        
        return feedback_id, changes_made, contradiction
    
    async def _incremental_merge(
        self, 
        current_summary: dict[str, Any], 
        feedback_text: str
    ) -> tuple[dict[str, Any], list[str], bool]:
        """
        Incrementally merge new feedback into existing summary.
        
        Args:
            current_summary: Current preference summary
            feedback_text: New feedback to merge
            
        Returns:
            Tuple of (updated_summary, changes_made, contradiction_detected)
        """
        try:
            result = await self.llm.complete_json(
                system_prompt=INCREMENTAL_MERGE_PROMPT,
                user_prompt=f"""EXISTING PREFERENCES:
{json.dumps(current_summary, indent=2)}

NEW FEEDBACK FROM USER:
"{feedback_text}"

Return the updated preferences as JSON.""",
                temperature=0.3,
            )
            
            updated_summary = result.get("updated_preferences", current_summary)
            changes_made = result.get("changes_made", [])
            contradiction = result.get("contradiction_detected", False)
            
            # Ensure all required keys exist
            for key in DEFAULT_PREFERENCES.keys():
                if key not in updated_summary:
                    updated_summary[key] = current_summary.get(key, DEFAULT_PREFERENCES[key])
            
            return updated_summary, changes_made, contradiction
            
        except LLMError:
            # On error, keep existing preferences
            return current_summary, [], False
    
    async def _full_regeneration(
        self, 
        raw_log: list[dict]
    ) -> tuple[dict[str, Any], list[str], bool]:
        """
        Regenerate preference summary from all raw feedback.
        
        Args:
            raw_log: List of all feedback entries
            
        Returns:
            Tuple of (updated_summary, changes_made, contradiction_detected)
        """
        # Format feedback log for prompt
        feedback_texts = [
            f"- \"{entry['text']}\" ({entry['timestamp'][:10]})"
            for entry in raw_log
        ]
        formatted_log = "\n".join(feedback_texts)
        
        try:
            result = await self.llm.complete_json(
                system_prompt=FULL_REGENERATION_PROMPT,
                user_prompt=f"""ALL USER FEEDBACK (chronological, newest last):
{formatted_log}

Create a comprehensive preference summary based on all feedback.""",
                temperature=0.3,
            )
            
            updated_summary = result.get("preferences", DEFAULT_PREFERENCES.copy())
            
            # Ensure all required keys exist
            for key in DEFAULT_PREFERENCES.keys():
                if key not in updated_summary:
                    updated_summary[key] = DEFAULT_PREFERENCES[key]
            
            return updated_summary, ["Full preference regeneration completed"], False
            
        except LLMError:
            # On error, return defaults
            return DEFAULT_PREFERENCES.copy(), [], False
    
    async def reset_preferences(self, user_id: str) -> None:
        """
        Reset user preferences to defaults.
        
        Args:
            user_id: The user's UUID
        """
        prefs = await self.get_or_create_preferences(user_id)
        prefs.preference_summary = json.dumps(DEFAULT_PREFERENCES)
        prefs.raw_feedback_log = json.dumps([])
        prefs.feedback_count = 0
        prefs.updated_at = datetime.utcnow()
        await self.db.flush()
    
    async def update_preferences_manual(
        self, 
        user_id: str, 
        new_summary: dict[str, Any]
    ) -> dict[str, Any]:
        """
        Manually update preferences (user override).
        
        Args:
            user_id: The user's UUID
            new_summary: New preference summary to set
            
        Returns:
            Updated preference summary
        """
        prefs = await self.get_or_create_preferences(user_id)
        
        # Merge with existing to ensure all keys present
        current = json.loads(prefs.preference_summary)
        current.update(new_summary)
        
        prefs.preference_summary = json.dumps(current)
        prefs.updated_at = datetime.utcnow()
        await self.db.flush()
        
        return current

