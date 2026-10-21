/**
 * Phone Input Screen
 * Enter phone number to receive OTP
 */

import React, { useState } from 'react';
import { View, StyleSheet, Alert, KeyboardAvoidingView, Platform } from 'react-native';
import { AppText } from '../../components/AppText';
import { AppInput } from '../../components/AppInput';
import { AppButton } from '../../components/AppButton';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { sendOTP, setSelectedRole } from '../../store/authSlice';
import { validatePhone } from '../../utils/validation';
import { AuthStackScreenProps } from '../../navigation/types';

type Props = AuthStackScreenProps<'PhoneInput'>;

const PhoneInputScreen: React.FC<Props> = ({ route, navigation }) => {
  const { role } = route.params;
  const dispatch = useAppDispatch();
  const { isLoading, error } = useAppSelector((state) => state.auth);

  const [phone, setPhone] = useState('');
  const [phoneError, setPhoneError] = useState('');

  const handleSendOTP = async () => {
    // Validate phone
    const validation = validatePhone(phone);
    if (!validation.valid) {
      setPhoneError(validation.error || '');
      return;
    }

    setPhoneError('');

    // Save selected role
    dispatch(setSelectedRole(role));

    // Send OTP
    try {
      await dispatch(sendOTP(phone)).unwrap();

      // Navigate to OTP verification
      navigation.navigate('OTPVerify', { phone, role });
    } catch (err: any) {
      Alert.alert('Error', err || 'Failed to send OTP. Please try again.');
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.content}>
        <AppText preset="h2" style={styles.title}>
          Enter Phone Number
        </AppText>
        <AppText preset="body" color={colors.text.secondary} style={styles.subtitle}>
          We'll send you a 6-digit OTP to verify your identity
        </AppText>

        <View style={styles.form}>
          <AppInput
            label="Phone Number"
            placeholder="+1234567890"
            keyboardType="phone-pad"
            value={phone}
            onChangeText={(text) => {
              setPhone(text);
              setPhoneError('');
            }}
            error={phoneError || (error as string)}
            autoFocus
          />

          <AppText preset="caption" color={colors.text.disabled} style={styles.hint}>
            Role: {role === 'TRAVELER' ? 'Traveler ✈️' : 'Agent 🏥'}
          </AppText>
        </View>

        <AppButton
          title="Send OTP"
          onPress={handleSendOTP}
          loading={isLoading}
          fullWidth
        />

        <AppButton
          title="Back"
          variant="outline"
          onPress={() => navigation.goBack()}
          fullWidth
          style={styles.backButton}
        />
      </View>
    </KeyboardAvoidingView>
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
    marginBottom: spacing.sm,
  },
  subtitle: {
    marginBottom: spacing['3xl'],
  },
  form: {
    marginBottom: spacing['2xl'],
  },
  hint: {
    marginTop: spacing.sm,
  },
  backButton: {
    marginTop: spacing.base,
  },
});

export default PhoneInputScreen;
