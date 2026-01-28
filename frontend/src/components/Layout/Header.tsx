/**
 * Application header component
 */

import { FileText, Settings } from 'lucide-react';

interface HeaderProps {
  onOpenPreferences?: () => void;
  feedbackCount?: number;
}

export function Header({ onOpenPreferences, feedbackCount = 0 }: HeaderProps) {
  return (
    <header className="bg-white border-b border-surface-200/50 sticky top-0 z-10">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Title */}
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 text-white shadow-sm">
              <FileText className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-display font-semibold text-surface-900">
                Document Intelligence
              </h1>
              <p className="text-xs text-surface-500">
                AI-powered document analysis
              </p>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-4">
            {feedbackCount > 0 && (
              <div className="text-sm text-surface-500">
                <span className="font-medium text-primary-600">{feedbackCount}</span>
                {' '}feedback{feedbackCount !== 1 ? 's' : ''} learned
              </div>
            )}
            
            {onOpenPreferences && (
              <button
                onClick={onOpenPreferences}
                className="flex items-center gap-2 px-3 py-2 text-sm text-surface-600 hover:text-surface-900 hover:bg-surface-100 rounded-lg transition-colors"
                title="View preferences"
              >
                <Settings className="w-4 h-4" />
                <span className="hidden sm:inline">Preferences</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}

