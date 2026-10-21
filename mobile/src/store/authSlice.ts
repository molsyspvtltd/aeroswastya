/**
 * Redux Auth Slice
 * Manages authentication state
 */

import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { User, UserRole, AuthTokens } from '../types';
import * as authApi from '../api/auth.api';
import { storage } from '../api/client';
import { STORAGE_KEYS } from '../utils/constants';
import { getErrorMessage } from '../utils/errorHandler';

// State interface
interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  selectedRole: UserRole | null;
  onboardingComplete: boolean;
}

// Initial state
const initialState: AuthState = {
  user: null,
  tokens: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
  selectedRole: null,
  onboardingComplete: false,
};

// Async thunks

/**
 * Send OTP to phone number
 */
export const sendOTP = createAsyncThunk(
  'auth/sendOTP',
  async (phone: string, { rejectWithValue }) => {
    try {
      const response = await authApi.sendOTP(phone);
      return response;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Verify OTP and login
 */
export const verifyOTP = createAsyncThunk(
  'auth/verifyOTP',
  async ({ phone, otp, role, full_name }: { phone: string; otp: string; role?: 'TRAVELER' | 'AGENT'; full_name?: string }, { rejectWithValue }) => {
    try {
      const response = await authApi.verifyOTP(phone, otp, role, full_name);

      // Save tokens to secure storage
      storage.set(STORAGE_KEYS.ACCESS_TOKEN, response.tokens.access_token);
      storage.set(STORAGE_KEYS.REFRESH_TOKEN, response.tokens.refresh_token);
      storage.set(STORAGE_KEYS.USER_DATA, JSON.stringify(response.user));

      return response;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Register new user
 */
export const register = createAsyncThunk(
  'auth/register',
  async (
    data: {
      phone: string;
      role: 'TRAVELER' | 'AGENT';
      full_name: string;
      email?: string;
      passport_number?: string;
      nationality?: string;
      checkpoint_id?: number;
    },
    { rejectWithValue }
  ) => {
    try {
      const user = await authApi.register(data);
      return user;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Get current user profile
 */
export const getProfile = createAsyncThunk(
  'auth/getProfile',
  async (_, { rejectWithValue }) => {
    try {
      const user = await authApi.getProfile();
      storage.set(STORAGE_KEYS.USER_DATA, JSON.stringify(user));
      return user;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Update user profile
 */
export const updateProfile = createAsyncThunk(
  'auth/updateProfile',
  async (data: Partial<User>, { rejectWithValue }) => {
    try {
      const user = await authApi.updateProfile(data);
      storage.set(STORAGE_KEYS.USER_DATA, JSON.stringify(user));
      return user;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Logout
 */
export const logout = createAsyncThunk('auth/logout', async () => {
  await authApi.logout();
  storage.delete(STORAGE_KEYS.ACCESS_TOKEN);
  storage.delete(STORAGE_KEYS.REFRESH_TOKEN);
  storage.delete(STORAGE_KEYS.USER_DATA);
});

/**
 * Restore session from storage (on app launch)
 */
export const restoreSession = createAsyncThunk(
  'auth/restoreSession',
  async (_, { rejectWithValue }) => {
    try {
      const accessToken = storage.getString(STORAGE_KEYS.ACCESS_TOKEN);
      const userDataString = storage.getString(STORAGE_KEYS.USER_DATA);

      if (!accessToken || !userDataString) {
        return rejectWithValue('No session found');
      }

      const user: User = JSON.parse(userDataString);

      // Verify token is still valid by fetching profile
      const freshUser = await authApi.getProfile();

      return {
        user: freshUser,
        tokens: {
          access_token: accessToken,
          refresh_token: storage.getString(STORAGE_KEYS.REFRESH_TOKEN) || '',
          token_type: 'bearer',
        },
      };
    } catch (error: any) {
      return rejectWithValue('Session expired');
    }
  }
);

// Slice
const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setSelectedRole: (state, action: PayloadAction<UserRole>) => {
      state.selectedRole = action.payload;
      storage.set(STORAGE_KEYS.SELECTED_ROLE, action.payload);
    },
    setOnboardingComplete: (state, action: PayloadAction<boolean>) => {
      state.onboardingComplete = action.payload;
      storage.set(STORAGE_KEYS.ONBOARDING_COMPLETE, action.payload ? 'true' : 'false');
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Send OTP
    builder
      .addCase(sendOTP.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(sendOTP.fulfilled, (state) => {
        state.isLoading = false;
      })
      .addCase(sendOTP.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Verify OTP
    builder
      .addCase(verifyOTP.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(verifyOTP.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.tokens = action.payload.tokens;
        state.isAuthenticated = true;
      })
      .addCase(verifyOTP.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Register
    builder
      .addCase(register.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(register.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
      })
      .addCase(register.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Get Profile
    builder
      .addCase(getProfile.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(getProfile.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
      })
      .addCase(getProfile.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Update Profile
    builder
      .addCase(updateProfile.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(updateProfile.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload;
      })
      .addCase(updateProfile.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Logout
    builder.addCase(logout.fulfilled, (state) => {
      state.user = null;
      state.tokens = null;
      state.isAuthenticated = false;
      state.selectedRole = null;
    });

    // Restore Session
    builder
      .addCase(restoreSession.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(restoreSession.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.tokens = action.payload.tokens;
        state.isAuthenticated = true;
        state.onboardingComplete = true;
      })
      .addCase(restoreSession.rejected, (state) => {
        state.isLoading = false;
        state.isAuthenticated = false;
      });
  },
});

export const { setSelectedRole, setOnboardingComplete, clearError } = authSlice.actions;
export default authSlice.reducer;
