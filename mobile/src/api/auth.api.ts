/**
 * AeroHealth Sentinel Auth API
 * Authentication endpoints
 */

import { apiClient } from './client';
import { User, AuthTokens, LoginResponse } from '../types';

/**
 * Send OTP to phone number
 */
export const sendOTP = async (phone: string): Promise<{ message: string }> => {
  return apiClient.post('/auth/otp/send', { phone });
};

/**
 * Verify OTP and login (also handles new user registration)
 */
export const verifyOTP = async (
  phone: string,
  otp: string,
  role?: 'TRAVELER' | 'AGENT',
  full_name?: string
): Promise<LoginResponse> => {
  return apiClient.post('/auth/otp/verify', {
    phone,
    otp,
    role,
    full_name: full_name || 'User',  // Default name if not provided
  });
};

/**
 * Refresh access token
 */
export const refreshToken = async (refresh_token: string): Promise<AuthTokens> => {
  return apiClient.post('/auth/refresh', { refresh_token });
};

/**
 * Register new user
 */
export const register = async (data: {
  phone: string;
  role: 'TRAVELER' | 'AGENT';
  full_name: string;
  email?: string;
  passport_number?: string;
  nationality?: string;
  checkpoint_id?: number;
}): Promise<User> => {
  return apiClient.post('/auth/register', data);
};

/**
 * Get current user profile
 */
export const getProfile = async (): Promise<User> => {
  return apiClient.get('/auth/me');
};

/**
 * Update user profile
 */
export const updateProfile = async (data: Partial<User>): Promise<User> => {
  return apiClient.patch('/auth/me', data);
};

/**
 * Logout
 */
export const logout = async (): Promise<void> => {
  apiClient.clearAuth();
};
