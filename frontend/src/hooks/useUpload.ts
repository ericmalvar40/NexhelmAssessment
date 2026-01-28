/**
 * Hook for document upload functionality
 */

import { useState, useCallback } from 'react';
import { uploadDocument } from '../services/api';
import type { DocumentUploadResponse, AppError } from '../types';

interface UseUploadState {
  isUploading: boolean;
  uploadedDocument: DocumentUploadResponse | null;
  error: AppError | null;
}

interface UseUploadReturn extends UseUploadState {
  upload: (file: File, userId: string) => Promise<DocumentUploadResponse | null>;
  reset: () => void;
}

export function useUpload(): UseUploadReturn {
  const [state, setState] = useState<UseUploadState>({
    isUploading: false,
    uploadedDocument: null,
    error: null,
  });

  const upload = useCallback(async (file: File, userId: string): Promise<DocumentUploadResponse | null> => {
    setState({ isUploading: true, uploadedDocument: null, error: null });

    try {
      const response = await uploadDocument(file, userId);
      setState({ isUploading: false, uploadedDocument: response, error: null });
      return response;
    } catch (err) {
      const error: AppError = {
        code: (err as { code?: string }).code || 'UPLOAD_ERROR',
        message: (err as Error).message || 'Failed to upload document',
      };
      setState({ isUploading: false, uploadedDocument: null, error });
      return null;
    }
  }, []);

  const reset = useCallback(() => {
    setState({ isUploading: false, uploadedDocument: null, error: null });
  }, []);

  return {
    ...state,
    upload,
    reset,
  };
}

