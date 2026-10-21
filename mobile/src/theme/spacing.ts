/**
 * AeroHealth Sentinel Spacing System
 * 4px base unit for consistent layouts
 */

export const spacing = {
  xs: 4,    // 4px - Tight spacing
  sm: 8,    // 8px - Small spacing
  md: 12,   // 12px - Medium spacing
  base: 16, // 16px - Base spacing (default)
  lg: 20,   // 20px - Large spacing
  xl: 24,   // 24px - Extra large
  '2xl': 32, // 32px - 2x extra large
  '3xl': 40, // 40px - 3x extra large
  '4xl': 48, // 48px - 4x extra large
  '5xl': 64, // 64px - 5x extra large
};

/**
 * COMPONENT SPACING PRESETS
 * Pre-configured spacing for common component patterns
 */
export const componentSpacing = {
  // Screen padding
  screenHorizontal: spacing['2xl'], // 32px - Left/right screen padding
  screenVertical: spacing.lg,       // 20px - Top/bottom screen padding

  // Card spacing
  cardPadding: spacing.base,        // 16px - Internal card padding
  cardGap: spacing.base,            // 16px - Gap between cards

  // Input spacing
  inputPadding: spacing.md,         // 12px - Input field padding
  inputGap: spacing.md,             // 12px - Gap between form fields

  // Button spacing
  buttonPadding: spacing.base,      // 16px - Button internal padding
  buttonGap: spacing.sm,            // 8px - Gap between buttons

  // List spacing
  listItemPadding: spacing.base,    // 16px - List item padding
  listGap: spacing.sm,              // 8px - Gap between list items

  // Icon spacing
  iconTextGap: spacing.sm,          // 8px - Gap between icon and text
  iconSize: {
    sm: 16,
    md: 20,
    lg: 24,
    xl: 32,
  },
};

/**
 * BORDER RADIUS
 * Consistent corner rounding
 */
export const borderRadius = {
  none: 0,
  sm: 4,    // Small radius - chips, tags
  base: 8,  // Base radius - buttons, inputs
  md: 12,   // Medium radius - cards
  lg: 16,   // Large radius - modals
  xl: 20,   // Extra large radius
  full: 9999, // Fully rounded - pills, avatars
};

/**
 * BORDER WIDTH
 */
export const borderWidth = {
  thin: 1,
  base: 2,
  thick: 3,
};

export type SpacingKey = keyof typeof spacing;
export type BorderRadiusKey = keyof typeof borderRadius;
