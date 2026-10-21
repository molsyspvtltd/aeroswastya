/**
 * Traveler Home Screen
 * Dashboard showing current health status, vitals, and latest checkpoint
 */

import React, { useEffect } from 'react';
import { View, ScrollView, StyleSheet, RefreshControl } from 'react-native';
import { AppText, AppCard, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { fetchJourneyHistory } from '../../store/checkpointSlice';
import { CheckpointStatus } from '../../types';
import { TravelerTabScreenProps } from '../../navigation/types';

type Props = TravelerTabScreenProps<'TravelerHome'>;

const TravelerHomeScreen: React.FC<Props> = ({ navigation }) => {
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);
  const { journeyHistory, healthRecords, isLoading } = useAppSelector((state) => state.checkpoint);

  const latestRecord = healthRecords[healthRecords.length - 1];

  useEffect(() => {
    if (user?.id) {
      loadData();
    }
  }, [user]);

  const loadData = () => {
    if (user?.id) {
      // Journey history includes health records data
      dispatch(fetchJourneyHistory({ traveler_id: user.id }));
    }
  };

  const getStatusColor = (status: CheckpointStatus) => {
    switch (status) {
      case CheckpointStatus.GREEN:
        return colors.risk.green;
      case CheckpointStatus.AMBER:
        return colors.risk.amber;
      case CheckpointStatus.RED:
        return colors.risk.red;
      default:
        return colors.text.secondary;
    }
  };

  const getStatusBgColor = (status: CheckpointStatus) => {
    switch (status) {
      case CheckpointStatus.GREEN:
        return colors.risk.greenBg;
      case CheckpointStatus.AMBER:
        return colors.risk.amberBg;
      case CheckpointStatus.RED:
        return colors.risk.redBg;
      default:
        return colors.bg.surface;
    }
  };

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={
        <RefreshControl refreshing={isLoading} onRefresh={loadData} tintColor={colors.sky.blue} />
      }
    >
      {/* Welcome Header */}
      <View style={styles.header}>
        <AppText preset="h2">Welcome back,</AppText>
        <AppText preset="h1" color={colors.sky.blue}>
          {user?.full_name?.split(' ')[0] || 'Traveler'}
        </AppText>
      </View>

      {/* Current Status Card */}
      {latestRecord ? (
        <AppCard variant="elevated" style={styles.card}>
          <View style={styles.statusHeader}>
            <AppText preset="h3">Current Status</AppText>
            <View
              style={[
                styles.statusBadge,
                { backgroundColor: getStatusBgColor(latestRecord.checkpoint_status) },
              ]}
            >
              <AppText
                preset="labelLarge"
                color={getStatusColor(latestRecord.checkpoint_status)}
                style={styles.statusText}
              >
                {latestRecord.checkpoint_status}
              </AppText>
            </View>
          </View>

          <View style={styles.vitalsGrid}>
            {/* Temperature */}
            <View style={styles.vitalCard}>
              <AppText preset="caption" color={colors.text.secondary}>
                Temperature
              </AppText>
              <AppText preset="h2" color={colors.sky.blue}>
                {latestRecord.temperature.toFixed(1)}°C
              </AppText>
            </View>

            {/* Heart Rate */}
            {latestRecord.heart_rate && (
              <View style={styles.vitalCard}>
                <AppText preset="caption" color={colors.text.secondary}>
                  Heart Rate
                </AppText>
                <AppText preset="h2" color={colors.sky.blue}>
                  {latestRecord.heart_rate}
                </AppText>
                <AppText preset="caption" color={colors.text.disabled}>
                  bpm
                </AppText>
              </View>
            )}

            {/* SpO2 */}
            {latestRecord.oxygen_saturation && (
              <View style={styles.vitalCard}>
                <AppText preset="caption" color={colors.text.secondary}>
                  SpO2
                </AppText>
                <AppText preset="h2" color={colors.sky.blue}>
                  {latestRecord.oxygen_saturation.toFixed(0)}%
                </AppText>
              </View>
            )}

            {/* Risk Score */}
            {latestRecord.ml_risk_score !== undefined && (
              <View style={styles.vitalCard}>
                <AppText preset="caption" color={colors.text.secondary}>
                  Risk Score
                </AppText>
                <AppText preset="h2" color={getStatusColor(latestRecord.checkpoint_status)}>
                  {(latestRecord.ml_risk_score * 100).toFixed(0)}%
                </AppText>
              </View>
            )}
          </View>

          <AppText preset="caption" color={colors.text.disabled} style={styles.timestamp}>
            Last updated: {new Date(latestRecord.created_at).toLocaleString()}
          </AppText>
        </AppCard>
      ) : (
        <AppCard variant="elevated" style={styles.card}>
          <AppText preset="h3" style={styles.noDataTitle}>
            No Health Records Yet
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.noDataText}>
            You haven't completed any checkpoint screenings. Visit a checkpoint to get started.
          </AppText>
        </AppCard>
      )}

      {/* Journey Summary */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Journey Summary
        </AppText>
        <View style={styles.summaryRow}>
          <AppText preset="body" color={colors.text.secondary}>
            Checkpoints Passed:
          </AppText>
          <AppText preset="h3" color={colors.sky.blue}>
            {journeyHistory.length}
          </AppText>
        </View>
        {user?.passport_number && (
          <View style={styles.summaryRow}>
            <AppText preset="body" color={colors.text.secondary}>
              Passport:
            </AppText>
            <AppText preset="body">{user.passport_number}</AppText>
          </View>
        )}
        {user?.nationality && (
          <View style={styles.summaryRow}>
            <AppText preset="body" color={colors.text.secondary}>
              Nationality:
            </AppText>
            <AppText preset="body">{user.nationality}</AppText>
          </View>
        )}
      </AppCard>

      {/* Quick Actions */}
      <View style={styles.actions}>
        <AppButton
          title="View Health Passport"
          onPress={() => navigation.navigate('HealthPassport')}
          fullWidth
        />
        <AppButton
          title="Journey Timeline"
          variant="outline"
          onPress={() => navigation.navigate('Journey')}
          fullWidth
        />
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
    marginBottom: spacing['2xl'],
  },
  card: {
    marginBottom: spacing.base,
  },
  statusHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.lg,
  },
  statusBadge: {
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.xs,
    borderRadius: 20,
  },
  statusText: {
    fontWeight: '700',
  },
  vitalsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.md,
    marginBottom: spacing.base,
  },
  vitalCard: {
    flex: 1,
    minWidth: '45%',
    backgroundColor: colors.bg.main,
    padding: spacing.base,
    borderRadius: 12,
    alignItems: 'center',
  },
  timestamp: {
    marginTop: spacing.sm,
    textAlign: 'center',
  },
  noDataTitle: {
    marginBottom: spacing.sm,
  },
  noDataText: {
    lineHeight: 22,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  summaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  actions: {
    gap: spacing.base,
    marginTop: spacing.base,
  },
});

export default TravelerHomeScreen;
