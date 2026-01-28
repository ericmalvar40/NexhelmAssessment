/**
 * Hook for managing user preferences
 */

import { useState, useCallback, useEffect } from 'react';
import { getPreferences, resetPreferences } from '../services/api';
import type { PreferencesResponse, AppError } from '../types';

interface UsePreferencesState {
  preferences: PreferencesResponse | null;
  isLoading: boolean;
  error: AppError | null;
}

interface UsePreferencesReturn extends UsePreferencesState {
  fetchPreferences: (userId: string) => Promise<void>;
  reset: (userId: string) => Promise<void>;
}

export function usePreferences(): UsePreferencesReturn {
  const [state, setState] = useState<UsePreferencesState>({
    preferences: null,
    isLoading: false,
    error: null,
  });

  const fetchPreferences = useCallback(async (userId: string) => {
    if (!userId) return;
    
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const response = await getPreferences(userId);
      setState({ preferences: response, isLoading: false, error: null });
    } catch (err) {
      const error: AppError = {
        code: (err as { code?: string }).code || 'FETCH_ERROR',
        message: (err as Error).message || 'Failed to fetch preferences',
      };
      setState(prev => ({ ...prev, isLoading: false, error }));
    }
  }, []);

  const reset = useCallback(async (userId: string) => {
    if (!userId) return;

    try {
      await resetPreferences(userId);
      await fetchPreferences(userId);
    } catch (err) {
      const error: AppError = {
        code: (err as { code?: string }).code || 'RESET_ERROR',
        message: (err as Error).message || 'Failed to reset preferences',
      };
      setState(prev => ({ ...prev, error }));
    }
  }, [fetchPreferences]);

  return {
    ...state,
    fetchPreferences,
    reset,
  };
}

