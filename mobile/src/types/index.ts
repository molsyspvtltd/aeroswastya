/**
 * AeroHealth Sentinel TypeScript Type Definitions
 * Shared types across the application
 */

// ============== USER & AUTH ==============

export enum UserRole {
  TRAVELER = 'TRAVELER',
  AGENT = 'AGENT',
  ADMIN = 'ADMIN',
}

export interface User {
  id: number;
  phone: string;
  role: UserRole;
  full_name: string;
  email?: string;
  passport_number?: string;
  nationality?: string;
  checkpoint_id?: number;
  is_active: boolean;
  created_at: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginResponse {
  tokens: AuthTokens;
  user: User;
}

// ============== CHECKPOINT & HEALTH ==============

export enum CheckpointStatus {
  GREEN = 'GREEN',
  AMBER = 'AMBER',
  RED = 'RED',
}

export interface Checkpoint {
  id: number;
  code: string;
  name: string;
  country: string;
  city: string;
  latitude: number;
  longitude: number;
  timezone: string;
  is_active: boolean;
}

export interface Symptoms {
  fever: boolean;
  nausea: boolean;
  vomiting: boolean;
  diarrhea: boolean;
  muscle_pain: boolean;
  joint_pain: boolean;
  fatigue: boolean;
  headache: boolean;
  rash: boolean;
  bleeding: boolean;
  chills: boolean;
  bloody_stool: boolean;
}

export interface CheckpointSubmitRequest {
  traveler_id: number;
  checkpoint_id: number;
  pnr: string;
  temperature: number;
  weight?: number;
  blood_pressure_systolic?: number;
  blood_pressure_diastolic?: number;
  heart_rate?: number;
  oxygen_saturation?: number;
  symptoms: Symptoms;
  swab_test_result?: 'POSITIVE' | 'NEGATIVE' | 'PENDING';
  notes?: string;
}

export interface RiskAssessment {
  risk_score: number;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH';
  shap_explanations?: Array<{
    feature: string;
    contribution: number;
  }>;
}

export interface TrendAnalysis {
  trend: 'STABLE' | 'IMPROVING' | 'DETERIORATING';
  anomalies_detected: boolean;
  confidence: number;
}

export interface CheckpointResponse {
  health_record_id: number;
  checkpoint_status: CheckpointStatus;
  risk_assessment: RiskAssessment;
  trend_analysis: TrendAnalysis;
  clinical_summary: string;
  icd10_payload: string;
  alert_triggered: boolean;
  case_created?: number;
  message: string;
}

export interface HealthRecord {
  id: number;
  traveler_id: number;
  checkpoint_id: number;
  pnr: string;
  temperature: number;
  weight?: number;
  blood_pressure_systolic?: number;
  blood_pressure_diastolic?: number;
  heart_rate?: number;
  oxygen_saturation?: number;
  symptoms: Symptoms;
  icd10_payload: string;
  swab_test_result?: string;
  ml_risk_score?: number;
  checkpoint_status: CheckpointStatus;
  screened_by_agent_id?: number;
  notes?: string;
  created_at: string;
}

export interface JourneyHistoryItem {
  checkpoint_id: number;
  checkpoint_name: string;
  checkpoint_code: string;
  screened_at: string;
  temperature: number;
  checkpoint_status: CheckpointStatus;
  risk_score?: number;
  icd10_codes: string[];
}

// ============== CASE MANAGEMENT ==============

export enum CaseStatus {
  OPEN = 'OPEN',
  UNDER_INVESTIGATION = 'UNDER_INVESTIGATION',
  RESOLVED = 'RESOLVED',
  ESCALATED_TO_ICMR = 'ESCALATED_TO_ICMR',
}

export interface Case {
  id: number;
  case_number: string;
  traveler_id: number;
  health_record_id: number;
  status: CaseStatus;
  severity: number;
  title: string;
  description?: string;
  assigned_to_agent_id?: number;
  assigned_at?: string;
  resolved_at?: string;
  resolution_notes?: string;
  created_at: string;
  updated_at: string;
}

// ============== WEARABLE DATA ==============

export interface WearableReading {
  id: number;
  traveler_id: number;
  heart_rate: number;
  temperature: number;
  spo2: number;
  steps: number;
  device_id?: string;
  reading_timestamp: string;
  synced_at: string;
}

// ============== STEGANOGRAPHY ==============

export interface StegEmbedPayload {
  traveler_id: number;
  pnr: string;
  checkpoint_code: string;
  icd10_payload: string;
  swab_result?: string;
}

export interface StegEmbedResponse {
  photo_path: string;
  photo_hash: string;
  success: boolean;
}

export interface StegExtractResponse {
  payload: StegEmbedPayload;
  integrity_verified: boolean;
  success: boolean;
}

// ============== ALERTS ==============

export interface Alert {
  id: number;
  traveler_id: number;
  health_record_id: number;
  alert_type: string;
  severity: number;
  message: string;
  notified_checkpoint_ids?: number[];
  notification_sent_at?: string;
  notification_status: 'PENDING' | 'SENT' | 'FAILED';
  acknowledged_by_agent_id?: number;
  acknowledged_at?: string;
  resolution_notes?: string;
  created_at: string;
}

// ============== API RESPONSES ==============

export interface ApiError {
  detail: string;
  status_code: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
