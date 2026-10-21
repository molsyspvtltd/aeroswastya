/**
 * AeroHealth Sentinel Constants
 * App-wide configuration and constants
 */

// API Configuration
export const API_CONFIG = {
  BASE_URL: __DEV__
    ? 'http://10.158.7.182:8000/api/v1'  // Windows PC IP (Current Wi-Fi)
    : 'https://api.aerohealth.com/api/v1',
  TIMEOUT: 30000, // 30 seconds
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY: 1000, // 1 second
};

// Internal Token for Steg Endpoints (SECURITY: Never expose in production)
export const INTERNAL_TOKEN = __DEV__
  ? 'dev-internal-secret-token-12345'
  : process.env.INTERNAL_TOKEN || '';

// Storage Keys
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'access_token',
  REFRESH_TOKEN: 'refresh_token',
  USER_DATA: 'user_data',
  ONBOARDING_COMPLETE: 'onboarding_complete',
  SELECTED_ROLE: 'selected_role',
};

// Validation Constants
export const VALIDATION = {
  PHONE: {
    MIN_LENGTH: 10,
    MAX_LENGTH: 15,
    REGEX: /^[0-9+\-() ]+$/,
  },
  OTP: {
    LENGTH: 6,
    REGEX: /^[0-9]{6}$/,
  },
  PNR: {
    MIN_LENGTH: 6,
    MAX_LENGTH: 20,
    REGEX: /^[A-Z0-9]+$/,
  },
  TEMPERATURE: {
    MIN: 30.0,
    MAX: 45.0,
    NORMAL_MIN: 36.1,
    NORMAL_MAX: 37.2,
    FEVER_THRESHOLD: 38.0,
  },
  HEART_RATE: {
    MIN: 30,
    MAX: 220,
    NORMAL_MIN: 60,
    NORMAL_MAX: 100,
  },
  SPO2: {
    MIN: 50,
    MAX: 100,
    NORMAL_MIN: 95,
    CRITICAL_THRESHOLD: 90,
  },
  BLOOD_PRESSURE: {
    SYSTOLIC_MIN: 60,
    SYSTOLIC_MAX: 250,
    DIASTOLIC_MIN: 40,
    DIASTOLIC_MAX: 150,
    NORMAL_SYSTOLIC: 120,
    NORMAL_DIASTOLIC: 80,
  },
};

// Risk Thresholds
export const RISK_THRESHOLDS = {
  LOW: 0.4,    // < 0.4 = GREEN
  MEDIUM: 0.7, // 0.4-0.7 = AMBER
  HIGH: 0.7,   // >= 0.7 = RED
};

// Checkpoint Codes
export const CHECKPOINTS = {
  CP1: 'CP1', // Origin
  CP2: 'CP2', // Transit
  CP3: 'CP3', // Destination
};

// Haptic Patterns
export const HAPTIC = {
  LIGHT: 'impactLight' as const,
  MEDIUM: 'impactMedium' as const,
  HEAVY: 'impactHeavy' as const,
  SUCCESS: 'notificationSuccess' as const,
  WARNING: 'notificationWarning' as const,
  ERROR: 'notificationError' as const,
};

// Animation Durations (ms)
export const ANIMATION = {
  FAST: 150,
  NORMAL: 300,
  SLOW: 500,
};

// Refresh Intervals (ms)
export const REFRESH_INTERVALS = {
  WEARABLE: 60000,      // 1 minute
  ALERTS: 30000,        // 30 seconds
  DASHBOARD: 10000,     // 10 seconds
};

// File Upload Limits
export const UPLOAD = {
  MAX_IMAGE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_IMAGE_TYPES: ['image/jpeg', 'image/png'],
};

// Error Messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'Unable to connect. Please check your internet connection.',
  UNAUTHORIZED: 'Session expired. Please log in again.',
  SERVER_ERROR: 'Something went wrong on our end. Please try again later.',
  INVALID_OTP: 'Invalid OTP. Please check and try again.',
  INVALID_PHONE: 'Please enter a valid phone number.',
  REQUIRED_FIELD: 'This field is required.',
  INVALID_PNR: 'Invalid PNR format. Must be 6-20 alphanumeric characters.',
  TEMPERATURE_OUT_OF_RANGE: 'Temperature must be between 30°C and 45°C.',
};

// Success Messages
export const SUCCESS_MESSAGES = {
  OTP_SENT: 'OTP sent successfully!',
  LOGIN_SUCCESS: 'Welcome back!',
  CHECKPOINT_SUBMITTED: 'Health screening completed.',
  CASE_ESCALATED: 'Case escalated successfully.',
};
