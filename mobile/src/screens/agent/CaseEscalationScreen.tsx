/**
 * Case Escalation Screen
 * Escalate RED cases to supervisor or ICMR
 */

import React, { useState } from 'react';
import { View, ScrollView, StyleSheet, Alert } from 'react-native';
import { AppText, AppCard, AppInput, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { RootStackScreenProps } from '../../navigation/types';

type Props = RootStackScreenProps<'CaseEscalation'>;

type EscalationType = 'SUPERVISOR' | 'ICMR' | 'MEDICAL_TEAM' | '';

const CaseEscalationScreen: React.FC<Props> = ({ route, navigation }) => {
  const { traveler_id, health_record_id } = route.params;

  const [escalationType, setEscalationType] = useState<EscalationType>('');
  const [urgencyLevel, setUrgencyLevel] = useState<'LOW' | 'MEDIUM' | 'HIGH' | ''>('');
  const [description, setDescription] = useState('');
  const [contactDetails, setContactDetails] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleEscalate = async () => {
    // Validation
    if (!escalationType) {
      Alert.alert('Validation Error', 'Please select escalation type.');
      return;
    }

    if (!urgencyLevel) {
      Alert.alert('Validation Error', 'Please select urgency level.');
      return;
    }

    if (!description.trim()) {
      Alert.alert('Validation Error', 'Please provide a description.');
      return;
    }

    setIsSubmitting(true);

    try {
      // In real app: POST /api/v1/cases/escalate
      await new Promise((resolve) => setTimeout(resolve, 2000));

      Alert.alert(
        'Case Escalated',
        `Case has been escalated to ${escalationType}. Case number: AHS-2026-${Math.floor(
          Math.random() * 10000
        ).toString().padStart(5, '0')}`,
        [
          {
            text: 'OK',
            onPress: () => {
              navigation.navigate('AgentMain', { screen: 'AgentDashboard' });
            },
          },
        ]
      );
    } catch (error: any) {
      Alert.alert('Escalation Failed', error || 'Failed to escalate case.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header */}
      <View style={styles.header}>
        <AppText preset="h2">Escalate Case</AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Health Record: #{health_record_id}
        </AppText>
      </View>

      {/* Warning Card */}
      <AppCard style={styles.warningCard}>
        <AppText preset="h4" color={colors.danger} style={styles.warningTitle}>
          🚨 Critical Case Escalation
        </AppText>
        <AppText preset="body" color={colors.text.secondary}>
          This case requires immediate attention. Ensure all required information is accurate
          before escalating.
        </AppText>
      </AppCard>

      {/* Escalation Type */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Escalation Type *
        </AppText>

        <View style={styles.optionsGrid}>
          <AppButton
            title="Supervisor"
            variant={escalationType === 'SUPERVISOR' ? 'primary' : 'outline'}
            onPress={() => setEscalationType('SUPERVISOR')}
            style={styles.optionButton}
          />
          <AppButton
            title="ICMR"
            variant={escalationType === 'ICMR' ? 'primary' : 'outline'}
            onPress={() => setEscalationType('ICMR')}
            style={styles.optionButton}
          />
          <AppButton
            title="Medical Team"
            variant={escalationType === 'MEDICAL_TEAM' ? 'primary' : 'outline'}
            onPress={() => setEscalationType('MEDICAL_TEAM')}
            style={styles.optionButton}
          />
        </View>

        {escalationType === 'SUPERVISOR' && (
          <View style={styles.infoBox}>
            <AppText preset="caption" color={colors.text.secondary}>
              Escalate to checkpoint supervisor for immediate intervention
            </AppText>
          </View>
        )}

        {escalationType === 'ICMR' && (
          <View style={styles.infoBox}>
            <AppText preset="caption" color={colors.text.secondary}>
              Escalate to Indian Council of Medical Research for reportable diseases
            </AppText>
          </View>
        )}

        {escalationType === 'MEDICAL_TEAM' && (
          <View style={styles.infoBox}>
            <AppText preset="caption" color={colors.text.secondary}>
              Escalate to on-site medical team for clinical assessment
            </AppText>
          </View>
        )}
      </AppCard>

      {/* Urgency Level */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Urgency Level *
        </AppText>

        <View style={styles.urgencyButtons}>
          <AppButton
            title="Low"
            variant={urgencyLevel === 'LOW' ? 'secondary' : 'outline'}
            onPress={() => setUrgencyLevel('LOW')}
            style={styles.urgencyButton}
          />
          <AppButton
            title="Medium"
            variant={urgencyLevel === 'MEDIUM' ? 'secondary' : 'outline'}
            onPress={() => setUrgencyLevel('MEDIUM')}
            style={styles.urgencyButton}
          />
          <AppButton
            title="High"
            variant={urgencyLevel === 'HIGH' ? 'danger' : 'outline'}
            onPress={() => setUrgencyLevel('HIGH')}
            style={styles.urgencyButton}
          />
        </View>
      </AppCard>

      {/* Description */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Case Description *
        </AppText>

        <AppInput
          label="Detailed Description"
          placeholder="Describe the situation, symptoms, and reason for escalation..."
          value={description}
          onChangeText={setDescription}
          multiline
          numberOfLines={6}
          containerStyle={styles.textAreaContainer}
        />

        <AppText preset="caption" color={colors.text.disabled}>
          Include relevant symptoms, vitals, test results, and any immediate concerns
        </AppText>
      </AppCard>

      {/* Contact Information */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Contact Information
        </AppText>

        <AppInput
          label="Emergency Contact (Optional)"
          placeholder="Phone number or email of next escalation point"
          value={contactDetails}
          onChangeText={setContactDetails}
        />
      </AppCard>

      {/* Case Information Summary */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Case Summary
        </AppText>

        <View style={styles.summaryRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Traveler ID:
          </AppText>
          <AppText preset="body">#{traveler_id}</AppText>
        </View>

        <View style={styles.summaryRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Health Record:
          </AppText>
          <AppText preset="body">#{health_record_id}</AppText>
        </View>

        <View style={styles.summaryRow}>
          <AppText preset="label" color={colors.text.secondary}>
            Timestamp:
          </AppText>
          <AppText preset="body">{new Date().toLocaleString()}</AppText>
        </View>
      </AppCard>

      {/* Actions */}
      <View style={styles.actions}>
        <AppButton
          title="Escalate Case"
          variant="danger"
          onPress={handleEscalate}
          loading={isSubmitting}
          fullWidth
        />
        <AppButton
          title="Cancel"
          variant="outline"
          onPress={() => navigation.goBack()}
          disabled={isSubmitting}
          fullWidth
        />
      </View>

      {/* Legal Disclaimer */}
      <AppCard style={styles.disclaimerCard}>
        <AppText preset="caption" color={colors.text.disabled} style={styles.disclaimerText}>
          By escalating this case, you confirm that all information provided is accurate to the
          best of your knowledge and that the case requires immediate attention per health
          protocols.
        </AppText>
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
  warningCard: {
    backgroundColor: colors.dangerBg,
    borderWidth: 2,
    borderColor: colors.danger,
    marginBottom: spacing.base,
  },
  warningTitle: {
    marginBottom: spacing.sm,
  },
  card: {
    marginBottom: spacing.base,
  },
  sectionTitle: {
    marginBottom: spacing.base,
  },
  optionsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.sm,
  },
  optionButton: {
    flex: 1,
    minWidth: '45%',
  },
  infoBox: {
    marginTop: spacing.base,
    padding: spacing.base,
    backgroundColor: colors.bg.main,
    borderRadius: 8,
  },
  urgencyButtons: {
    flexDirection: 'row',
    gap: spacing.sm,
  },
  urgencyButton: {
    flex: 1,
  },
  textAreaContainer: {
    marginBottom: spacing.sm,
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
    marginBottom: spacing.base,
  },
  disclaimerCard: {
    backgroundColor: colors.bg.surface,
  },
  disclaimerText: {
    textAlign: 'center',
    lineHeight: 18,
    fontStyle: 'italic',
  },
});

export default CaseEscalationScreen;
