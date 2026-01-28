/**
 * Side-by-side comparison view component
 * Shows the report before and after feedback was applied
 */

import { ArrowRight, X, Sparkles, Loader2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import type { ReportResponse } from '../../types';

interface ComparisonViewProps {
  beforeReport: ReportResponse;
  afterReport: ReportResponse;
  documentFilename: string;
  changesApplied: string[];
  onClose: () => void;
  onKeepNew: () => void;
  isStoringNew?: boolean;
}

export function ComparisonView({
  beforeReport,
  afterReport,
  documentFilename,
  changesApplied,
  onClose,
  onKeepNew,
  isStoringNew = false,
}: ComparisonViewProps) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-surface-900/30 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-6xl bg-white rounded-2xl shadow-2xl overflow-hidden animate-slide-up max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-surface-100 bg-gradient-to-r from-primary-50 to-green-50 flex items-center justify-between">
          <div>
            <h2 className="font-display font-semibold text-lg text-surface-900 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-primary-500" />
              See How Your Feedback Changed the Report
            </h2>
            <p className="text-sm text-surface-600 mt-0.5">
              {documentFilename}
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-surface-400 hover:text-surface-600 hover:bg-white/50 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Changes Applied Banner */}
        {changesApplied.length > 0 && (
          <div className="px-6 py-3 bg-green-50 border-b border-green-100">
            <p className="text-sm font-medium text-green-800 mb-1">Changes Applied:</p>
            <div className="flex flex-wrap gap-2">
              {changesApplied.map((change, i) => (
                <span
                  key={i}
                  className="inline-flex items-center px-2.5 py-1 rounded-full bg-green-100 text-green-700 text-xs"
                >
                  {change}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Comparison Grid */}
        <div className="flex-1 overflow-hidden flex">
          {/* Before Panel */}
          <div className="flex-1 flex flex-col border-r border-surface-200 overflow-hidden">
            <div className="px-4 py-3 bg-surface-100 border-b border-surface-200">
              <h3 className="font-medium text-surface-700 text-sm">Before Feedback</h3>
            </div>
            <div className="flex-1 overflow-y-auto p-4">
              <div className="prose prose-sm max-w-none text-surface-600">
                <ReactMarkdown>{beforeReport.content}</ReactMarkdown>
              </div>
            </div>
          </div>

          {/* Arrow Divider */}
          <div className="flex items-center justify-center w-12 bg-surface-50">
            <ArrowRight className="w-5 h-5 text-primary-500" />
          </div>

          {/* After Panel */}
          <div className="flex-1 flex flex-col overflow-hidden">
            <div className="px-4 py-3 bg-green-100 border-b border-green-200">
              <h3 className="font-medium text-green-800 text-sm">After Feedback</h3>
            </div>
            <div className="flex-1 overflow-y-auto p-4">
              <div className="prose prose-sm max-w-none">
                <ReactMarkdown>{afterReport.content}</ReactMarkdown>
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-surface-100 bg-surface-50 flex items-center justify-between">
          <p className="text-sm text-surface-500">
            Your preferences have been saved and will be applied to future reports.
          </p>
          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              disabled={isStoringNew}
              className="btn-secondary disabled:opacity-50"
            >
              Keep Original
            </button>
            <button
              onClick={onKeepNew}
              disabled={isStoringNew}
              className="btn-primary flex items-center gap-2 disabled:opacity-50"
            >
              {isStoringNew ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Saving...
                </>
              ) : (
                'Use Updated Report'
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

