/**
 * Local storage utilities for user identification
 */

const USER_ID_KEY = 'doc_intel_user_id';

/**
 * Generate a UUID v4
 */
function generateUUID(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    const v = c === 'x' ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
}

/**
 * Get the user ID from storage, creating one if it doesn't exist
 */
export function getUserId(): string {
  let userId = localStorage.getItem(USER_ID_KEY);
  
  if (!userId) {
    userId = generateUUID();
    localStorage.setItem(USER_ID_KEY, userId);
  }
  
  return userId;
}

/**
 * Clear the stored user ID (for testing/reset purposes)
 */
export function clearUserId(): void {
  localStorage.removeItem(USER_ID_KEY);
}

