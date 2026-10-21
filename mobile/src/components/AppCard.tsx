/**
 * AppCard - Container card component
 * Navy-themed card with elevation shadows
 */

import React from 'react';
import { View, ViewProps, ViewStyle } from 'react-native';
import { colors } from '../theme/colors';
import { spacing, borderRadius } from '../theme/spacing';
import { shadows } from '../theme/shadows';

interface AppCardProps extends ViewProps {
  children: React.ReactNode;
  variant?: 'default' | 'elevated';
  padding?: number;
}

export const AppCard: React.FC<AppCardProps> = ({
  children,
  variant = 'default',
  padding = spacing.base,
  style,
  ...rest
}) => {
  const cardStyle = getCardStyle(variant, padding);

  return (
    <View style={[cardStyle, style]} {...rest}>
      {children}
    </View>
  );
};

const getCardStyle = (variant: 'default' | 'elevated', padding: number): ViewStyle => {
  const baseStyle: ViewStyle = {
    backgroundColor: colors.bg.surface,
    borderRadius: borderRadius.md,
    padding,
  };

  if (variant === 'elevated') {
    return {
      ...baseStyle,
      ...shadows.base,
      backgroundColor: colors.bg.elevated,
    };
  }

  return baseStyle;
};
