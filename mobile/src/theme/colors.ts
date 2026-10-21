/**
 * AeroHealth Sentinel Color System
 * Medical-grade dark navy UI with risk-based color coding
 */

export const colors = {
  // Primary Navy Palette
  navy: {
    dark: '#02172B',      // Deepest navy - main background
    mid: '#04325A',       // Mid navy - cards and surfaces
    light: '#1A3D5C',     // Light navy - borders
  },

  // Accent Colors
  sky: {
    blue: '#86B5FA',      // Sky blue - primary actions, links
    light: '#A8C7FB',     // Lighter blue - hover states
  },

  // Risk Status Colors (STRICT USAGE - See guidelines below)
  risk: {
    green: '#00C896',     // LOW risk - cleared for travel
    greenBg: '#003D2E',   // Green background (dark mode friendly)
    amber: '#F5A623',     // MEDIUM risk - monitor/watch
    amberBg: '#3D2800',   // Amber background
    red: '#F8635B',       // HIGH risk - quarantine/escalate
    redBg: '#3D0A07',     // Red background
  },

  // Coral Red (DANGER ONLY - Never decorative)
  danger: '#F8635B',      // Critical errors, destructive actions
  dangerBg: '#3D0A07',    // Danger background

  // Neutral Colors
  white: '#FFFFFF',
  blush: '#FEECEB',       // Soft white with warm tint

  // Background Hierarchy
  bg: {
    main: '#071A2B',      // Main app background
    surface: '#0D2640',   // Cards, modals
    elevated: '#132E4A',  // Elevated surfaces (e.g., sticky headers)
  },

  // Border Colors
  border: {
    default: '#1A3D5C',   // Default borders
    focus: '#86B5FA',     // Focused input borders
    error: '#F8635B',     // Error state borders
  },

  // Text Colors
  text: {
    primary: '#FFFFFF',   // Primary text
    secondary: '#A8C7FB', // Secondary text, labels
    disabled: '#4A5A6A',  // Disabled text
    inverse: '#02172B',   // Text on light backgrounds
  },

  // Utility Colors
  overlay: 'rgba(2, 23, 43, 0.8)',  // Modal overlays
  shadow: 'rgba(0, 0, 0, 0.4)',     // Shadow color
  transparent: 'transparent',
};

/**
 * COLOR USAGE GUIDELINES
 *
 * 1. CORAL RED (#F8635B) DISCIPLINE:
 *    - ONLY use for DANGER (destructive actions, critical errors)
 *    - NEVER use decoratively or for "importance"
 *    - Examples: Delete buttons, quarantine alerts, critical failures
 *
 * 2. RISK STATUS COLORS:
 *    - GREEN: Cleared for travel, low risk, healthy vitals
 *    - AMBER: Monitor/watch status, borderline vitals
 *    - RED: Quarantine required, high risk, critical condition
 *
 * 3. SKY BLUE (#86B5FA):
 *    - Primary actions (submit, continue, confirm)
 *    - Links and navigation
 *    - Focus states
 *
 * 4. NAVY HIERARCHY:
 *    - Dark (#02172B): Main background
 *    - Mid (#04325A): Cards, input fields
 *    - Light (#1A3D5C): Borders, dividers
 */

export type ColorKey = keyof typeof colors;
