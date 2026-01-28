/**
 * Hook for managing user ID
 */

import { useState, useEffect } from 'react';
import { getUserId } from '../utils/storage';

export function useUserId(): string {
  const [userId, setUserId] = useState<string>('');

  useEffect(() => {
    setUserId(getUserId());
  }, []);

  return userId;
}

