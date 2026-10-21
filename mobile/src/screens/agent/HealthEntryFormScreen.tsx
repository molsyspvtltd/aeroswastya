/**
 * Health Entry Form Screen
 * MOST COMPLEX SCREEN - Comprehensive health screening form
 */

import React, { useState } from 'react';
import { View, ScrollView, StyleSheet, Alert, Switch } from 'react-native';
import { AppText, AppCard, AppInput, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch } from '../../hooks/useRedux';
import { submitCheckpoint } from '../../store/checkpointSlice';
import { validateTemperature } from '../../utils/validation';
import { getTemperatureInterpretation } from '../../utils/validation';
import { AgentTabScreenProps } from '../../navigation/types';
import { Symptoms, CheckpointSubmitRequest } from '../../types';

type Props = AgentTabScreenProps<'HealthEntry'>;

const HealthEntryFormScreen: React.FC<Props> = ({ route, navigation }) => {
  const dispatch = useAppDispatch();

  // Handle case where screen is accessed directly from tab bar
  if (!route.params?.traveler_id || !route.params?.pnr) {
    return (
      <View style={styles.container}>
        <View style={styles.emptyStateContainer}>
          <AppText preset="h2" style={styles.emptyStateTitle}>
            No Traveler Selected
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.emptyStateText}>
            Please scan a traveler's QR code first to access the health entry form.
          </AppText>
          <AppButton
            title="Scan QR Code"
            onPress={() => navigation.navigate('QRScanner')}
            style={styles.emptyStateButton}
          />
        </View>
      </View>
    );
  }

  const { traveler_id, pnr } = route.params;

  // Form state
  const [temperature, setTemperature] = useState('');
  const [weight, setWeight] = useState('');
  const [bpSystolic, setBpSystolic] = useState('');
  const [bpDiastolic, setBpDiastolic] = useState('');
  const [heartRate, setHeartRate] = useState('');
  const [spo2, setSpo2] = useState('');
  const [swabResult, setSwabResult] = useState<'POSITIVE' | 'NEGATIVE' | 'PENDING' | ''>('');
  const [notes, setNotes] = useState('');

  // Symptoms state (checkboxes)
  const [symptoms, setSymptoms] = useState<Symptoms>({
    fever: false,
    nausea: false,
    vomiting: false,
    diarrhea: false,
    muscle_pain: false,
    joint_pain: false,
    fatigue: false,
    headache: false,
    rash: false,
    bleeding: false,
    chills: false,
    bloody_stool: false,
  });

  // UI state
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [tempError, setTempError] = useState('');
  const [checkpoint_id] = useState(1); // TODO: Get from agent's assigned checkpoint

  const toggleSymptom = (symptom: keyof Symptoms) => {
    setSymptoms((prev) => ({ ...prev, [symptom]: !prev[symptom] }));
  };

  const handleTemperatureChange = (value: string) => {
    setTemperature(value);
    setTempError('');

    const temp = parseFloat(value);
    if (!isNaN(temp)) {
      const validation = validateTemperature(temp);
      if (!validation.valid) {
        setTempError(validation.error || '');
      }
    }
  };

  const getTemperatureStatus = () => {
    const temp = parseFloat(temperature);
    if (isNaN(temp)) return null;

    const interpretation = getTemperatureInterpretation(temp);
    return {
      color: interpretation.color,
      message: interpretation.message,
      status: interpretation.status,
    };
  };

  const validateForm = (): boolean => {
    // Required fields
    if (!temperature) {
      Alert.alert('Validation Error', 'Temperature is required.');
      return false;
    }

    const temp = parseFloat(temperature);
    const validation = validateTemperature(temp);
    if (!validation.valid) {
      Alert.alert('Validation Error', validation.error || 'Invalid temperature.');
      return false;
    }

    return true;
  };

  const handleSubmit = async () => {
    if (!validateForm()) return;

    setIsSubmitting(true);

    try {
      const request: CheckpointSubmitRequest = {
        traveler_id,
        checkpoint_id,
        pnr,
        temperature: parseFloat(temperature),
        weight: weight ? parseFloat(weight) : undefined,
        blood_pressure_systolic: bpSystolic ? parseInt(bpSystolic) : undefined,
        blood_pressure_diastolic: bpDiastolic ? parseInt(bpDiastolic) : undefined,
        heart_rate: heartRate ? parseInt(heartRate) : undefined,
        oxygen_saturation: spo2 ? parseFloat(spo2) : undefined,
        symptoms,
        swab_test_result: swabResult || undefined,
        notes: notes || undefined,
      };

      const result = await dispatch(submitCheckpoint(request)).unwrap();

      // Navigate to Risk Display Screen with results
      navigation.navigate('RiskDisplay' as any, {
        health_record_id: result.health_record_id,
        checkpoint_status: result.checkpoint_status,
        risk_score: result.risk_assessment.risk_score,
        risk_level: result.risk_assessment.risk_level,
      });
    } catch (error: any) {
      // Handle error - convert to string if it's an array or object
      let errorMessage = 'Failed to submit health screening.';
      if (typeof error === 'string') {
        errorMessage = error;
      } else if (Array.isArray(error)) {
        errorMessage = error.map(e => typeof e === 'string' ? e : JSON.stringify(e)).join('\n');
      } else if (error && typeof error === 'object') {
        errorMessage = JSON.stringify(error);
      }
      Alert.alert('Submission Failed', errorMessage);
    } finally {
      setIsSubmitting(false);
    }
  };

  const tempStatus = getTemperatureStatus();

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header */}
      <View style={styles.header}>
        <AppText preset="h2">Health Screening</AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Traveler ID: {traveler_id} | PNR: {pnr}
        </AppText>
      </View>

      {/* SECTION 1: Vital Signs */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Vital Signs
        </AppText>

        {/* Temperature - REQUIRED */}
        <AppInput
          label="Temperature (°C) *"
          placeholder="36.5"
          keyboardType="decimal-pad"
          value={temperature}
          onChangeText={handleTemperatureChange}
          error={tempError}
        />

        {/* Real-time Temperature Interpretation */}
        {tempStatus && !tempError && (
          <View style={[styles.tempStatus, { backgroundColor: `${tempStatus.color}20` }]}>
            <AppText preset="label" color={tempStatus.color}>
              {tempStatus.message}
            </AppText>
          </View>
        )}

        <AppInput
          label="Weight (kg)"
          placeholder="70"
          keyboardType="decimal-pad"
          value={weight}
          onChangeText={setWeight}
        />

        <View style={styles.rowInput}>
          <AppInput
            label="Blood Pressure"
            placeholder="120"
            keyboardType="number-pad"
            value={bpSystolic}
            onChangeText={setBpSystolic}
            containerStyle={styles.halfInput}
          />
          <AppInput
            label="/"
            placeholder="80"
            keyboardType="number-pad"
            value={bpDiastolic}
            onChangeText={setBpDiastolic}
            containerStyle={styles.halfInput}
          />
        </View>

        <AppInput
          label="Heart Rate (bpm)"
          placeholder="72"
          keyboardType="number-pad"
          value={heartRate}
          onChangeText={setHeartRate}
        />

        <AppInput
          label="SpO2 (%)"
          placeholder="98"
          keyboardType="number-pad"
          value={spo2}
          onChangeText={setSpo2}
        />
      </AppCard>

      {/* SECTION 2: Symptoms */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Symptoms Checklist
        </AppText>
        <AppText preset="caption" color={colors.text.secondary} style={styles.sectionSubtitle}>
          Select all symptoms the traveler is experiencing
        </AppText>

        <View style={styles.symptomsGrid}>
          {(Object.keys(symptoms) as Array<keyof Symptoms>).map((symptom) => (
            <View key={symptom} style={styles.symptomRow}>
              <AppText preset="body" style={styles.symptomLabel}>
                {symptom.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
              </AppText>
              <Switch
                value={symptoms[symptom]}
                onValueChange={() => toggleSymptom(symptom)}
                trackColor={{ false: colors.text.disabled, true: colors.sky.blue }}
                thumbColor={symptoms[symptom] ? colors.white : colors.text.disabled}
              />
            </View>
          ))}
        </View>
      </AppCard>

      {/* SECTION 3: Lab Results */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Lab Results
        </AppText>

        <AppText preset="label" color={colors.text.secondary} style={styles.inputLabel}>
          Swab Test Result
        </AppText>
        <View style={styles.radioGroup}>
          {['NEGATIVE', 'POSITIVE', 'PENDING'].map((option) => (
            <AppButton
              key={option}
              title={option}
              variant={swabResult === option ? 'primary' : 'outline'}
              onPress={() => setSwabResult(option as any)}
              style={styles.radioButton}
            />
          ))}
        </View>

        {swabResult === 'POSITIVE' && (
          <View style={styles.warningBox}>
            <AppText preset="label" color={colors.danger}>
              ⚠️ POSITIVE swab result will trigger RED status
            </AppText>
          </View>
        )}
      </AppCard>

      {/* SECTION 4: Notes */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.sectionTitle}>
          Agent Notes
        </AppText>

        <AppInput
          label="Additional Observations"
          placeholder="Enter any additional notes or observations..."
          value={notes}
          onChangeText={setNotes}
          multiline
          numberOfLines={4}
          containerStyle={styles.textAreaContainer}
        />
      </AppCard>

      {/* Submit Button */}
      <View style={styles.submitContainer}>
        <AppButton
          title="Submit Screening"
          onPress={handleSubmit}
          loading={isSubmitting}
          fullWidth
        />
        <AppButton
          title="Cancel"
          variant="outline"
          onPress={() => navigation.goBack()}
          disabled={isSubmitting}
          fullWidth
          style={styles.cancelButton}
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
  sectionTitle: {
    marginBottom: spacing.xs,
  },
  sectionSubtitle: {
    marginBottom: spacing.base,
  },
  tempStatus: {
    padding: spacing.base,
    borderRadius: 8,
    marginBottom: spacing.base,
    alignItems: 'center',
  },
  rowInput: {
    flexDirection: 'row',
    gap: spacing.sm,
    alignItems: 'flex-end',
  },
  halfInput: {
    flex: 1,
  },
  symptomsGrid: {
    gap: spacing.sm,
  },
  symptomRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  symptomLabel: {
    flex: 1,
  },
  inputLabel: {
    marginBottom: spacing.sm,
  },
  radioGroup: {
    flexDirection: 'row',
    gap: spacing.sm,
  },
  radioButton: {
    flex: 1,
    minHeight: 44,
  },
  warningBox: {
    marginTop: spacing.base,
    padding: spacing.base,
    backgroundColor: colors.dangerBg,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: colors.danger,
  },
  textAreaContainer: {
    marginBottom: 0,
  },
  submitContainer: {
    gap: spacing.base,
    marginTop: spacing.base,
  },
  cancelButton: {
    marginTop: spacing.xs,
  },
  emptyStateContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: spacing['2xl'],
  },
  emptyStateTitle: {
    marginBottom: spacing.base,
    textAlign: 'center',
  },
  emptyStateText: {
    marginBottom: spacing['2xl'],
    textAlign: 'center',
    lineHeight: 22,
  },
  emptyStateButton: {
    minWidth: 200,
  },
});

export default HealthEntryFormScreen;
