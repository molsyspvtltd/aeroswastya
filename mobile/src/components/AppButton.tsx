/**
 * AppButton - Primary button component
 * Supports variants: primary, secondary, danger, outline
 */

import React from 'react';
import {
  TouchableOpacity,
  TouchableOpacityProps,
  ActivityIndicator,
  ViewStyle,
  TextStyle,
} from 'react-native';
import { AppText } from './AppText';
import { colors } from '../theme/colors';
import { spacing, borderRadius } from '../theme/spacing';

type ButtonVariant = 'primary' | 'secondary' | 'danger' | 'outline';

interface AppButtonProps extends TouchableOpacityProps {
  title: string;
  variant?: ButtonVariant;
  loading?: boolean;
  icon?: React.ReactNode;
  fullWidth?: boolean;
}

export const AppButton: React.FC<AppButtonProps> = ({
  title,
  variant = 'primary',
  loading = false,
  icon,
  fullWidth = false,
  disabled,
  style,
  ...rest
}) => {
  const buttonStyle = getButtonStyle(variant, disabled || loading);
  const textColor = getTextColor(variant, disabled || loading);

  return (
    <TouchableOpacity
      style={[
        styles.base,
        buttonStyle,
        fullWidth && styles.fullWidth,
        style,
      ]}
      disabled={disabled || loading}
      activeOpacity={0.7}
      {...rest}
    >
      {loading ? (
        <ActivityIndicator color={textColor} />
      ) : (
        <>
          {icon && <>{icon}</>}
          <AppText
            preset="button"
            color={textColor}
            style={icon && { marginLeft: spacing.sm }}
          >
            {title}
          </AppText>
        </>
      )}
    </TouchableOpacity>
  );
};

const styles = {
  base: {
    flexDirection: 'row' as const,
    alignItems: 'center' as const,
    justifyContent: 'center' as const,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.md,
    borderRadius: borderRadius.base,
    minHeight: 48,
  },
  fullWidth: {
    width: '100%',
  },
};

const getButtonStyle = (variant: ButtonVariant, disabled: boolean): ViewStyle => {
  const baseStyle: ViewStyle = {};

  switch (variant) {
    case 'primary':
      baseStyle.backgroundColor = disabled ? colors.text.disabled : colors.sky.blue;
      break;
    case 'secondary':
      baseStyle.backgroundColor = disabled ? colors.text.disabled : colors.navy.mid;
      break;
    case 'danger':
      baseStyle.backgroundColor = disabled ? colors.text.disabled : colors.danger;
      break;
    case 'outline':
      baseStyle.backgroundColor = colors.transparent;
      baseStyle.borderWidth = 2;
      baseStyle.borderColor = disabled ? colors.text.disabled : colors.sky.blue;
      break;
  }

  return baseStyle;
};

const getTextColor = (variant: ButtonVariant, disabled: boolean): string => {
  if (disabled) {
    return colors.text.disabled;
  }

  switch (variant) {
    case 'primary':
      return colors.text.inverse;
    case 'secondary':
      return colors.text.primary;
    case 'danger':
      return colors.white;
    case 'outline':
      return colors.sky.blue;
    default:
      return colors.text.primary;
  }
};
