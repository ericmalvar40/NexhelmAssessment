/**
 * Document upload zone component
 */

import { useState, useCallback, useRef } from 'react';
import { Upload, FileText, AlertCircle, Loader2 } from 'lucide-react';

interface UploadZoneProps {
  onUpload: (file: File) => void;
  isUploading: boolean;
  error?: { message: string } | null;
}

export function UploadZone({ onUpload, isUploading, error }: UploadZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    const file = e.dataTransfer.files[0];
    if (file && file.type === 'application/pdf') {
      onUpload(file);
    }
  }, [onUpload]);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      onUpload(file);
    }
  }, [onUpload]);

  const handleClick = useCallback(() => {
    fileInputRef.current?.click();
  }, []);

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div
        onClick={handleClick}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`
          relative cursor-pointer rounded-2xl border-2 border-dashed p-12 text-center transition-all duration-300
          ${isDragging 
            ? 'border-primary-500 bg-primary-50 scale-[1.02]' 
            : 'border-surface-300 bg-white hover:border-primary-400 hover:bg-primary-50/30'
          }
          ${isUploading ? 'pointer-events-none opacity-70' : ''}
        `}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={handleFileSelect}
          className="hidden"
        />
        
        <div className="flex flex-col items-center gap-4">
          {isUploading ? (
            <>
              <div className="w-16 h-16 rounded-2xl bg-primary-100 flex items-center justify-center">
                <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
              </div>
              <div>
                <p className="text-lg font-medium text-surface-900">
                  Processing document...
                </p>
                <p className="text-sm text-surface-500 mt-1">
                  Extracting text and analyzing content
                </p>
              </div>
            </>
          ) : (
            <>
              <div className={`
                w-16 h-16 rounded-2xl flex items-center justify-center transition-colors
                ${isDragging ? 'bg-primary-200' : 'bg-surface-100'}
              `}>
                {isDragging ? (
                  <FileText className="w-8 h-8 text-primary-600" />
                ) : (
                  <Upload className="w-8 h-8 text-surface-400" />
                )}
              </div>
              <div>
                <p className="text-lg font-medium text-surface-900">
                  {isDragging ? 'Drop your PDF here' : 'Upload a PDF document'}
                </p>
                <p className="text-sm text-surface-500 mt-1">
                  Drag and drop or click to browse
                </p>
              </div>
              <p className="text-xs text-surface-400 mt-2">
                Maximum file size: 10MB
              </p>
            </>
          )}
        </div>
      </div>

      {/* Error message */}
      {error && (
        <div className="mt-4 p-4 rounded-xl bg-red-50 border border-red-200 flex items-start gap-3 animate-fade-in">
          <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-medium text-red-800">Upload failed</p>
            <p className="text-sm text-red-600 mt-0.5">{error.message}</p>
          </div>
        </div>
      )}
    </div>
  );
}

