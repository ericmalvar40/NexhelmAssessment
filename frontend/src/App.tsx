/**
 * Main Application Component
 * 
 * A single-page application for document analysis with personalized reports.
 */

import { useState, useCallback, useEffect } from 'react';
import { Loader2, RefreshCw } from 'lucide-react';

// Components
import { Header } from './components/Layout/Header';
import { UploadZone } from './components/Upload/UploadZone';
import { ReportView } from './components/Report/ReportView';
import { FeedbackForm } from './components/Feedback/FeedbackForm';
import { PreferencesPanel } from './components/Preferences/PreferencesPanel';
import { ComparisonView } from './components/Report/ComparisonView';

// Hooks & Services
import { useUserId } from './hooks/useUserId';
import { useUpload } from './hooks/useUpload';
import { usePreferences } from './hooks/usePreferences';
import { generateReport, submitFeedback, regenerateReport, storeReport } from './services/api';

// Types
import type { ReportResponse, AppState, AppError, DocumentUploadResponse, FeedbackResponse } from './types';

export default function App() {
  const userId = useUserId();
  
  // State
  const [appState, setAppState] = useState<AppState>('idle');
  const [currentDocument, setCurrentDocument] = useState<DocumentUploadResponse | null>(null);
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [error, setError] = useState<AppError | null>(null);
  const [showPreferences, setShowPreferences] = useState(false);
  const [isSubmittingFeedback, setIsSubmittingFeedback] = useState(false);
  
  // Comparison state
  const [showComparison, setShowComparison] = useState(false);
  const [comparisonBefore, setComparisonBefore] = useState<ReportResponse | null>(null);
  const [comparisonAfter, setComparisonAfter] = useState<ReportResponse | null>(null);
  const [comparisonChanges, setComparisonChanges] = useState<string[]>([]);
  const [isStoringNewReport, setIsStoringNewReport] = useState(false);

  // Hooks
  const { upload, isUploading, error: uploadError } = useUpload();
  const { preferences, isLoading: prefsLoading, fetchPreferences, reset: resetPreferences } = usePreferences();

  // Load preferences on mount
  useEffect(() => {
    if (userId) {
      fetchPreferences(userId);
    }
  }, [userId, fetchPreferences]);

  // Handle file upload
  const handleUpload = useCallback(async (file: File) => {
    if (!userId) return;
    
    setError(null);
    setAppState('uploading');

    const document = await upload(file, userId);
    
    if (document) {
      setCurrentDocument(document);
      setAppState('processing');
      
      // Generate report
      try {
        const reportResponse = await generateReport({
          document_id: document.document_id,
          user_id: userId,
        });
        setReport(reportResponse);
        setAppState('viewing');
        
        // Refresh preferences to show updated count
        fetchPreferences(userId);
      } catch (err) {
        setError({
          code: 'GENERATION_ERROR',
          message: (err as Error).message || 'Failed to generate report',
        });
        setAppState('error');
      }
    } else {
      setAppState('error');
    }
  }, [userId, upload, fetchPreferences]);

  // Handle feedback submission with comparison
  const handleFeedbackSubmit = useCallback(async (feedbackText: string): Promise<FeedbackResponse | null> => {
    if (!userId || !report || !currentDocument) return null;
    
    setIsSubmittingFeedback(true);
    
    try {
      // Submit feedback
      const response = await submitFeedback({
        user_id: userId,
        report_id: report.report_id,
        feedback_text: feedbackText,
      });
      
      // Always regenerate and show comparison so user can see the impact
      // Pass the current report content and feedback for context-aware generation
      try {
        const newReport = await regenerateReport({
          document_id: currentDocument.document_id,
          user_id: userId,
          // Provide context for comparative adjustments
          last_report_content: report.content,
          last_feedback: feedbackText,
        });
        
        // Show comparison
        setComparisonBefore(report);
        setComparisonAfter(newReport);
        setComparisonChanges(response.changes_made);
        setShowComparison(true);
      } catch (regenErr) {
        console.error('Failed to regenerate report for comparison:', regenErr);
      }
      
      // Refresh preferences to show updated count
      fetchPreferences(userId);
      
      return response;
    } catch (err) {
      console.error('Feedback submission error:', err);
      return null;
    } finally {
      setIsSubmittingFeedback(false);
    }
  }, [userId, report, currentDocument, fetchPreferences]);

  // Handle keeping the new report from comparison
  // Store the EXACT preview report so user gets exactly what they saw in the modal
  const handleKeepNewReport = useCallback(async () => {
    if (!currentDocument || !userId || !comparisonAfter) {
      setShowComparison(false);
      return;
    }
    
    setIsStoringNewReport(true);
    
    try {
      // Store the exact preview content (no regeneration - preserves what user saw)
      const storedReport = await storeReport({
        document_id: currentDocument.document_id,
        user_id: userId,
        content: comparisonAfter.content,
        sections: comparisonAfter.sections,
        document_type: comparisonAfter.metadata.document_type_detected,
      });
      setReport(storedReport);
    } catch (err) {
      console.error('Failed to store report:', err);
      // Fallback to preview report if storage fails (won't have PDF export but content is preserved)
      setReport(comparisonAfter);
    } finally {
      setIsStoringNewReport(false);
    }
    
    setShowComparison(false);
    setComparisonBefore(null);
    setComparisonAfter(null);
    setComparisonChanges([]);
  }, [comparisonAfter, currentDocument, userId]);

  // Handle closing comparison (keep original)
  const handleCloseComparison = useCallback(() => {
    setShowComparison(false);
    setComparisonBefore(null);
    setComparisonAfter(null);
    setComparisonChanges([]);
  }, []);

  // Handle new document (reset)
  const handleNewDocument = useCallback(() => {
    setCurrentDocument(null);
    setReport(null);
    setError(null);
    setAppState('idle');
  }, []);

  // Handle preferences reset
  const handleResetPreferences = useCallback(async () => {
    if (userId) {
      await resetPreferences(userId);
    }
  }, [userId, resetPreferences]);

  return (
    <div className="min-h-screen flex flex-col">
      <Header 
        onOpenPreferences={() => setShowPreferences(true)}
        feedbackCount={preferences?.feedback_count || 0}
      />

      <main className="flex-1 max-w-5xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        {/* Idle State - Show Upload */}
        {appState === 'idle' && (
          <div className="animate-fade-in">
            <div className="text-center mb-8">
              <h2 className="font-display text-3xl font-bold text-surface-900 mb-3">
                Upload your document
              </h2>
              <p className="text-surface-600 max-w-md mx-auto">
                Upload a PDF and I'll analyze it to create a personalized report 
                based on your preferences.
              </p>
            </div>
            
            <UploadZone
              onUpload={handleUpload}
              isUploading={isUploading}
              error={uploadError}
            />
          </div>
        )}

        {/* Uploading State */}
        {appState === 'uploading' && (
          <div className="flex flex-col items-center justify-center py-16 animate-fade-in">
            <Loader2 className="w-12 h-12 text-primary-500 animate-spin mb-4" />
            <p className="text-lg font-medium text-surface-900">
              Uploading document...
            </p>
            <p className="text-sm text-surface-500 mt-1">
              Extracting text from PDF
            </p>
          </div>
        )}

        {/* Processing State */}
        {appState === 'processing' && (
          <div className="flex flex-col items-center justify-center py-16 animate-fade-in">
            <div className="relative mb-6">
              <div className="w-16 h-16 rounded-2xl bg-primary-100 flex items-center justify-center">
                <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
              </div>
              <div className="absolute -bottom-1 -right-1 w-6 h-6 rounded-full bg-green-500 flex items-center justify-center">
                <span className="text-white text-xs">✓</span>
              </div>
            </div>
            <p className="text-lg font-medium text-surface-900">
              Generating your report...
            </p>
            <p className="text-sm text-surface-500 mt-1">
              Analyzing content and applying your preferences
            </p>
            {currentDocument && (
              <p className="text-xs text-surface-400 mt-4">
                {currentDocument.page_count} page{currentDocument.page_count !== 1 ? 's' : ''} • {currentDocument.filename}
              </p>
            )}
          </div>
        )}

        {/* Viewing State - Show Report and Feedback */}
        {appState === 'viewing' && report && currentDocument && (
          <div className="space-y-6 animate-fade-in">
            {/* New document button */}
            <div className="flex justify-end">
              <button
                onClick={handleNewDocument}
                className="btn-secondary flex items-center gap-2"
              >
                <RefreshCw className="w-4 h-4" />
                New Document
              </button>
            </div>

            {/* Report */}
            <ReportView 
              report={report} 
              documentFilename={currentDocument.filename}
            />

            {/* Feedback */}
            <FeedbackForm 
              onSubmit={handleFeedbackSubmit}
              isSubmitting={isSubmittingFeedback}
            />
          </div>
        )}

        {/* Error State */}
        {appState === 'error' && (
          <div className="flex flex-col items-center justify-center py-16 animate-fade-in">
            <div className="w-16 h-16 rounded-2xl bg-red-100 flex items-center justify-center mb-4">
              <span className="text-3xl">😕</span>
            </div>
            <p className="text-lg font-medium text-surface-900 mb-2">
              Something went wrong
            </p>
            <p className="text-sm text-surface-500 mb-6 text-center max-w-md">
              {error?.message || uploadError?.message || 'An unexpected error occurred'}
            </p>
            <button onClick={handleNewDocument} className="btn-primary">
              Try Again
            </button>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="py-4 text-center text-sm text-surface-400 border-t border-surface-100">
        <p>
          Your preferences are saved locally and improve over time with feedback.
        </p>
      </footer>

      {/* Preferences Modal */}
      {showPreferences && (
        <PreferencesPanel
          preferences={preferences}
          isLoading={prefsLoading}
          onClose={() => setShowPreferences(false)}
          onReset={handleResetPreferences}
        />
      )}

      {/* Comparison Modal */}
      {showComparison && comparisonBefore && comparisonAfter && currentDocument && (
        <ComparisonView
          beforeReport={comparisonBefore}
          afterReport={comparisonAfter}
          documentFilename={currentDocument.filename}
          changesApplied={comparisonChanges}
          onClose={handleCloseComparison}
          onKeepNew={handleKeepNewReport}
          isStoringNew={isStoringNewReport}
        />
      )}
    </div>
  );
}

