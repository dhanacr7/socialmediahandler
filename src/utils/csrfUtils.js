// CSRF Utility Functions
let csrfToken = null;

/**
 * Fetch a fresh CSRF token from the backend
 */
export const fetchCsrfToken = async () => {
  try {
    const response = await fetch('/api/csrf-token');
    const data = await response.json();
    csrfToken = data.csrfToken;
    return csrfToken;
  } catch (error) {
    console.error('Failed to fetch CSRF token:', error);
    throw error;
  }
};

/**
 * Get the current CSRF token, fetching a new one if needed
 */
export const getCsrfToken = async () => {
  if (!csrfToken) {
    await fetchCsrfToken();
  }
  return csrfToken;
};

/**
 * Prepare headers with CSRF token for API requests
 */
export const getHeadersWithCsrf = async (additionalHeaders = {}) => {
  const token = await getCsrfToken();
  return {
    'Content-Type': 'application/json',
    'CSRF-Token': token,
    ...additionalHeaders
  };
};