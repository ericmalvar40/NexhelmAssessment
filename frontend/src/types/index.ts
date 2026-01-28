/**
 * Type definitions for the Document Intelligence Agent
 */

// =============================================================================
// Document Types
// =============================================================================

export interface DocumentUploadResponse {
  document_id: string;
  filename: string;
  file_type: 'pdf';
  page_count: number;
  extracted_text_preview: string;
  processing_status: 'ready';
}

export interface DocumentError {
  error: 'INVALID_FILE_TYPE' | 'FILE_TOO_LARGE' | 'EMPTY_FILE' | 'PASSWORD_PROTECTED' | 'CORRUPT_FILE' | 'EXTRACTION_FAILED';
  message: string;
  max_size_mb?: number;
}

// =============================================================================
// Report Types
// =============================================================================

export interface ReportSection {
  id: string;
  title: string;
  content: string;
}

export interface ReportMetadata {
  document_type_detected: string | null;
  preferences_applied: string[];
  generation_time_ms: number;
}

export interface ReportResponse {
  report_id: string;
  content: string;
  sections: ReportSection[];
  metadata: ReportMetadata;
  generated_at: string;
}

export interface ReportGenerateRequest {
  document_id: string;
  user_id: string;
}

export interface ReportRegenerateRequest {
  document_id: string;
  user_id: string;
  /** Previous report content for comparative adjustments */
  last_report_content?: string;
  /** User's feedback on the previous report */
  last_feedback?: string;
}

export interface ReportStoreRequest {
  document_id: string;
  user_id: string;
  /** The exact report content to store */
  content: string;
  /** Parsed sections */
  sections: ReportSection[];
  /** Detected document type */
  document_type?: string | null;
}

// =============================================================================
// Feedback Types
// =============================================================================

export interface FeedbackCreate {
  user_id: string;
  report_id: string;
  feedback_text: string;
}

export interface FeedbackResponse {
  feedback_id: string;
  message: string;
  changes_made: string[];
  contradiction_detected: boolean;
}

export interface FeedbackHistoryItem {
  id: string;
  report_id: string;
  feedback_text: string;
  changes_made: string[];
  created_at: string;
}

// =============================================================================
// Preferences Types
// =============================================================================

export interface PreferenceSummary {
  formatting: string;
  tone: string;
  length: string;
  structure: string;
  specific_rules: string[];
}

export interface PreferencesResponse {
  user_id: string;
  preference_summary: PreferenceSummary;
  feedback_count: number;
  last_interaction: string | null;
}

// =============================================================================
// Application State Types
// =============================================================================

export type AppState = 
  | 'idle'           // Initial state, no document
  | 'uploading'      // Document being uploaded
  | 'processing'     // Report being generated
  | 'viewing'        // Viewing report
  | 'error';         // Error state

export interface AppError {
  code: string;
  message: string;
}

