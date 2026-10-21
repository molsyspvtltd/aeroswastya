/**
 * Navigation Type Definitions
 * TypeScript types for React Navigation
 */

import { NavigatorScreenParams } from '@react-navigation/native';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { BottomTabScreenProps } from '@react-navigation/bottom-tabs';

// ============== AUTH STACK ==============

export type AuthStackParamList = {
  Splash: undefined;
  RoleSelection: undefined;
  PhoneInput: { role: 'TRAVELER' | 'AGENT' };
  OTPVerify: { phone: string; role: 'TRAVELER' | 'AGENT' };
};

export type AuthStackScreenProps<T extends keyof AuthStackParamList> = NativeStackScreenProps<
  AuthStackParamList,
  T
>;

// ============== TRAVELER TAB ==============

export type TravelerTabParamList = {
  TravelerHome: undefined;
  HealthPassport: undefined;
  Journey: undefined;
  Wearable: undefined;
  TravelerProfile: undefined;
};

export type TravelerTabScreenProps<T extends keyof TravelerTabParamList> = BottomTabScreenProps<
  TravelerTabParamList,
  T
>;

// ============== AGENT TAB ==============

export type AgentTabParamList = {
  AgentDashboard: undefined;
  QRScanner: undefined;
  HealthEntry: { traveler_id: number; pnr: string } | undefined;
  AgentCases: undefined;
  AgentProfile: undefined;
};

export type AgentTabScreenProps<T extends keyof AgentTabParamList> = BottomTabScreenProps<
  AgentTabParamList,
  T
>;

// ============== ROOT STACK ==============

export type RootStackParamList = {
  Auth: NavigatorScreenParams<AuthStackParamList>;
  TravelerMain: NavigatorScreenParams<TravelerTabParamList>;
  AgentMain: NavigatorScreenParams<AgentTabParamList>;
  RiskDisplay: {
    health_record_id: number;
    checkpoint_status: 'GREEN' | 'AMBER' | 'RED';
    risk_score: number;
    risk_level: 'LOW' | 'MEDIUM' | 'HIGH';
  };
  CaseEscalation: {
    traveler_id: number;
    health_record_id: number;
  };
  Notifications: undefined;
};

export type RootStackScreenProps<T extends keyof RootStackParamList> = NativeStackScreenProps<
  RootStackParamList,
  T
>;
