/**
 * Feedback submission form component
 */

import { useState, useCallback } from 'react';
import { Send, CheckCircle, Loader2, MessageSquare } from 'lucide-react';
import type { FeedbackResponse } from '../../types';

interface FeedbackFormProps {
  onSubmit: (text: string) => Promise<FeedbackResponse | null>;
  isSubmitting?: boolean;
}

export function FeedbackForm({ onSubmit, isSubmitting = false }: FeedbackFormProps) {
  const [feedbackText, setFeedbackText] = useState('');
  const [lastResponse, setLastResponse] = useState<FeedbackResponse | null>(null);
  const [showSuccess, setShowSuccess] = useState(false);

  const handleSubmit = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!feedbackText.trim() || isSubmitting) return;

    const response = await onSubmit(feedbackText.trim());
    
    if (response) {
      setLastResponse(response);
      setShowSuccess(true);
      setFeedbackText('');
      
      // Hide success message after 5 seconds
      setTimeout(() => {
        setShowSuccess(false);
      }, 5000);
    }
  }, [feedbackText, isSubmitting, onSubmit]);

  const placeholderExamples = [
    "Make reports more concise",
    "Use bullet points instead of paragraphs",
    "Keep the tone more casual",
    "Always include a summary at the top",
  ];

  const randomPlaceholder = placeholderExamples[Math.floor(Math.random() * placeholderExamples.length)];

  return (
    <div className="card p-6 animate-slide-up" style={{ animationDelay: '100ms' }}>
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-xl bg-primary-100 flex items-center justify-center">
          <MessageSquare className="w-5 h-5 text-primary-600" />
        </div>
        <div>
          <h3 className="font-semibold text-surface-900">Share Your Feedback</h3>
          <p className="text-sm text-surface-500">Help me improve future reports</p>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <textarea
          value={feedbackText}
          onChange={(e) => setFeedbackText(e.target.value)}
          placeholder={`e.g., "${randomPlaceholder}"`}
          className="textarea h-24 mb-3"
          disabled={isSubmitting}
          maxLength={2000}
        />
        
        <div className="flex items-center justify-between">
          <p className="text-xs text-surface-400">
            Your feedback helps personalize future reports
          </p>
          
          <button
            type="submit"
            disabled={!feedbackText.trim() || isSubmitting}
            className="btn-primary flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                Send Feedback
              </>
            )}
          </button>
        </div>
      </form>

      {/* Success message */}
      {showSuccess && lastResponse && (
        <div className="mt-4 p-4 rounded-xl bg-green-50 border border-green-200 animate-fade-in">
          <div className="flex items-start gap-3">
            <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-medium text-green-800">{lastResponse.message}</p>
              {lastResponse.changes_made.length > 0 && (
                <ul className="mt-2 space-y-1">
                  {lastResponse.changes_made.map((change, i) => (
                    <li key={i} className="text-sm text-green-700">• {change}</li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

