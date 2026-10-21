/**
 * Journey Timeline Screen
 * Checkpoint history with temperature trend chart
 */

import React, { useEffect } from 'react';
import { View, ScrollView, StyleSheet, Dimensions } from 'react-native';
import { LineChart } from 'react-native-chart-kit';
import { AppText, AppCard } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { fetchJourneyHistory } from '../../store/checkpointSlice';
import { CheckpointStatus } from '../../types';

const { width } = Dimensions.get('window');

const JourneyTimelineScreen: React.FC = () => {
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);
  const { journeyHistory, isLoading } = useAppSelector((state) => state.checkpoint);

  useEffect(() => {
    if (user?.id) {
      dispatch(fetchJourneyHistory({ traveler_id: user.id }));
    }
  }, [user]);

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

  const getStatusIcon = (status: CheckpointStatus) => {
    switch (status) {
      case CheckpointStatus.GREEN:
        return '✅';
      case CheckpointStatus.AMBER:
        return '⚠️';
      case CheckpointStatus.RED:
        return '🚨';
      default:
        return '📍';
    }
  };

  // Prepare chart data
  const chartData = {
    labels: journeyHistory.map((_, index) => `CP${index + 1}`),
    datasets: [
      {
        data: journeyHistory.length > 0 ? journeyHistory.map((h) => h.temperature) : [37.0],
        color: () => colors.sky.blue,
        strokeWidth: 3,
      },
    ],
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header */}
      <View style={styles.header}>
        <AppText preset="h2">Journey Timeline</AppText>
        <AppText preset="body" color={colors.text.secondary}>
          {journeyHistory.length} checkpoints passed
        </AppText>
      </View>

      {/* Temperature Trend Chart */}
      {journeyHistory.length > 0 && (
        <AppCard variant="elevated" style={styles.card}>
          <AppText preset="h3" style={styles.cardTitle}>
            Temperature Trend
          </AppText>
          <LineChart
            data={chartData}
            width={width - spacing['2xl'] * 2 - spacing.base * 2}
            height={200}
            chartConfig={{
              backgroundColor: colors.bg.surface,
              backgroundGradientFrom: colors.bg.surface,
              backgroundGradientTo: colors.bg.surface,
              decimalPlaces: 1,
              color: (opacity = 1) => `rgba(134, 181, 250, ${opacity})`,
              labelColor: () => colors.text.secondary,
              style: {
                borderRadius: 16,
              },
              propsForDots: {
                r: '6',
                strokeWidth: '2',
                stroke: colors.sky.blue,
              },
            }}
            bezier
            style={styles.chart}
          />
        </AppCard>
      )}

      {/* Timeline */}
      <AppText preset="h3" style={styles.timelineTitle}>
        Checkpoint History
      </AppText>

      {journeyHistory.length > 0 ? (
        journeyHistory.map((checkpoint, index) => (
          <View key={checkpoint.checkpoint_id + checkpoint.screened_at} style={styles.timelineItem}>
            {/* Timeline Connector */}
            {index < journeyHistory.length - 1 && <View style={styles.timelineLine} />}

            {/* Status Icon */}
            <View style={styles.timelineDot}>
              <AppText preset="h4">{getStatusIcon(checkpoint.checkpoint_status)}</AppText>
            </View>

            {/* Checkpoint Card */}
            <AppCard style={styles.checkpointCard}>
              <View style={styles.checkpointHeader}>
                <AppText preset="h4">{checkpoint.checkpoint_name}</AppText>
                <AppText
                  preset="label"
                  color={getStatusColor(checkpoint.checkpoint_status)}
                  style={styles.statusLabel}
                >
                  {checkpoint.checkpoint_status}
                </AppText>
              </View>

              <View style={styles.checkpointDetails}>
                <View style={styles.detailRow}>
                  <AppText preset="caption" color={colors.text.secondary}>
                    Temperature:
                  </AppText>
                  <AppText preset="body">{checkpoint.temperature.toFixed(1)}°C</AppText>
                </View>

                {checkpoint.risk_score !== undefined && (
                  <View style={styles.detailRow}>
                    <AppText preset="caption" color={colors.text.secondary}>
                      Risk Score:
                    </AppText>
                    <AppText preset="body" color={getStatusColor(checkpoint.checkpoint_status)}>
                      {(checkpoint.risk_score * 100).toFixed(0)}%
                    </AppText>
                  </View>
                )}

                <View style={styles.detailRow}>
                  <AppText preset="caption" color={colors.text.secondary}>
                    Date:
                  </AppText>
                  <AppText preset="caption">
                    {new Date(checkpoint.screened_at).toLocaleString()}
                  </AppText>
                </View>
              </View>

              {/* ICD-10 Codes */}
              {checkpoint.icd10_codes && checkpoint.icd10_codes.length > 0 && (
                <View style={styles.icd10Container}>
                  <AppText preset="caption" color={colors.text.disabled} style={styles.icd10Label}>
                    ICD-10:
                  </AppText>
                  <View style={styles.icd10Codes}>
                    {checkpoint.icd10_codes.map((code, idx) => (
                      <View key={idx} style={styles.icd10Badge}>
                        <AppText preset="caption" color={colors.text.secondary}>
                          {code}
                        </AppText>
                      </View>
                    ))}
                  </View>
                </View>
              )}
            </AppCard>
          </View>
        ))
      ) : (
        <AppCard style={styles.emptyCard}>
          <AppText preset="h4" style={styles.emptyTitle}>
            No Journey History
          </AppText>
          <AppText preset="body" color={colors.text.secondary}>
            Your checkpoint history will appear here once you complete your first screening.
          </AppText>
        </AppCard>
      )}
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
    marginBottom: spacing.lg,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  chart: {
    marginVertical: spacing.sm,
    borderRadius: 16,
  },
  timelineTitle: {
    marginBottom: spacing.base,
    marginTop: spacing.base,
  },
  timelineItem: {
    position: 'relative',
    paddingLeft: spacing['2xl'] + spacing.base,
    marginBottom: spacing.lg,
  },
  timelineLine: {
    position: 'absolute',
    left: 15,
    top: 40,
    bottom: -spacing.lg,
    width: 2,
    backgroundColor: colors.border.default,
  },
  timelineDot: {
    position: 'absolute',
    left: 0,
    top: 8,
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: colors.bg.surface,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 2,
    borderColor: colors.border.default,
  },
  checkpointCard: {
    marginLeft: spacing.sm,
  },
  checkpointHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.sm,
  },
  statusLabel: {
    fontWeight: '700',
  },
  checkpointDetails: {
    gap: spacing.xs,
    marginBottom: spacing.sm,
  },
  detailRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  icd10Container: {
    marginTop: spacing.sm,
    paddingTop: spacing.sm,
    borderTopWidth: 1,
    borderTopColor: colors.border.default,
  },
  icd10Label: {
    marginBottom: spacing.xs,
  },
  icd10Codes: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.xs,
  },
  icd10Badge: {
    backgroundColor: colors.bg.main,
    paddingHorizontal: spacing.sm,
    paddingVertical: spacing.xs,
    borderRadius: 12,
  },
  emptyCard: {
    padding: spacing['2xl'],
    alignItems: 'center',
  },
  emptyTitle: {
    marginBottom: spacing.sm,
  },
});

export default JourneyTimelineScreen;
