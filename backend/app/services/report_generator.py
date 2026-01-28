"""
Report generation service.
Handles document analysis and personalized report creation.
"""

import json
import time
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.llm_service import LLMService
from app.services.preference_service import PreferenceService
from app.services.document_processor import DocumentProcessor, DocumentChunk
from app.utils.prompt_templates import (
    DOCUMENT_EXTRACTION_PROMPT,
    REPORT_GENERATION_PROMPT,
    CONTEXT_AWARE_REPORT_PROMPT,
)


class ReportGenerationResult:
    """Result of report generation."""
    
    def __init__(
        self,
        content: str,
        sections: list[dict[str, str]],
        document_type: str | None,
        preferences_applied: list[str],
        generation_time_ms: int,
    ):
        self.content = content
        self.sections = sections
        self.document_type = document_type
        self.preferences_applied = preferences_applied
        self.generation_time_ms = generation_time_ms


class ReportGenerator:
    """
    Service for generating personalized document reports.
    
    Handles:
    - Document type detection
    - Information extraction
    - Preference-aware report generation
    - Multi-chunk document processing
    """
    
    def __init__(
        self, 
        db: AsyncSession,
        llm_service: LLMService | None = None,
        doc_processor: DocumentProcessor | None = None,
    ):
        self.db = db
        self.llm = llm_service or LLMService()
        self.doc_processor = doc_processor or DocumentProcessor()
        self.preference_service = PreferenceService(db, self.llm)
    
    async def generate_report(
        self,
        user_id: str,
        document_text: str,
        last_report_content: str | None = None,
        last_feedback: str | None = None,
    ) -> ReportGenerationResult:
        """
        Generate a personalized report from document text.
        
        Args:
            user_id: The user's UUID
            document_text: Extracted text from the document
            last_report_content: Optional - previous report for comparative adjustments
            last_feedback: Optional - user's feedback on the previous report
            
        Returns:
            ReportGenerationResult with content and metadata
        """
        start_time = time.time()
        
        # 1. Get user preferences
        preferences = await self.preference_service.get_summary_dict(user_id)
        
        # 2. Chunk document if needed
        chunks = self.doc_processor.chunk_text(document_text)
        
        # 3. Extract information from document (may be multi-chunk)
        extraction = await self._extract_information(chunks)
        
        # 4. Generate personalized report (with context if available)
        report_content, sections = await self._generate_report_content(
            extraction=extraction,
            preferences=preferences,
            last_report_content=last_report_content,
            last_feedback=last_feedback,
        )
        
        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)
        
        # Build list of applied preferences
        preferences_applied = self._get_applied_preferences(preferences)
        
        # Add feedback context indicator if used
        if last_report_content and last_feedback:
            preferences_applied.append("Feedback-adjusted")
        
        return ReportGenerationResult(
            content=report_content,
            sections=sections,
            document_type=extraction.get("document_type"),
            preferences_applied=preferences_applied,
            generation_time_ms=generation_time_ms,
        )
    
    async def _extract_information(
        self, 
        chunks: list[DocumentChunk]
    ) -> dict[str, Any]:
        """
        Extract structured information from document chunks.
        
        Args:
            chunks: List of document chunks
            
        Returns:
            Dictionary with extracted information
        """
        if len(chunks) == 1:
            # Single chunk - straightforward extraction
            return await self._extract_single_chunk(chunks[0].text)
        
        # Multiple chunks - extract from each and merge
        extractions = []
        for chunk in chunks:
            extraction = await self._extract_single_chunk(chunk.text)
            extractions.append(extraction)
        
        return self._merge_extractions(extractions)
    
    async def _extract_single_chunk(self, text: str) -> dict[str, Any]:
        """Extract information from a single text chunk."""
        try:
            result = await self.llm.complete_json(
                system_prompt=DOCUMENT_EXTRACTION_PROMPT,
                user_prompt=f"Extract information from this document:\n\n{text}",
                temperature=0.2,
            )
            return result
        except Exception:
            return {
                "document_type": "unknown",
                "key_information": [],
                "summary": "Unable to extract information",
            }
    
    def _merge_extractions(self, extractions: list[dict[str, Any]]) -> dict[str, Any]:
        """Merge extractions from multiple chunks."""
        if not extractions:
            return {"document_type": "unknown", "key_information": [], "summary": ""}
        
        # Use document type from first chunk (usually most reliable)
        document_type = extractions[0].get("document_type", "unknown")
        
        # Merge key information from all chunks
        all_info = []
        for ext in extractions:
            all_info.extend(ext.get("key_information", []))
        
        # Combine summaries
        summaries = [ext.get("summary", "") for ext in extractions if ext.get("summary")]
        combined_summary = " ".join(summaries)
        
        return {
            "document_type": document_type,
            "key_information": all_info,
            "summary": combined_summary,
            "sections": extractions[0].get("sections", []),
        }
    
    async def _generate_report_content(
        self,
        extraction: dict[str, Any],
        preferences: dict[str, Any],
        last_report_content: str | None = None,
        last_feedback: str | None = None,
    ) -> tuple[str, list[dict[str, str]]]:
        """
        Generate the report content with preferences applied.
        
        Args:
            extraction: Extracted document information
            preferences: User preferences
            last_report_content: Optional - previous report for comparative adjustments
            last_feedback: Optional - user's feedback on the previous report
            
        Returns:
            Tuple of (report_content, sections)
        """
        # Build the generation prompt with preferences
        preferences_text = self._format_preferences(preferences)
        
        # Determine which prompt to use based on context availability
        has_context = last_report_content and last_feedback
        
        user_prompt = f"""DOCUMENT TYPE: {extraction.get('document_type', 'Unknown')}

EXTRACTED INFORMATION:
{json.dumps(extraction.get('key_information', []), indent=2)}

DOCUMENT SUMMARY:
{extraction.get('summary', 'No summary available')}

Generate a comprehensive report based on this information."""

        try:
            if has_context:
                # Use context-aware prompt for iterative refinement
                system_prompt = CONTEXT_AWARE_REPORT_PROMPT.format(
                    preferences=preferences_text,
                    previous_report=last_report_content,
                    user_feedback=last_feedback,
                )
            else:
                # Use standard prompt for initial generation
                system_prompt = REPORT_GENERATION_PROMPT.format(
                    preferences=preferences_text
                )
            
            report_content = await self.llm.complete(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.5,
                max_tokens=3000,
            )
            
            # Parse sections from the report (basic markdown parsing)
            sections = self._parse_sections(report_content)
            
            return report_content, sections
            
        except Exception as e:
            # Return error report
            error_content = f"# Report Generation Error\n\nUnable to generate report: {str(e)}"
            return error_content, []
    
    def _format_preferences(self, preferences: dict[str, Any]) -> str:
        """Format preferences for injection into prompt."""
        parts = []
        
        if preferences.get("formatting"):
            parts.append(f"- **Formatting**: {preferences['formatting']}")
        if preferences.get("tone"):
            parts.append(f"- **Tone**: {preferences['tone']}")
        if preferences.get("length"):
            parts.append(f"- **Length**: {preferences['length']}")
        if preferences.get("structure"):
            parts.append(f"- **Structure**: {preferences['structure']}")
        
        specific_rules = preferences.get("specific_rules", [])
        if specific_rules:
            rules_text = "\n".join(f"  - {rule}" for rule in specific_rules)
            parts.append(f"- **Specific Rules**:\n{rules_text}")
        
        return "\n".join(parts) if parts else "No specific preferences set."
    
    def _get_applied_preferences(self, preferences: dict[str, Any]) -> list[str]:
        """Get list of preference names that were applied."""
        applied = []
        for key in ["formatting", "tone", "length", "structure"]:
            if preferences.get(key):
                applied.append(key.capitalize())
        if preferences.get("specific_rules"):
            applied.append(f"{len(preferences['specific_rules'])} specific rules")
        return applied
    
    def _parse_sections(self, content: str) -> list[dict[str, str]]:
        """Parse markdown content into sections."""
        import re
        import uuid
        
        sections = []
        current_section = None
        current_content = []
        
        for line in content.split("\n"):
            # Check for header
            header_match = re.match(r'^(#{1,3})\s+(.+)$', line)
            if header_match:
                # Save previous section
                if current_section:
                    sections.append({
                        "id": str(uuid.uuid4()),
                        "title": current_section,
                        "content": "\n".join(current_content).strip(),
                    })
                current_section = header_match.group(2)
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_section:
            sections.append({
                "id": str(uuid.uuid4()),
                "title": current_section,
                "content": "\n".join(current_content).strip(),
            })
        
        return sections

