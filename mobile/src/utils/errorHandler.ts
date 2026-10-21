/**
 * Error Handler Utility
 * Centralized error handling with user-friendly messages
 */

import { AxiosError } from 'axios';
import { Alert } from 'react-native';
import { ERROR_MESSAGES } from './constants';

export interface ApiError {
  message: string;
  statusCode?: number;
  details?: any;
}

/**
 * Extract user-friendly error message from API error
 */
export const getErrorMessage = (error: unknown): string => {
  if (error instanceof AxiosError) {
    // Network error
    if (!error.response) {
      return ERROR_MESSAGES.NETWORK_ERROR;
    }

    // HTTP status codes
    const statusCode = error.response.status;
    const errorData = error.response.data;

    switch (statusCode) {
      case 400:
        return errorData?.detail || 'Invalid request. Please check your input.';
      case 401:
        return ERROR_MESSAGES.UNAUTHORIZED;
      case 403:
        return 'You do not have permission to perform this action.';
      case 404:
        return 'The requested resource was not found.';
      case 422:
        // Validation errors from FastAPI
        if (errorData?.detail && Array.isArray(errorData.detail)) {
          const validationErrors = errorData.detail
            .map((err: any) => {
              const field = err.loc?.[err.loc.length - 1] || 'field';
              return `${field}: ${err.msg}`;
            })
            .join('\n');
          return validationErrors || 'Validation error.';
        }
        return errorData?.detail || 'Validation error. Please check your input.';
      case 429:
        return 'Too many requests. Please slow down and try again.';
      case 500:
        return ERROR_MESSAGES.SERVER_ERROR;
      case 503:
        return 'Service temporarily unavailable. Please try again later.';
      default:
        return errorData?.detail || ERROR_MESSAGES.SERVER_ERROR;
    }
  }

  // Generic errors
  if (error instanceof Error) {
    return error.message;
  }

  return 'An unexpected error occurred.';
};

/**
 * Show error alert to user
 */
export const showErrorAlert = (
  error: unknown,
  title: string = 'Error',
  onDismiss?: () => void
) => {
  const message = getErrorMessage(error);

  Alert.alert(title, message, [
    {
      text: 'OK',
      onPress: onDismiss,
    },
  ]);
};

/**
 * Log error for debugging (in production, send to error tracking service)
 */
export const logError = (error: unknown, context?: string) => {
  if (__DEV__) {
    console.error(`[ERROR${context ? ` - ${context}` : ''}]:`, error);

    if (error instanceof AxiosError) {
      console.error('Request:', error.config?.url, error.config?.method);
      console.error('Status:', error.response?.status);
      console.error('Data:', error.response?.data);
    }
  }

  // TODO: In production, send to error tracking service (Sentry, etc.)
};

/**
 * Handle API error with logging and alert
 */
export const handleApiError = (
  error: unknown,
  context: string,
  showAlert: boolean = true,
  onDismiss?: () => void
): ApiError => {
  logError(error, context);

  const apiError: ApiError = {
    message: getErrorMessage(error),
    statusCode: error instanceof AxiosError ? error.response?.status : undefined,
    details: error instanceof AxiosError ? error.response?.data : undefined,
  };

  if (showAlert) {
    showErrorAlert(error, 'Error', onDismiss);
  }

  return apiError;
};

/**
 * Check if error is a network error
 */
export const isNetworkError = (error: unknown): boolean => {
  if (error instanceof AxiosError) {
    return !error.response || error.code === 'ECONNABORTED' || error.code === 'ERR_NETWORK';
  }
  return false;
};

/**
 * Check if error is an auth error (401/403)
 */
export const isAuthError = (error: unknown): boolean => {
  if (error instanceof AxiosError) {
    return error.response?.status === 401 || error.response?.status === 403;
  }
  return false;
};

/**
 * Retry async function with exponential backoff
 */
export const retryWithBackoff = async <T>(
  fn: () => Promise<T>,
  maxRetries: number = 3,
  initialDelay: number = 1000
): Promise<T> => {
  let lastError: unknown;

  for (let attempt = 0; attempt < maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      lastError = error;

      // Don't retry on auth errors or validation errors
      if (isAuthError(error)) {
        throw error;
      }

      if (error instanceof AxiosError && error.response?.status === 422) {
        throw error;
      }

      // Last attempt - throw error
      if (attempt === maxRetries - 1) {
        throw error;
      }

      // Wait with exponential backoff
      const delay = initialDelay * Math.pow(2, attempt);
      await new Promise((resolve) => setTimeout(resolve, delay));

      if (__DEV__) {
        console.log(`Retry attempt ${attempt + 1}/${maxRetries} after ${delay}ms`);
      }
    }
  }

  throw lastError;
};
