/**
 * Agent Dashboard Screen
 * Today's screenings, statistics, and quick actions
 */

import React, { useEffect, useState } from 'react';
import { View, ScrollView, StyleSheet, RefreshControl } from 'react-native';
import { AppText, AppCard, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppSelector } from '../../hooks/useRedux';
import { AgentTabScreenProps } from '../../navigation/types';
import { CheckpointStatus } from '../../types';

type Props = AgentTabScreenProps<'AgentDashboard'>;

interface DashboardStats {
  today_screenings: number;
  green_count: number;
  amber_count: number;
  red_count: number;
  pending_cases: number;
}

const AgentDashboardScreen: React.FC<Props> = ({ navigation }) => {
  const { user } = useAppSelector((state) => state.auth);
  const [isLoading, setIsLoading] = useState(false);
  const [stats, setStats] = useState<DashboardStats>({
    today_screenings: 0,
    green_count: 0,
    amber_count: 0,
    red_count: 0,
    pending_cases: 0,
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setIsLoading(true);
    // Simulate API call - In real app, fetch from /api/v1/agent/dashboard
    await new Promise((resolve) => setTimeout(resolve, 1000));

    // Mock data for demo
    setStats({
      today_screenings: 24,
      green_count: 18,
      amber_count: 4,
      red_count: 2,
      pending_cases: 3,
    });
    setIsLoading(false);
  };

  const getCompletionRate = () => {
    const total = stats.green_count + stats.amber_count + stats.red_count;
    return total > 0 ? ((stats.green_count / total) * 100).toFixed(0) : '0';
  };

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={
        <RefreshControl refreshing={isLoading} onRefresh={loadDashboardData} tintColor={colors.sky.blue} />
      }
    >
      {/* Welcome Header */}
      <View style={styles.header}>
        <AppText preset="h2">Welcome back,</AppText>
        <AppText preset="h1" color={colors.sky.blue}>
          Agent {user?.full_name?.split(' ')[0] || 'Professional'}
        </AppText>
        <AppText preset="body" color={colors.text.secondary}>
          {user?.checkpoint_id ? `Checkpoint #${user.checkpoint_id}` : 'Health Screening Agent'}
        </AppText>
      </View>

      {/* Quick Actions */}
      <View style={styles.quickActions}>
        <AppButton
          title="Scan Traveler QR"
          onPress={() => navigation.navigate('QRScanner')}
          fullWidth
        />
      </View>

      {/* Today's Statistics */}
      <AppCard variant="elevated" style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Today's Screenings
        </AppText>

        <View style={styles.statsGrid}>
          {/* Total Screenings */}
          <View style={[styles.statCard, styles.statCardPrimary]}>
            <AppText preset="caption" color={colors.text.secondary}>
              Total
            </AppText>
            <AppText preset="display" color={colors.sky.blue}>
              {stats.today_screenings}
            </AppText>
            <AppText preset="caption" color={colors.text.disabled}>
              screenings
            </AppText>
          </View>

          {/* Completion Rate */}
          <View style={[styles.statCard, styles.statCardSuccess]}>
            <AppText preset="caption" color={colors.text.secondary}>
              Clearance
            </AppText>
            <AppText preset="display" color={colors.risk.green}>
              {getCompletionRate()}%
            </AppText>
            <AppText preset="caption" color={colors.text.disabled}>
              cleared
            </AppText>
          </View>
        </View>
      </AppCard>

      {/* Status Breakdown */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Status Breakdown
        </AppText>

        {/* GREEN */}
        <View style={styles.statusRow}>
          <View style={styles.statusLeft}>
            <View style={[styles.statusDot, { backgroundColor: colors.risk.green }]} />
            <AppText preset="body">GREEN - Cleared</AppText>
          </View>
          <AppText preset="h4" color={colors.risk.green}>
            {stats.green_count}
          </AppText>
        </View>

        {/* AMBER */}
        <View style={styles.statusRow}>
          <View style={styles.statusLeft}>
            <View style={[styles.statusDot, { backgroundColor: colors.risk.amber }]} />
            <AppText preset="body">AMBER - Monitor</AppText>
          </View>
          <AppText preset="h4" color={colors.risk.amber}>
            {stats.amber_count}
          </AppText>
        </View>

        {/* RED */}
        <View style={styles.statusRow}>
          <View style={styles.statusLeft}>
            <View style={[styles.statusDot, { backgroundColor: colors.risk.red }]} />
            <AppText preset="body">RED - Quarantine</AppText>
          </View>
          <AppText preset="h4" color={colors.risk.red}>
            {stats.red_count}
          </AppText>
        </View>
      </AppCard>

      {/* Pending Cases */}
      {stats.pending_cases > 0 && (
        <AppCard style={[styles.card, styles.alertCard]}>
          <View style={styles.alertHeader}>
            <AppText preset="h3">Pending Cases</AppText>
            <View style={styles.alertBadge}>
              <AppText preset="h4" color={colors.danger}>
                {stats.pending_cases}
              </AppText>
            </View>
          </View>
          <AppText preset="body" color={colors.text.secondary} style={styles.alertText}>
            You have {stats.pending_cases} cases requiring attention or escalation.
          </AppText>
          <AppButton
            title="View Cases"
            variant="outline"
            onPress={() => navigation.navigate('AgentCases')}
            fullWidth
          />
        </AppCard>
      )}

      {/* Recent Activity */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Recent Activity
        </AppText>

        <View style={styles.activityItem}>
          <View style={styles.activityIcon}>
            <AppText preset="h3">✅</AppText>
          </View>
          <View style={styles.activityContent}>
            <AppText preset="body">Cleared traveler #1247</AppText>
            <AppText preset="caption" color={colors.text.disabled}>
              2 minutes ago
            </AppText>
          </View>
        </View>

        <View style={styles.activityItem}>
          <View style={styles.activityIcon}>
            <AppText preset="h3">⚠️</AppText>
          </View>
          <View style={styles.activityContent}>
            <AppText preset="body">AMBER status - traveler #1246</AppText>
            <AppText preset="caption" color={colors.text.disabled}>
              15 minutes ago
            </AppText>
          </View>
        </View>

        <View style={styles.activityItem}>
          <View style={styles.activityIcon}>
            <AppText preset="h3">🚨</AppText>
          </View>
          <View style={styles.activityContent}>
            <AppText preset="body">RED alert - Case #AHS-2026-00042</AppText>
            <AppText preset="caption" color={colors.text.disabled}>
              1 hour ago
            </AppText>
          </View>
        </View>
      </AppCard>

      {/* Checkpoint Info */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Your Checkpoint
        </AppText>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Agent ID
          </AppText>
          <AppText preset="body">#{user?.id}</AppText>
        </View>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Checkpoint ID
          </AppText>
          <AppText preset="body">#{user?.checkpoint_id || 'N/A'}</AppText>
        </View>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Status
          </AppText>
          <AppText preset="body" color={colors.risk.green}>
            Active
          </AppText>
        </View>
      </AppCard>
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
    marginBottom: spacing['2xl'],
  },
  quickActions: {
    marginBottom: spacing.lg,
  },
  card: {
    marginBottom: spacing.base,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: spacing.md,
  },
  statCard: {
    flex: 1,
    padding: spacing.lg,
    borderRadius: 12,
    alignItems: 'center',
  },
  statCardPrimary: {
    backgroundColor: colors.bg.main,
  },
  statCardSuccess: {
    backgroundColor: colors.risk.greenBg,
  },
  statusRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.base,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  statusLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.sm,
  },
  statusDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
  },
  alertCard: {
    borderWidth: 2,
    borderColor: colors.danger,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.sm,
  },
  alertBadge: {
    backgroundColor: colors.dangerBg,
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.xs,
    borderRadius: 16,
  },
  alertText: {
    marginBottom: spacing.base,
  },
  activityItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    paddingVertical: spacing.sm,
    gap: spacing.sm,
  },
  activityIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: colors.bg.main,
    justifyContent: 'center',
    alignItems: 'center',
  },
  activityContent: {
    flex: 1,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
});

export default AgentDashboardScreen;
