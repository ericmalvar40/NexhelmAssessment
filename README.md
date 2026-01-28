# Document Intelligence Agent

A single-page application that analyzes documents and generates personalized reports. The agent learns from user feedback over time, adapting report format, tone, length, and structure to individual preferences.

## Overview

Upload a PDF document → Get a personalized report → Provide feedback → Watch the agent improve.

The key feature is **persistent memory**: the more feedback you provide, the more personalized your reports become. Say "make it more concise" twice, and the report actually gets shorter each time.

---

## How to Run Locally

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "OPENAI_API_KEY=your-api-key-here" > .env

# Run server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Architecture

### System Overview

```
┌──────────────────────────────────────────────────────────────┐
│                     FRONTEND (React)                         │
│  UploadZone → ReportView → FeedbackForm → ComparisonView     │
└──────────────────────────────────────────────────────────────┘
                            ↕ REST API
┌──────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                         │
│                                                              │
│  ┌─────────────────┐  ┌─────────────────┐                   │
│  │ DocumentProcessor│  │ ReportGenerator │                   │
│  │ (PDF → Text)    │  │ (Text → Report) │                   │
│  └─────────────────┘  └─────────────────┘                   │
│                                                              │
│  ┌─────────────────┐  ┌─────────────────┐                   │
│  │PreferenceService│  │  PDFGenerator   │                   │
│  │(Feedback→Prefs) │  │ (Report → PDF)  │                   │
│  └─────────────────┘  └─────────────────┘                   │
└──────────────────────────────────────────────────────────────┘
                            ↕
┌──────────────────────────────────────────────────────────────┐
│                   STORAGE (SQLite)                           │
│  Users | Documents | Reports | Feedback | Preferences        │
└──────────────────────────────────────────────────────────────┘
```

### Key Flow: Feedback → Preference Update → Report Generation

```
1. USER SUBMITS FEEDBACK
   "Make it more concise"
              ↓
2. PREFERENCE SERVICE
   ┌─────────────────────────────────────────────┐
   │ Current preferences:                        │
   │   length: "Balanced"                        │
   │                                             │
   │ LLM analyzes feedback and updates:          │
   │   length: "Concise - key information only"  │
   │                                             │
   │ Stored in: preference_summary (JSON)        │
   │ Raw log:   raw_feedback_log (append-only)   │
   └─────────────────────────────────────────────┘
              ↓
3. REGENERATE REPORT (with context)
   ┌─────────────────────────────────────────────┐
   │ LLM receives:                               │
   │   - Document content                        │
   │   - Updated preferences                     │
   │   - PREVIOUS REPORT (as baseline)           │
   │   - USER FEEDBACK ("more concise")          │
   │                                             │
   │ LLM understands: "more concise" means       │
   │ shorter THAN THE PREVIOUS REPORT            │
   └─────────────────────────────────────────────┘
              ↓
4. SIDE-BY-SIDE COMPARISON
   User sees before/after and chooses to keep or discard
```

### Preference Structure & Limitations

**Current Structure** (stored as JSON in SQLite):

```json
{
  "formatting": "Use bullet points and clear headers",
  "tone": "Professional but approachable",
  "length": "Concise - key information only",
  "structure": "Start with summary, then details",
  "specific_rules": ["Always include a conclusion", "Use tables for numerical data"]
}
```

**How It Works**:
- Each preference dimension is a **text description** (not a numeric value)
- LLM extracts preferences from feedback and updates these fields
- When generating reports, these descriptions are injected into the prompt

---

## Challenges While Developing

### 1. The "Comparative Feedback" Problem

**Challenge**: Users give feedback like "more concise", "more formal", "shorter". These are comparative words that need a reference point.

**Initial approach**: Store preferences as categories (`length: "concise"`). But when a user says "more concise" twice, the system had nowhere to go—it was already at "concise".

**Solution**: Pass the previous report content to the LLM along with the feedback. The LLM can now interpret "more concise" as "shorter than THIS specific report".

### 2. Preference Extraction from Natural Language

**Challenge**: Users give varied feedback: "use bullet points", "too formal", "I like headers", "good job!". Need to extract actionable preferences and ignore noise.

**Solution**: LLM-based preference extraction with clear rules:
- Contradictions: newer feedback wins
- Additions: merge with existing
- Noise ("good job!"): ignore

### 3. Balancing Stored Preferences vs. Immediate Feedback

**Challenge**: Stored preferences represent long-term patterns, but immediate feedback should take priority for the current report.

**Solution**: Two-layer system:
- **Stored preferences**: Applied to all future reports
- **Immediate context**: Previous report + feedback passed directly to LLM for this specific regeneration

### 4. Handling Contradictory Feedback

**Challenge**: Users change their minds. "Make it more formal" in week 1, then "make it casual" in week 2. The system needs to handle contradictions gracefully without confusing the preference state.

**Solution**: Clear precedence rules in the LLM prompt:
- **Newer feedback always wins** over older feedback
- Explicit contradiction detection flag in the response
- Raw feedback log preserved (append-only) so we can trace history if needed

### 5. Token/Context Window Management

**Challenge**: Context-aware generation requires sending: document content (can be 10+ pages), user preferences, previous report (full content), and current feedback. This can easily exceed LLM context limits.

**Solution**: 
- **Document chunking**: Split long documents, extract from each chunk, merge results
- **Prompt optimization**: Only include relevant preference fields, not empty ones
- **Selective context**: For very long previous reports, the essential structure is preserved while verbose sections are summarized

---

## What Should Be Improved With More Time

### 1. Vector Database for Semantic Memory

**Current**: Simple JSON storage for preferences.

**Improvement**: Use a vector database (ChromaDB, Pinecone) to store feedback embeddings. When generating a report, retrieve semantically similar past feedback for more nuanced personalization.

```
User uploads invoice → System recalls:
"Last time with invoices, user wanted line items as a table"
```

### 2. Document Type-Specific Preferences

**Current**: One preference set per user.

**Improvement**: Separate preferences per document type:
```
invoices: { format: "table-heavy", length: "concise" }
contracts: { format: "detailed", tone: "formal" }
```

### 3. Multi-Document Support

**Current**: PDF only.

**Improvement**: Add DOCX, images (OCR), and scanned PDFs.

### 4. Feedback Quality Indicators

**Current**: All feedback treated equally.

**Improvement**: Track which feedback led to user satisfaction (did they keep the regenerated report?). Weight successful feedback higher in preference extraction.

### 5. Undo/History

**Current**: Can reset all preferences.

**Improvement**: Version history for preferences with undo capability. "Revert to preferences from 3 feedbacks ago."

### 6. Real-time Streaming

**Current**: Wait for full report generation.

**Improvement**: Stream report chunks as they're generated for better perceived performance.

### 7. Testing

**Current**: No automated tests.

**Improvement**: 
- Unit tests for preference merging logic
- Integration tests for the feedback → regeneration flow
- E2E tests with Playwright

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React, TypeScript, Tailwind CSS, Vite |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite (easily swappable to PostgreSQL) |
| LLM | OpenAI GPT-4 |
| PDF Processing | PyMuPDF |
| PDF Generation | ReportLab |

