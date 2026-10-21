/**
 * AeroHealth Sentinel Theme System
 * Central export for all design tokens
 */

export { colors } from './colors';
export { typography, textPresets } from './typography';
export { spacing, componentSpacing, borderRadius, borderWidth } from './spacing';
export { shadows } from './shadows';

/**
 * Complete theme object for easy access
 */
import { colors } from './colors';
import { typography, textPresets } from './typography';
import { spacing, componentSpacing, borderRadius, borderWidth } from './spacing';
import { shadows } from './shadows';

export const theme = {
  colors,
  typography,
  textPresets,
  spacing,
  componentSpacing,
  borderRadius,
  borderWidth,
  shadows,
};

export type Theme = typeof theme;
