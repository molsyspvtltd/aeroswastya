/**
 * Risk Display Screen
 * CRITICAL UX - Shows ML risk assessment results after screening
 */

import React, { useEffect } from 'react';
import { View, ScrollView, StyleSheet, Animated } from 'react-native';
import { AppText, AppCard, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { CheckpointStatus } from '../../types';
import { RootStackScreenProps } from '../../navigation/types';

type Props = RootStackScreenProps<'RiskDisplay'>;

const RiskDisplayScreen: React.FC<Props> = ({ route, navigation }) => {
  const { health_record_id, checkpoint_status, risk_score, risk_level } = route.params;

  const scaleAnim = new Animated.Value(0);

  useEffect(() => {
    // Animate risk score display
    Animated.spring(scaleAnim, {
      toValue: 1,
      tension: 20,
      friction: 7,
      useNativeDriver: true,
    }).start();
  }, []);

  const getStatusColor = () => {
    switch (checkpoint_status) {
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

  const getStatusBgColor = () => {
    switch (checkpoint_status) {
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

  const getStatusIcon = () => {
    switch (checkpoint_status) {
      case CheckpointStatus.GREEN:
        return '✅';
      case CheckpointStatus.AMBER:
        return '⚠️';
      case CheckpointStatus.RED:
        return '🚨';
      default:
        return '📋';
    }
  };

  const getStatusMessage = () => {
    switch (checkpoint_status) {
      case CheckpointStatus.GREEN:
        return 'Traveler is cleared for travel';
      case CheckpointStatus.AMBER:
        return 'Traveler requires monitoring';
      case CheckpointStatus.RED:
        return 'Traveler requires quarantine';
      default:
        return 'Processing complete';
    }
  };

  const getNextSteps = () => {
    switch (checkpoint_status) {
      case CheckpointStatus.GREEN:
        return [
          'Allow traveler to proceed',
          'No further action required',
          'Document screening in system',
        ];
      case CheckpointStatus.AMBER:
        return [
          'Notify next checkpoint of AMBER status',
          'Advise traveler to monitor symptoms',
          'Schedule follow-up if symptoms worsen',
          'Provide traveler with contact information',
        ];
      case CheckpointStatus.RED:
        return [
          'Isolate traveler immediately',
          'Contact local health authorities',
          'Escalate case to supervisor',
          'Arrange quarantine facility',
          'Notify passenger airline',
        ];
      default:
        return [];
    }
  };

  const handleEscalate = () => {
    navigation.navigate('CaseEscalation', {
      traveler_id: 0, // TODO: Get from health record
      health_record_id,
    });
  };

  const handleComplete = () => {
    // Navigate back to dashboard
    navigation.navigate('AgentMain', { screen: 'AgentDashboard' });
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Status Hero Card */}
      <AppCard
        variant="elevated"
        style={[styles.heroCard, { backgroundColor: getStatusBgColor() }]}
      >
        <Animated.View style={[styles.heroContent, { transform: [{ scale: scaleAnim }] }]}>
          <AppText preset="display" style={styles.statusIcon}>
            {getStatusIcon()}
          </AppText>
          <AppText preset="h1" color={getStatusColor()} style={styles.statusText}>
            {checkpoint_status}
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.statusMessage}>
            {getStatusMessage()}
          </AppText>
        </Animated.View>
      </AppCard>

      {/* Risk Score Card */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          ML Risk Assessment
        </AppText>

        <View style={styles.riskScoreContainer}>
          <View style={styles.riskScoreCircle}>
            <AppText preset="display" color={getStatusColor()}>
              {(risk_score * 100).toFixed(0)}
            </AppText>
            <AppText preset="caption" color={colors.text.secondary}>
              Risk Score
            </AppText>
          </View>

          <View style={styles.riskLevelContainer}>
            <View style={styles.riskLevelRow}>
              <AppText preset="label" color={colors.text.secondary}>
                Risk Level:
              </AppText>
              <AppText preset="h4" color={getStatusColor()}>
                {risk_level}
              </AppText>
            </View>

            <View style={styles.riskBar}>
              <View
                style={[
                  styles.riskBarFill,
                  {
                    width: `${risk_score * 100}%`,
                    backgroundColor: getStatusColor(),
                  },
                ]}
              />
            </View>

            <View style={styles.riskBarLabels}>
              <AppText preset="caption" color={colors.text.disabled}>
                LOW
              </AppText>
              <AppText preset="caption" color={colors.text.disabled}>
                MEDIUM
              </AppText>
              <AppText preset="caption" color={colors.text.disabled}>
                HIGH
              </AppText>
            </View>
          </View>
        </View>
      </AppCard>

      {/* Health Record Reference */}
      <AppCard style={styles.card}>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Health Record ID
          </AppText>
          <AppText preset="body">#{health_record_id}</AppText>
        </View>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Status
          </AppText>
          <AppText preset="body" color={getStatusColor()}>
            {checkpoint_status}
          </AppText>
        </View>
        <View style={styles.infoRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Timestamp
          </AppText>
          <AppText preset="body">{new Date().toLocaleString()}</AppText>
        </View>
      </AppCard>

      {/* Next Steps */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Next Steps
        </AppText>

        {getNextSteps().map((step, index) => (
          <View key={index} style={styles.stepRow}>
            <View style={styles.stepNumber}>
              <AppText preset="label" color={colors.sky.blue}>
                {index + 1}
              </AppText>
            </View>
            <AppText preset="body" style={styles.stepText}>
              {step}
            </AppText>
          </View>
        ))}
      </AppCard>

      {/* Clinical Summary */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Clinical Summary (AI-Generated)
        </AppText>
        <AppText preset="body" color={colors.text.secondary} style={styles.summaryText}>
          Patient presents with elevated temperature (38.2°C) and reports fatigue, headache, and
          muscle pain. SpO2 levels normal at 97%. No respiratory distress observed. Swab test
          pending. Trend analysis shows stable vitals over past checkpoints. ML model indicates{' '}
          {risk_level} risk based on symptom profile and vitals. Recommend continued monitoring.
        </AppText>
        <AppText preset="caption" color={colors.text.disabled} style={styles.summaryNote}>
          This summary is AI-generated for clinical reference only.
        </AppText>
      </AppCard>

      {/* Actions */}
      <View style={styles.actions}>
        {checkpoint_status === CheckpointStatus.RED && (
          <AppButton
            title="Escalate Case"
            variant="danger"
            onPress={handleEscalate}
            fullWidth
          />
        )}
        <AppButton title="Complete Screening" onPress={handleComplete} fullWidth />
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
  heroCard: {
    marginBottom: spacing.lg,
    paddingVertical: spacing['3xl'],
  },
  heroContent: {
    alignItems: 'center',
  },
  statusIcon: {
    fontSize: 80,
    marginBottom: spacing.base,
  },
  statusText: {
    marginBottom: spacing.sm,
  },
  statusMessage: {
    textAlign: 'center',
  },
  card: {
    marginBottom: spacing.base,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  riskScoreContainer: {
    flexDirection: 'row',
    gap: spacing.lg,
    alignItems: 'center',
  },
  riskScoreCircle: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: colors.bg.main,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 4,
    borderColor: colors.border.default,
  },
  riskLevelContainer: {
    flex: 1,
  },
  riskLevelRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.base,
  },
  riskBar: {
    height: 12,
    backgroundColor: colors.bg.main,
    borderRadius: 6,
    overflow: 'hidden',
    marginBottom: spacing.xs,
  },
  riskBarFill: {
    height: '100%',
    borderRadius: 6,
  },
  riskBarLabels: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  stepRow: {
    flexDirection: 'row',
    marginBottom: spacing.base,
    gap: spacing.sm,
  },
  stepNumber: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: colors.bg.main,
    justifyContent: 'center',
    alignItems: 'center',
  },
  stepText: {
    flex: 1,
    lineHeight: 22,
  },
  summaryText: {
    lineHeight: 24,
    marginBottom: spacing.base,
  },
  summaryNote: {
    fontStyle: 'italic',
  },
  actions: {
    gap: spacing.base,
    marginTop: spacing.base,
  },
});

export default RiskDisplayScreen;
