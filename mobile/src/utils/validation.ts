/**
 * AeroHealth Sentinel Validation Utilities
 * Input validation helpers
 */

import { VALIDATION, ERROR_MESSAGES } from './constants';

/**
 * Validate phone number
 */
export const validatePhone = (phone: string): { valid: boolean; error?: string } => {
  if (!phone || phone.trim().length === 0) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  const cleaned = phone.replace(/[^0-9]/g, '');

  if (cleaned.length < VALIDATION.PHONE.MIN_LENGTH || cleaned.length > VALIDATION.PHONE.MAX_LENGTH) {
    return { valid: false, error: ERROR_MESSAGES.INVALID_PHONE };
  }

  return { valid: true };
};

/**
 * Validate OTP
 */
export const validateOTP = (otp: string): { valid: boolean; error?: string } => {
  if (!otp || otp.trim().length === 0) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (!VALIDATION.OTP.REGEX.test(otp)) {
    return { valid: false, error: ERROR_MESSAGES.INVALID_OTP };
  }

  return { valid: true };
};

/**
 * Validate PNR
 */
export const validatePNR = (pnr: string): { valid: boolean; error?: string } => {
  if (!pnr || pnr.trim().length === 0) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (pnr.length < VALIDATION.PNR.MIN_LENGTH || pnr.length > VALIDATION.PNR.MAX_LENGTH) {
    return { valid: false, error: ERROR_MESSAGES.INVALID_PNR };
  }

  if (!VALIDATION.PNR.REGEX.test(pnr)) {
    return { valid: false, error: ERROR_MESSAGES.INVALID_PNR };
  }

  return { valid: true };
};

/**
 * Validate temperature
 */
export const validateTemperature = (temp: number): { valid: boolean; error?: string } => {
  if (isNaN(temp)) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (temp < VALIDATION.TEMPERATURE.MIN || temp > VALIDATION.TEMPERATURE.MAX) {
    return { valid: false, error: ERROR_MESSAGES.TEMPERATURE_OUT_OF_RANGE };
  }

  return { valid: true };
};

/**
 * Get temperature interpretation
 */
export const getTemperatureInterpretation = (temp: number): {
  status: 'normal' | 'elevated' | 'fever';
  color: string;
  message: string;
} => {
  if (temp < VALIDATION.TEMPERATURE.NORMAL_MIN) {
    return {
      status: 'normal',
      color: '#86B5FA', // Sky blue
      message: 'Below normal range',
    };
  }

  if (temp >= VALIDATION.TEMPERATURE.NORMAL_MIN && temp <= VALIDATION.TEMPERATURE.NORMAL_MAX) {
    return {
      status: 'normal',
      color: '#00C896', // Green
      message: 'Normal temperature',
    };
  }

  if (temp > VALIDATION.TEMPERATURE.NORMAL_MAX && temp < VALIDATION.TEMPERATURE.FEVER_THRESHOLD) {
    return {
      status: 'elevated',
      color: '#F5A623', // Amber
      message: 'Slightly elevated',
    };
  }

  return {
    status: 'fever',
    color: '#F8635B', // Coral red
    message: 'Fever detected',
  };
};

/**
 * Validate heart rate
 */
export const validateHeartRate = (hr: number): { valid: boolean; error?: string } => {
  if (isNaN(hr)) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (hr < VALIDATION.HEART_RATE.MIN || hr > VALIDATION.HEART_RATE.MAX) {
    return { valid: false, error: 'Heart rate must be between 30 and 220 bpm.' };
  }

  return { valid: true };
};

/**
 * Validate SpO2
 */
export const validateSpO2 = (spo2: number): { valid: boolean; error?: string } => {
  if (isNaN(spo2)) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (spo2 < VALIDATION.SPO2.MIN || spo2 > VALIDATION.SPO2.MAX) {
    return { valid: false, error: 'SpO2 must be between 50% and 100%.' };
  }

  return { valid: true };
};

/**
 * Validate blood pressure
 */
export const validateBloodPressure = (
  systolic: number,
  diastolic: number
): { valid: boolean; error?: string } => {
  if (isNaN(systolic) || isNaN(diastolic)) {
    return { valid: false, error: ERROR_MESSAGES.REQUIRED_FIELD };
  }

  if (
    systolic < VALIDATION.BLOOD_PRESSURE.SYSTOLIC_MIN ||
    systolic > VALIDATION.BLOOD_PRESSURE.SYSTOLIC_MAX
  ) {
    return { valid: false, error: 'Systolic pressure must be between 60 and 250 mmHg.' };
  }

  if (
    diastolic < VALIDATION.BLOOD_PRESSURE.DIASTOLIC_MIN ||
    diastolic > VALIDATION.BLOOD_PRESSURE.DIASTOLIC_MAX
  ) {
    return { valid: false, error: 'Diastolic pressure must be between 40 and 150 mmHg.' };
  }

  if (systolic <= diastolic) {
    return { valid: false, error: 'Systolic must be greater than diastolic.' };
  }

  return { valid: true };
};
