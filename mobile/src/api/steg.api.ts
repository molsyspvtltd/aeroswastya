/**
 * AeroHealth Sentinel Steganography API
 * INTERNAL ONLY - Requires X-Internal-Token header
 * SECURITY: Only accessible by AGENT role
 */

import { apiClient } from './client';
import { StegEmbedPayload, StegEmbedResponse, StegExtractResponse } from '../types';

/**
 * Embed health data into photo
 * INTERNAL ONLY - Requires X-Internal-Token
 *
 * @param photoUri - Local file URI of captured photo
 * @param payload - Health data payload to embed
 */
export const embedHealthData = async (
  photoUri: string,
  payload: StegEmbedPayload
): Promise<StegEmbedResponse> => {
  const formData = new FormData();

  // Add photo file
  formData.append('file', {
    uri: photoUri,
    type: 'image/jpeg',
    name: 'health_selfie.jpg',
  } as any);

  // Add payload data
  formData.append('traveler_id', payload.traveler_id.toString());
  formData.append('pnr', payload.pnr);
  formData.append('checkpoint_code', payload.checkpoint_code);
  formData.append('icd10_payload', payload.icd10_payload);
  if (payload.swab_result) {
    formData.append('swab_result', payload.swab_result);
  }

  return apiClient.uploadInternal('/internal/steg/embed', formData);
};

/**
 * Extract health data from photo
 * INTERNAL ONLY - Requires X-Internal-Token
 *
 * @param traveler_id - Traveler ID
 * @param checkpoint_number - Checkpoint number (1, 2, or 3)
 */
export const extractHealthData = async (
  traveler_id: number,
  checkpoint_number: number
): Promise<StegExtractResponse> => {
  return apiClient.postInternal('/internal/steg/extract', {
    traveler_id,
    checkpoint_number,
  });
};

/**
 * Verify photo integrity
 * INTERNAL ONLY - Requires X-Internal-Token
 *
 * @param traveler_id - Traveler ID
 * @param checkpoint_number - Checkpoint number (1, 2, or 3)
 */
export const verifyPhotoIntegrity = async (
  traveler_id: number,
  checkpoint_number: number
): Promise<{ integrity_verified: boolean; photo_hash: string }> => {
  return apiClient.getInternal(
    `/internal/steg/integrity/${traveler_id}/${checkpoint_number}`
  );
};

/**
 * Get photo URL for display (public endpoint, no steg extraction)
 *
 * @param traveler_id - Traveler ID
 * @param checkpoint_number - Checkpoint number
 */
export const getPhotoUrl = (traveler_id: number, checkpoint_number: number): string => {
  return `${apiClient.getAxiosInstance().defaults.baseURL}/steg-photos/${traveler_id}/cp${checkpoint_number}.png`;
};
