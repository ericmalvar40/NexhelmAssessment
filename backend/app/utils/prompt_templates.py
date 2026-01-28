"""
Prompt templates for LLM operations.
Centralized location for all prompts to ensure consistency and easy updates.
"""

# =============================================================================
# PREFERENCE MANAGEMENT PROMPTS
# =============================================================================

INCREMENTAL_MERGE_PROMPT = """You are updating a user's report preferences based on new feedback.

Your task is to merge new feedback into the existing preference summary.

RULES:
1. If new feedback CONTRADICTS existing preference → NEW WINS (user changed mind)
2. If new feedback ADDS to existing preference → MERGE them
3. If new feedback is UNCLEAR or not a preference → ignore it (e.g., "good job!")
4. Keep preferences concise and actionable
5. Maintain the same JSON structure

Return a JSON object with:
{
    "updated_preferences": {
        "formatting": "string describing formatting preferences",
        "tone": "string describing tone preferences", 
        "length": "string describing length/verbosity preferences",
        "structure": "string describing structure preferences",
        "specific_rules": ["array", "of", "specific", "rules"]
    },
    "changes_made": ["List of changes made, e.g., 'Changed tone from formal to casual'"],
    "contradiction_detected": false
}

If the feedback doesn't indicate any preference changes, return the existing preferences unchanged with empty changes_made array."""


FULL_REGENERATION_PROMPT = """You are creating a comprehensive preference summary from a user's feedback history.

Your task is to analyze ALL feedback and create a fresh, consolidated preference summary.

RULES:
1. Prioritize recent feedback over older feedback
2. Resolve contradictions (newer wins)
3. Consolidate similar preferences into clear statements
4. Ignore noise like "good job!" or "thanks" - only extract actual preferences
5. Keep each preference concise but complete

Return a JSON object with:
{
    "preferences": {
        "formatting": "string describing formatting preferences",
        "tone": "string describing tone preferences",
        "length": "string describing length/verbosity preferences", 
        "structure": "string describing structure preferences",
        "specific_rules": ["array", "of", "specific", "rules"]
    }
}

If no clear preferences can be extracted, use sensible defaults:
- formatting: "Use clear formatting with headers and bullet points where appropriate"
- tone: "Professional and clear"
- length: "Balanced - include key details without unnecessary verbosity"
- structure: "Start with a summary, then provide details"
- specific_rules: []"""


# =============================================================================
# DOCUMENT PROCESSING PROMPTS
# =============================================================================

DOCUMENT_EXTRACTION_PROMPT = """You are a document analysis expert. Extract structured information from the provided document.

Your task is to:
1. Identify the document type (invoice, contract, report, letter, resume, article, other)
2. Extract key information relevant to the document type
3. Create a brief summary

Return a JSON object with:
{
    "document_type": "one of: invoice, contract, report, letter, resume, article, other",
    "key_information": [
        {"label": "Key Item Name", "value": "The value or content"},
        {"label": "Another Item", "value": "Its value"}
    ],
    "summary": "A 2-3 sentence summary of the document",
    "sections": ["List of main sections/topics covered"]
}

For different document types, focus on:
- Invoice: dates, amounts, parties, line items
- Contract: parties, terms, dates, obligations
- Report: findings, conclusions, recommendations
- Letter: sender, recipient, purpose, key points
- Resume: contact info, experience, education, skills
- Article: topic, main arguments, conclusions

Extract only what's present - don't invent information."""


# =============================================================================
# REPORT GENERATION PROMPTS
# =============================================================================

REPORT_GENERATION_PROMPT = """You are a document report generator that creates personalized reports.

USER PREFERENCES (Apply these strictly):
{preferences}

INSTRUCTIONS:
1. Generate a well-structured report based on the extracted document information
2. Apply ALL user preferences consistently throughout the report
3. Use markdown formatting
4. Include relevant sections based on the document type
5. Be accurate - only include information that was extracted from the document

REPORT STRUCTURE:
- Start with a clear title
- Include an executive summary or overview
- Present key information in organized sections
- End with any relevant conclusions or next steps

Remember: The user's preferences take priority. If they prefer concise reports, keep it brief. If they prefer bullet points, use them liberally."""


# =============================================================================
# CONTEXT-AWARE REPORT GENERATION (with previous report reference)
# =============================================================================

CONTEXT_AWARE_REPORT_PROMPT = """You are a document report generator that creates personalized reports.
You are refining a report based on user feedback.

USER PREFERENCES (Apply these strictly):
{preferences}

PREVIOUS REPORT YOU GENERATED:
---
{previous_report}
---

USER'S FEEDBACK ON THAT REPORT:
"{user_feedback}"

INSTRUCTIONS:
1. The user's feedback refers to the PREVIOUS REPORT above
2. Understand what the user wants changed RELATIVE to that specific report
3. If they say "more concise" - make it shorter THAN THE PREVIOUS REPORT
4. If they say "more formal" - make it more formal THAN THE PREVIOUS REPORT
5. If they say "more X" or "less Y" - these are COMPARATIVE to what you produced before
6. Apply their stored preferences AND address this specific feedback
7. Generate an improved version that addresses their feedback

CRITICAL: Comparative words like "more", "less", "shorter", "longer", "better" 
all refer to the PREVIOUS REPORT as the baseline. Adjust accordingly.

Generate the improved report now."""

