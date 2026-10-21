/**
 * AppInput - Text input component
 * Themed input field with label, error, and icon support
 */

import React, { useState } from 'react';
import {
  View,
  TextInput,
  TextInputProps,
  ViewStyle,
  TextStyle,
} from 'react-native';
import { AppText } from './AppText';
import { colors } from '../theme/colors';
import { spacing, borderRadius, borderWidth } from '../theme/spacing';
import { typography } from '../theme/typography';

interface AppInputProps extends TextInputProps {
  label?: string;
  error?: string;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  containerStyle?: ViewStyle;
}

export const AppInput: React.FC<AppInputProps> = ({
  label,
  error,
  leftIcon,
  rightIcon,
  containerStyle,
  style,
  ...rest
}) => {
  const [isFocused, setIsFocused] = useState(false);

  const inputContainerStyle = getInputContainerStyle(isFocused, !!error);

  return (
    <View style={[styles.container, containerStyle]}>
      {label && (
        <AppText preset="label" style={styles.label}>
          {label}
        </AppText>
      )}

      <View style={[styles.inputContainer, inputContainerStyle]}>
        {leftIcon && <View style={styles.leftIcon}>{leftIcon}</View>}

        <TextInput
          style={[styles.input, style]}
          placeholderTextColor={colors.text.disabled}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          {...rest}
        />

        {rightIcon && <View style={styles.rightIcon}>{rightIcon}</View>}
      </View>

      {error && (
        <AppText preset="caption" color={colors.danger} style={styles.error}>
          {error}
        </AppText>
      )}
    </View>
  );
};

const styles = {
  container: {
    marginBottom: spacing.md,
  },
  label: {
    marginBottom: spacing.xs,
    color: colors.text.secondary,
  },
  inputContainer: {
    flexDirection: 'row' as const,
    alignItems: 'center' as const,
    backgroundColor: colors.navy.mid,
    borderRadius: borderRadius.base,
    borderWidth: borderWidth.base,
    paddingHorizontal: spacing.md,
    minHeight: 48,
  },
  input: {
    flex: 1,
    fontSize: typography.fontSize.base,
    fontFamily: typography.fontFamily.regular,
    color: colors.text.primary,
    paddingVertical: spacing.xs,
  } as TextStyle,
  leftIcon: {
    marginRight: spacing.sm,
  },
  rightIcon: {
    marginLeft: spacing.sm,
  },
  error: {
    marginTop: spacing.xs,
  },
};

const getInputContainerStyle = (isFocused: boolean, hasError: boolean): ViewStyle => {
  if (hasError) {
    return {
      borderColor: colors.border.error,
    };
  }

  if (isFocused) {
    return {
      borderColor: colors.border.focus,
    };
  }

  return {
    borderColor: colors.border.default,
  };
};
