/**
 * Agent Profile Screen
 * Agent profile settings and statistics
 */

import React from 'react';
import { View, ScrollView, StyleSheet, Alert } from 'react-native';
import { AppText, AppCard, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { logout } from '../../store/authSlice';
import { AgentTabScreenProps } from '../../navigation/types';

type Props = AgentTabScreenProps<'AgentProfile'>;

const AgentProfileScreen: React.FC<Props> = () => {
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);

  const handleLogout = () => {
    Alert.alert('Logout', 'Are you sure you want to logout?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Logout',
        style: 'destructive',
        onPress: () => {
          dispatch(logout());
        },
      },
    ]);
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header */}
      <View style={styles.header}>
        <View style={styles.avatar}>
          <AppText preset="display" color={colors.sky.blue}>
            {user?.full_name?.charAt(0).toUpperCase() || 'A'}
          </AppText>
        </View>
        <AppText preset="h2" style={styles.userName}>
          {user?.full_name}
        </AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Health Screening Agent
        </AppText>
      </View>

      {/* Agent Information */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Agent Information
        </AppText>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Agent ID
          </AppText>
          <AppText preset="body">#{user?.id}</AppText>
        </View>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Phone Number
          </AppText>
          <AppText preset="body">{user?.phone}</AppText>
        </View>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Email
          </AppText>
          <AppText preset="body">{user?.email || 'Not set'}</AppText>
        </View>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Checkpoint ID
          </AppText>
          <AppText preset="body">#{user?.checkpoint_id || 'N/A'}</AppText>
        </View>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Account Status
          </AppText>
          <AppText preset="body" color={colors.risk.green}>
            {user?.is_active ? 'Active' : 'Inactive'}
          </AppText>
        </View>
      </AppCard>

      {/* Performance Stats */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          This Month's Performance
        </AppText>

        <View style={styles.statsGrid}>
          <View style={styles.statCard}>
            <AppText preset="caption" color={colors.text.secondary}>
              Screenings
            </AppText>
            <AppText preset="h2" color={colors.sky.blue}>
              247
            </AppText>
          </View>

          <View style={styles.statCard}>
            <AppText preset="caption" color={colors.text.secondary}>
              Cases Handled
            </AppText>
            <AppText preset="h2" color={colors.sky.blue}>
              18
            </AppText>
          </View>

          <View style={styles.statCard}>
            <AppText preset="caption" color={colors.text.secondary}>
              Avg Response Time
            </AppText>
            <AppText preset="h2" color={colors.sky.blue}>
              8m
            </AppText>
          </View>

          <View style={styles.statCard}>
            <AppText preset="caption" color={colors.text.secondary}>
              Clearance Rate
            </AppText>
            <AppText preset="h2" color={colors.risk.green}>
              92%
            </AppText>
          </View>
        </View>
      </AppCard>

      {/* Certifications */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Certifications
        </AppText>

        <View style={styles.certBadge}>
          <AppText preset="label" color={colors.risk.green}>
            ✓ Health Screening Certified
          </AppText>
        </View>
        <View style={styles.certBadge}>
          <AppText preset="label" color={colors.risk.green}>
            ✓ HIPAA Compliance Training
          </AppText>
        </View>
        <View style={styles.certBadge}>
          <AppText preset="label" color={colors.risk.green}>
            ✓ Emergency Response Protocol
          </AppText>
        </View>
      </AppCard>

      {/* App Settings */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          App Settings
        </AppText>

        <View style={styles.settingRow}>
          <AppText preset="body">Version</AppText>
          <AppText preset="body" color={colors.text.secondary}>
            1.0.0
          </AppText>
        </View>

        <View style={styles.settingRow}>
          <AppText preset="body">Build</AppText>
          <AppText preset="body" color={colors.text.secondary}>
            2026.06.16
          </AppText>
        </View>
      </AppCard>

      {/* Support */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Support
        </AppText>

        <AppButton
          title="Contact Support"
          variant="outline"
          onPress={() => Alert.alert('Support', 'agent-support@aerohealth.com')}
          fullWidth
        />
      </AppCard>

      {/* Logout */}
      <AppCard style={[styles.card, styles.dangerCard]}>
        <AppText preset="h3" style={styles.cardTitle}>
          Account Actions
        </AppText>

        <AppButton title="Logout" variant="danger" onPress={handleLogout} fullWidth />
      </AppCard>

      {/* Footer */}
      <View style={styles.footer}>
        <AppText preset="caption" color={colors.text.disabled} style={styles.footerText}>
          AeroHealth Sentinel - Agent Portal
        </AppText>
        <AppText preset="caption" color={colors.text.disabled}>
          Protecting public health at every checkpoint
        </AppText>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.bg.main,
  },
  content: {
    padding: spacing['2xl'],
    paddingBottom: spacing['4xl'],
  },
  header: {
    alignItems: 'center',
    marginBottom: spacing['2xl'],
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: colors.navy.mid,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: spacing.base,
    borderWidth: 3,
    borderColor: colors.sky.blue,
  },
  userName: {
    marginBottom: spacing.xs,
  },
  card: {
    marginBottom: spacing.base,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  statsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.md,
  },
  statCard: {
    flex: 1,
    minWidth: '45%',
    backgroundColor: colors.bg.main,
    padding: spacing.base,
    borderRadius: 12,
    alignItems: 'center',
  },
  certBadge: {
    backgroundColor: colors.risk.greenBg,
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.sm,
    borderRadius: 8,
    marginBottom: spacing.sm,
  },
  settingRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
  },
  dangerCard: {
    borderWidth: 1,
    borderColor: colors.danger,
  },
  footer: {
    alignItems: 'center',
    marginTop: spacing['2xl'],
  },
  footerText: {
    marginBottom: spacing.xs,
  },
});

export default AgentProfileScreen;
