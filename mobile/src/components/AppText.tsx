/**
 * AppText - Themed text component
 * Wraps React Native Text with design system typography
 */

import React from 'react';
import { Text, TextProps, TextStyle } from 'react-native';
import { textPresets, TextPreset } from '../theme/typography';
import { colors } from '../theme/colors';

interface AppTextProps extends TextProps {
  preset?: TextPreset;
  color?: string;
  children: React.ReactNode;
}

export const AppText: React.FC<AppTextProps> = ({
  preset = 'body',
  color = colors.text.primary,
  style,
  children,
  ...rest
}) => {
  const presetStyle = textPresets[preset];

  const textStyle: TextStyle = {
    ...presetStyle,
    color,
  };

  return (
    <Text style={[textStyle, style]} {...rest}>
      {children}
    </Text>
  );
};
