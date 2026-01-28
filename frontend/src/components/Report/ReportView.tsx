/**
 * Report viewer component
 */

import { Clock, FileType, Sparkles, Copy, Check, Download, Loader2 } from 'lucide-react';
import { useState, useCallback } from 'react';
import ReactMarkdown from 'react-markdown';
import { exportReportPdf, downloadBlob } from '../../services/api';
import type { ReportResponse } from '../../types';

interface ReportViewProps {
  report: ReportResponse;
  documentFilename: string;
  title?: string;
  compact?: boolean;
}

export function ReportView({ report, documentFilename, title = "Document Report", compact = false }: ReportViewProps) {
  const [copied, setCopied] = useState(false);
  const [exporting, setExporting] = useState(false);

  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(report.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  }, [report.content]);

  const handleExportPdf = useCallback(async () => {
    if (report.report_id === 'preview') return; // Can't export preview
    
    setExporting(true);
    try {
      const blob = await exportReportPdf(report.report_id);
      const filename = documentFilename.replace(/\.[^/.]+$/, '') + '_report.pdf';
      downloadBlob(blob, filename);
    } catch (err) {
      console.error('Failed to export PDF:', err);
    } finally {
      setExporting(false);
    }
  }, [report.report_id, documentFilename]);

  return (
    <div className={`card overflow-hidden ${compact ? '' : 'animate-slide-up'}`}>
      {/* Header */}
      <div className="px-6 py-4 border-b border-surface-100 bg-surface-50/50">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="font-display font-semibold text-lg text-surface-900">
              {title}
            </h2>
            <p className="text-sm text-surface-500 mt-0.5">
              {documentFilename}
            </p>
          </div>
          <div className="flex items-center gap-2">
            {report.report_id !== 'preview' && (
              <button
                onClick={handleExportPdf}
                disabled={exporting}
                className="flex items-center gap-2 px-3 py-1.5 text-sm text-surface-600 hover:text-surface-900 hover:bg-surface-100 rounded-lg transition-colors disabled:opacity-50"
                title="Export as PDF"
              >
                {exporting ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Download className="w-4 h-4" />
                )}
                <span className="hidden sm:inline">PDF</span>
              </button>
            )}
            <button
              onClick={handleCopy}
              className="flex items-center gap-2 px-3 py-1.5 text-sm text-surface-600 hover:text-surface-900 hover:bg-surface-100 rounded-lg transition-colors"
            >
              {copied ? (
                <>
                  <Check className="w-4 h-4 text-green-500" />
                  <span className="text-green-600">Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4" />
                  <span>Copy</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Metadata pills */}
        <div className="flex flex-wrap items-center gap-2 mt-3">
          {report.metadata.document_type_detected && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-primary-100 text-primary-700 text-xs font-medium">
              <FileType className="w-3 h-3" />
              {report.metadata.document_type_detected}
            </span>
          )}
          
          {report.metadata.preferences_applied.length > 0 && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-green-100 text-green-700 text-xs font-medium">
              <Sparkles className="w-3 h-3" />
              {report.metadata.preferences_applied.length} preferences applied
            </span>
          )}
          
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-surface-100 text-surface-600 text-xs">
            <Clock className="w-3 h-3" />
            {(report.metadata.generation_time_ms / 1000).toFixed(1)}s
          </span>
        </div>
      </div>

      {/* Content */}
      <div className="px-6 py-6">
        <div className="prose max-w-none">
          <ReactMarkdown>{report.content}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
}

