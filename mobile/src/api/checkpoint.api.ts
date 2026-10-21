/**
 * AeroHealth Sentinel Checkpoint API
 * Health screening and checkpoint endpoints
 */

import { apiClient } from './client';
import {
  Checkpoint,
  CheckpointSubmitRequest,
  CheckpointResponse,
  JourneyHistoryItem,
  HealthRecord,
} from '../types';

/**
 * Get all active checkpoints
 */
export const getCheckpoints = async (): Promise<Checkpoint[]> => {
  return apiClient.get('/checkpoint');
};

/**
 * Get checkpoint by ID
 */
export const getCheckpointById = async (id: number): Promise<Checkpoint> => {
  return apiClient.get(`/checkpoint/${id}`);
};

/**
 * Submit health screening at checkpoint
 */
export const submitCheckpoint = async (
  data: CheckpointSubmitRequest
): Promise<CheckpointResponse> => {
  return apiClient.post('/checkpoint/submit', data);
};

/**
 * Get journey history for traveler
 * Note: Journey response includes health records, so no separate /health-records call needed
 */
export const getJourneyHistory = async (
  traveler_id: number,
  pnr?: string
): Promise<JourneyHistoryItem[]> => {
  const params = pnr ? { pnr } : {};
  return apiClient.get(`/checkpoint/journey/${traveler_id}`, { params });
};
