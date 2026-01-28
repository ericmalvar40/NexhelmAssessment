/**
 * API service for backend communication
 * Centralized API calls with error handling
 */

import type {
  DocumentUploadResponse,
  ReportResponse,
  ReportGenerateRequest,
  ReportRegenerateRequest,
  ReportStoreRequest,
  FeedbackCreate,
  FeedbackResponse,
  PreferencesResponse,
  PreferenceSummary,
} from '../types';

const API_BASE = '/api';

/**
 * Custom error class for API errors
 */
export class APIError extends Error {
  constructor(
    public code: string,
    message: string,
    public details?: Record<string, unknown>
  ) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * Generic fetch wrapper with error handling
 */
async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new APIError(
        errorData.error || 'UNKNOWN_ERROR',
        errorData.message || `Request failed with status ${response.status}`,
        errorData.detail
      );
    }

    return response.json();
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }
    throw new APIError('NETWORK_ERROR', 'Failed to connect to server');
  }
}

// =============================================================================
// Document API
// =============================================================================

export async function uploadDocument(
  file: File,
  userId: string
): Promise<DocumentUploadResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('user_id', userId);

  const response = await fetch(`${API_BASE}/documents/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new APIError(
      errorData.detail?.error || 'UPLOAD_FAILED',
      errorData.detail?.message || 'Failed to upload document',
      errorData.detail
    );
  }

  return response.json();
}

// =============================================================================
// Report API
// =============================================================================

export async function generateReport(
  request: ReportGenerateRequest
): Promise<ReportResponse> {
  return fetchAPI<ReportResponse>('/reports/generate', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function getReport(reportId: string): Promise<ReportResponse> {
  return fetchAPI<ReportResponse>(`/reports/${reportId}`);
}

export async function regenerateReport(
  request: ReportRegenerateRequest
): Promise<ReportResponse> {
  return fetchAPI<ReportResponse>('/reports/regenerate', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function storeReport(
  request: ReportStoreRequest
): Promise<ReportResponse> {
  return fetchAPI<ReportResponse>('/reports/store', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

export async function exportReportPdf(reportId: string): Promise<Blob> {
  const response = await fetch(`${API_BASE}/reports/${reportId}/export/pdf`);
  
  if (!response.ok) {
    throw new APIError('EXPORT_FAILED', 'Failed to export report as PDF');
  }
  
  return response.blob();
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.URL.revokeObjectURL(url);
}

// =============================================================================
// Feedback API
// =============================================================================

export async function submitFeedback(
  feedback: FeedbackCreate
): Promise<FeedbackResponse> {
  return fetchAPI<FeedbackResponse>('/feedback', {
    method: 'POST',
    body: JSON.stringify(feedback),
  });
}

// =============================================================================
// Preferences API
// =============================================================================

export async function getPreferences(
  userId: string
): Promise<PreferencesResponse> {
  return fetchAPI<PreferencesResponse>(`/preferences/${userId}`);
}

export async function updatePreferences(
  userId: string,
  preferences: PreferenceSummary
): Promise<PreferencesResponse> {
  return fetchAPI<PreferencesResponse>(`/preferences/${userId}`, {
    method: 'PUT',
    body: JSON.stringify({ preference_summary: preferences }),
  });
}

export async function resetPreferences(
  userId: string
): Promise<{ reset: boolean; message: string }> {
  return fetchAPI(`/preferences/${userId}`, {
    method: 'DELETE',
  });
}

