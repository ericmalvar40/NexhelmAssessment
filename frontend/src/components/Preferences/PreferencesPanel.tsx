/**
 * Preferences panel/modal component
 */

import { X, RotateCcw, Loader2 } from 'lucide-react';
import type { PreferencesResponse } from '../../types';

interface PreferencesPanelProps {
  preferences: PreferencesResponse | null;
  isLoading: boolean;
  onClose: () => void;
  onReset: () => Promise<void>;
}

export function PreferencesPanel({ 
  preferences, 
  isLoading, 
  onClose, 
  onReset 
}: PreferencesPanelProps) {
  const handleReset = async () => {
    if (window.confirm('Are you sure you want to reset all preferences? This cannot be undone.')) {
      await onReset();
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-surface-900/20 backdrop-blur-sm animate-fade-in"
        onClick={onClose}
      />
      
      {/* Panel */}
      <div className="relative w-full max-w-lg bg-white rounded-2xl shadow-xl animate-slide-up overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 border-b border-surface-100 flex items-center justify-between">
          <h2 className="font-display font-semibold text-lg text-surface-900">
            Your Preferences
          </h2>
          <button
            onClick={onClose}
            className="p-2 text-surface-400 hover:text-surface-600 hover:bg-surface-100 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="px-6 py-5 max-h-[60vh] overflow-y-auto">
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="w-6 h-6 text-primary-500 animate-spin" />
            </div>
          ) : preferences ? (
            <div className="space-y-5">
              <div className="text-sm text-surface-500 mb-4">
                These preferences are learned from your feedback and applied to all reports.
              </div>

              <PreferenceItem
                label="Formatting"
                value={preferences.preference_summary.formatting}
              />
              <PreferenceItem
                label="Tone"
                value={preferences.preference_summary.tone}
              />
              <PreferenceItem
                label="Length"
                value={preferences.preference_summary.length}
              />
              <PreferenceItem
                label="Structure"
                value={preferences.preference_summary.structure}
              />

              {preferences.preference_summary.specific_rules.length > 0 && (
                <div>
                  <p className="text-sm font-medium text-surface-700 mb-2">Specific Rules</p>
                  <ul className="space-y-1.5">
                    {preferences.preference_summary.specific_rules.map((rule, i) => (
                      <li 
                        key={i}
                        className="text-sm text-surface-600 pl-4 relative before:content-['•'] before:absolute before:left-0 before:text-primary-500"
                      >
                        {rule}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="pt-3 border-t border-surface-100">
                <p className="text-sm text-surface-500">
                  Total feedback received: <span className="font-medium text-surface-700">{preferences.feedback_count}</span>
                </p>
              </div>
            </div>
          ) : (
            <p className="text-center text-surface-500 py-8">
              No preferences found
            </p>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-surface-100 bg-surface-50 flex justify-between">
          <button
            onClick={handleReset}
            className="flex items-center gap-2 px-4 py-2 text-sm text-red-600 hover:text-red-700 hover:bg-red-50 rounded-lg transition-colors"
          >
            <RotateCcw className="w-4 h-4" />
            Reset to Defaults
          </button>
          
          <button
            onClick={onClose}
            className="btn-secondary"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

function PreferenceItem({ label, value }: { label: string; value: string }) {
  if (!value) return null;
  
  return (
    <div>
      <p className="text-sm font-medium text-surface-700 mb-1">{label}</p>
      <p className="text-sm text-surface-600 bg-surface-50 rounded-lg px-3 py-2">
        {value}
      </p>
    </div>
  );
}

