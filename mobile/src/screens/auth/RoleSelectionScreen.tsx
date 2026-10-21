/**
 * Role Selection Screen
 * Choose between TRAVELER or AGENT role
 */

import React from 'react';
import { View, TouchableOpacity, StyleSheet } from 'react-native';
import { AppText } from '../../components/AppText';
import { AppCard } from '../../components/AppCard';
import { colors } from '../../theme/colors';
import { spacing, borderRadius } from '../../theme/spacing';
import { shadows } from '../../theme/shadows';
import { AuthStackScreenProps } from '../../navigation/types';

type Props = AuthStackScreenProps<'RoleSelection'>;

const RoleSelectionScreen: React.FC<Props> = ({ navigation }) => {
  const handleRoleSelect = (role: 'TRAVELER' | 'AGENT') => {
    navigation.navigate('PhoneInput', { role });
  };

  return (
    <View style={styles.container}>
      <View style={styles.content}>
        <AppText preset="h1" style={styles.title}>
          Welcome to
        </AppText>
        <AppText preset="h1" color={colors.sky.blue} style={styles.titleHighlight}>
          AeroHealth Sentinel
        </AppText>
        <AppText preset="body" color={colors.text.secondary} style={styles.subtitle}>
          AI-powered health screening for air travel
        </AppText>

        <View style={styles.roleContainer}>
          {/* Traveler Card */}
          <TouchableOpacity
            style={styles.roleCard}
            onPress={() => handleRoleSelect('TRAVELER')}
            activeOpacity={0.8}
          >
            <AppCard variant="elevated" style={styles.card}>
              <View style={styles.iconContainer}>
                <AppText preset="display" color={colors.sky.blue}>
                  ✈️
                </AppText>
              </View>
              <AppText preset="h3" style={styles.roleTitle}>
                Traveler
              </AppText>
              <AppText preset="bodySmall" color={colors.text.secondary} style={styles.roleDesc}>
                Track your health journey across checkpoints
              </AppText>
            </AppCard>
          </TouchableOpacity>

          {/* Agent Card */}
          <TouchableOpacity
            style={styles.roleCard}
            onPress={() => handleRoleSelect('AGENT')}
            activeOpacity={0.8}
          >
            <AppCard variant="elevated" style={styles.card}>
              <View style={styles.iconContainer}>
                <AppText preset="display" color={colors.sky.blue}>
                  🏥
                </AppText>
              </View>
              <AppText preset="h3" style={styles.roleTitle}>
                Agent
              </AppText>
              <AppText preset="bodySmall" color={colors.text.secondary} style={styles.roleDesc}>
                Conduct health screenings and manage cases
              </AppText>
            </AppCard>
          </TouchableOpacity>
        </View>
      </View>

      <AppText preset="caption" color={colors.text.disabled} style={styles.footer}>
        Version 1.0.0 | Secure End-to-End Encryption
      </AppText>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.bg.main,
  },
  content: {
    flex: 1,
    paddingHorizontal: spacing['2xl'],
    paddingTop: spacing['5xl'],
  },
  title: {
    textAlign: 'center',
    marginBottom: spacing.xs,
  },
  titleHighlight: {
    textAlign: 'center',
    marginBottom: spacing.md,
  },
  subtitle: {
    textAlign: 'center',
    marginBottom: spacing['4xl'],
  },
  roleContainer: {
    gap: spacing.lg,
  },
  roleCard: {
    width: '100%',
  },
  card: {
    alignItems: 'center',
    paddingVertical: spacing['2xl'],
    borderWidth: 2,
    borderColor: colors.border.default,
    ...shadows.md,
  },
  iconContainer: {
    marginBottom: spacing.base,
  },
  roleTitle: {
    marginBottom: spacing.sm,
  },
  roleDesc: {
    textAlign: 'center',
    paddingHorizontal: spacing.lg,
  },
  footer: {
    textAlign: 'center',
    paddingBottom: spacing['2xl'],
  },
});

export default RoleSelectionScreen;
