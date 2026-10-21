/**
 * Redux Checkpoint Slice
 * Manages checkpoint and health screening state
 */

import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import {
  Checkpoint,
  CheckpointSubmitRequest,
  CheckpointResponse,
  JourneyHistoryItem,
  HealthRecord,
} from '../types';
import * as checkpointApi from '../api/checkpoint.api';
import { getErrorMessage } from '../utils/errorHandler';

// State interface
interface CheckpointState {
  checkpoints: Checkpoint[];
  currentCheckpoint: Checkpoint | null;
  journeyHistory: JourneyHistoryItem[];
  lastCheckpointResponse: CheckpointResponse | null;
  healthRecords: HealthRecord[];
  isLoading: boolean;
  isSubmitting: boolean;
  error: string | null;
}

// Initial state
const initialState: CheckpointState = {
  checkpoints: [],
  currentCheckpoint: null,
  journeyHistory: [],
  lastCheckpointResponse: null,
  healthRecords: [],
  isLoading: false,
  isSubmitting: false,
  error: null,
};

// Async thunks

/**
 * Fetch all active checkpoints
 */
export const fetchCheckpoints = createAsyncThunk(
  'checkpoint/fetchCheckpoints',
  async (_, { rejectWithValue }) => {
    try {
      const checkpoints = await checkpointApi.getCheckpoints();
      return checkpoints;
    } catch (error: any) {
      return rejectWithValue(getErrorMessage(error));
    }
  }
);

/**
 * Submit health screening at checkpoint
 */
export const submitCheckpoint = createAsyncThunk(
  'checkpoint/submitCheckpoint',
  async (data: CheckpointSubmitRequest, { rejectWithValue }) => {
    try {
      const response = await checkpointApi.submitCheckpoint(data);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to submit checkpoint');
    }
  }
);

/**
 * Fetch journey history for traveler
 */
export const fetchJourneyHistory = createAsyncThunk(
  'checkpoint/fetchJourneyHistory',
  async ({ traveler_id, pnr }: { traveler_id: number; pnr?: string }, { rejectWithValue }) => {
    try {
      const history = await checkpointApi.getJourneyHistory(traveler_id, pnr);
      return history;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.detail || 'Failed to fetch journey history');
    }
  }
);

/**
 * Note: Health records are included in journey history response.
 * Use fetchJourneyHistory to get traveler's health data.
 * No separate health-records endpoints needed.
 */

// Slice
const checkpointSlice = createSlice({
  name: 'checkpoint',
  initialState,
  reducers: {
    setCurrentCheckpoint: (state, action: PayloadAction<Checkpoint>) => {
      state.currentCheckpoint = action.payload;
    },
    clearLastCheckpointResponse: (state) => {
      state.lastCheckpointResponse = null;
    },
    clearError: (state) => {
      state.error = null;
    },
    resetCheckpointState: (state) => {
      state.journeyHistory = [];
      state.lastCheckpointResponse = null;
      state.healthRecords = [];
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Fetch Checkpoints
    builder
      .addCase(fetchCheckpoints.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchCheckpoints.fulfilled, (state, action) => {
        state.isLoading = false;
        state.checkpoints = action.payload;
      })
      .addCase(fetchCheckpoints.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Submit Checkpoint
    builder
      .addCase(submitCheckpoint.pending, (state) => {
        state.isSubmitting = true;
        state.error = null;
      })
      .addCase(submitCheckpoint.fulfilled, (state, action) => {
        state.isSubmitting = false;
        state.lastCheckpointResponse = action.payload;
      })
      .addCase(submitCheckpoint.rejected, (state, action) => {
        state.isSubmitting = false;
        state.error = action.payload as string;
      });

    // Fetch Journey History
    builder
      .addCase(fetchJourneyHistory.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchJourneyHistory.fulfilled, (state, action) => {
        state.isLoading = false;
        state.journeyHistory = action.payload;
      })
      .addCase(fetchJourneyHistory.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      });

    // Health records removed - use journey history data instead
  },
});

export const {
  setCurrentCheckpoint,
  clearLastCheckpointResponse,
  clearError,
  resetCheckpointState,
} = checkpointSlice.actions;

export default checkpointSlice.reducer;
