/**
 * Health Passport Screen
 * QR code for agent scanning + health summary
 */

import React from 'react';
import { View, ScrollView, StyleSheet, Dimensions } from 'react-native';
import { AppText, AppCard } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppSelector } from '../../hooks/useRedux';
import { CheckpointStatus } from '../../types';

const { width } = Dimensions.get('window');
const QR_SIZE = width * 0.6;

const HealthPassportScreen: React.FC = () => {
  const { user } = useAppSelector((state) => state.auth);
  const { healthRecords } = useAppSelector((state) => state.checkpoint);

  const latestRecord = healthRecords[healthRecords.length - 1];

  // QR Code data format: {traveler_id}|{pnr}|{latest_checkpoint}
  const qrData = latestRecord
    ? `${user?.id}|${latestRecord.pnr}|${healthRecords.length}`
    : `${user?.id}|PENDING|0`;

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

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Passport Header */}
      <View style={styles.header}>
        <AppText preset="h2" style={styles.title}>
          Health Passport
        </AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Show this QR code at checkpoints
        </AppText>
      </View>

      {/* QR Code Card */}
      <AppCard variant="elevated" style={styles.qrCard}>
        {/* Placeholder QR Code - In real app, use react-native-qrcode-svg */}
        <View style={[styles.qrPlaceholder, { width: QR_SIZE, height: QR_SIZE }]}>
          <AppText preset="h1" color={colors.text.disabled} style={styles.qrIcon}>
            📱
          </AppText>
          <AppText preset="caption" color={colors.text.disabled} style={styles.qrText}>
            QR CODE
          </AppText>
          <AppText preset="caption" color={colors.text.disabled} style={styles.qrData}>
            {qrData}
          </AppText>
        </View>

        {/* Status Badge */}
        {latestRecord && (
          <View
            style={[
              styles.statusBadge,
              {
                backgroundColor:
                  latestRecord.checkpoint_status === CheckpointStatus.GREEN
                    ? colors.risk.greenBg
                    : latestRecord.checkpoint_status === CheckpointStatus.AMBER
                    ? colors.risk.amberBg
                    : colors.risk.redBg,
              },
            ]}
          >
            <AppText
              preset="h4"
              color={getStatusColor(latestRecord.checkpoint_status)}
              style={styles.statusText}
            >
              {latestRecord.checkpoint_status}
            </AppText>
          </View>
        )}
      </AppCard>

      {/* Traveler Info */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Traveler Information
        </AppText>

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Full Name
          </AppText>
          <AppText preset="body">{user?.full_name}</AppText>
        </View>

        {user?.passport_number && (
          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              Passport Number
            </AppText>
            <AppText preset="body">{user?.passport_number}</AppText>
          </View>
        )}

        {user?.nationality && (
          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              Nationality
            </AppText>
            <AppText preset="body">{user?.nationality}</AppText>
          </View>
        )}

        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Traveler ID
          </AppText>
          <AppText preset="body">#{user?.id}</AppText>
        </View>
      </AppCard>

      {/* Latest Checkpoint */}
      {latestRecord && (
        <AppCard style={styles.card}>
          <AppText preset="h3" style={styles.cardTitle}>
            Latest Checkpoint
          </AppText>

          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              PNR
            </AppText>
            <AppText preset="body">{latestRecord.pnr}</AppText>
          </View>

          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              Temperature
            </AppText>
            <AppText preset="body">{latestRecord.temperature.toFixed(1)}°C</AppText>
          </View>

          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              Status
            </AppText>
            <AppText preset="body" color={getStatusColor(latestRecord.checkpoint_status)}>
              {latestRecord.checkpoint_status}
            </AppText>
          </View>

          <View style={styles.infoRow}>
            <AppText preset="label" color={colors.text.secondary}>
              Screened At
            </AppText>
            <AppText preset="body">
              {new Date(latestRecord.created_at).toLocaleDateString()}
            </AppText>
          </View>
        </AppCard>
      )}

      {/* Instructions */}
      <AppCard style={styles.card}>
        <AppText preset="h4" style={styles.cardTitle}>
          How to Use
        </AppText>
        <View style={styles.instructionStep}>
          <AppText preset="body" color={colors.sky.blue} style={styles.stepNumber}>
            1.
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.stepText}>
            Present this QR code to the health agent at the checkpoint
          </AppText>
        </View>
        <View style={styles.instructionStep}>
          <AppText preset="body" color={colors.sky.blue} style={styles.stepNumber}>
            2.
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.stepText}>
            Agent will scan to retrieve your health history
          </AppText>
        </View>
        <View style={styles.instructionStep}>
          <AppText preset="body" color={colors.sky.blue} style={styles.stepNumber}>
            3.
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.stepText}>
            Complete the health screening with the agent
          </AppText>
        </View>
        <View style={styles.instructionStep}>
          <AppText preset="body" color={colors.sky.blue} style={styles.stepNumber}>
            4.
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.stepText}>
            Your updated status will appear here immediately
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
  title: {
    marginBottom: spacing.xs,
  },
  qrCard: {
    alignItems: 'center',
    paddingVertical: spacing['3xl'],
    marginBottom: spacing.base,
  },
  qrPlaceholder: {
    backgroundColor: colors.white,
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 16,
    marginBottom: spacing.lg,
  },
  qrIcon: {
    fontSize: 64,
    marginBottom: spacing.sm,
  },
  qrText: {
    fontSize: 18,
    fontWeight: '700',
    marginBottom: spacing.xs,
  },
  qrData: {
    fontSize: 10,
    marginTop: spacing.sm,
  },
  statusBadge: {
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
    borderRadius: 24,
    marginTop: spacing.base,
  },
  statusText: {
    fontWeight: '700',
    textAlign: 'center',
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
  instructionStep: {
    flexDirection: 'row',
    marginBottom: spacing.base,
  },
  stepNumber: {
    fontWeight: '700',
    marginRight: spacing.sm,
    minWidth: 24,
  },
  stepText: {
    flex: 1,
    lineHeight: 22,
  },
});

export default HealthPassportScreen;
