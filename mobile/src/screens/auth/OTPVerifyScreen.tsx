/**
 * OTP Verify Screen
 * Verify 6-digit OTP sent to phone
 */

import React, { useState } from 'react';
import { View, StyleSheet, Alert, KeyboardAvoidingView, Platform } from 'react-native';
import { AppText } from '../../components/AppText';
import { AppInput } from '../../components/AppInput';
import { AppButton } from '../../components/AppButton';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { verifyOTP, sendOTP } from '../../store/authSlice';
import { validateOTP } from '../../utils/validation';
import { AuthStackScreenProps } from '../../navigation/types';

type Props = AuthStackScreenProps<'OTPVerify'>;

const OTPVerifyScreen: React.FC<Props> = ({ route }) => {
  const { phone, role } = route.params;
  const dispatch = useAppDispatch();
  const { isLoading, error } = useAppSelector((state) => state.auth);

  const [otp, setOTP] = useState('');
  const [otpError, setOTPError] = useState('');
  const [resending, setResending] = useState(false);

  const handleVerifyOTP = async () => {
    // Validate OTP
    const validation = validateOTP(otp);
    if (!validation.valid) {
      setOTPError(validation.error || '');
      return;
    }

    setOTPError('');

    // Verify OTP (also handles registration for new users)
    try {
      await dispatch(verifyOTP({
        phone,
        otp,
        role,
        full_name: 'AeroHealth User'  // Default name - can add input field later
      })).unwrap();
      // Navigation handled by RootNavigator based on auth state
    } catch (err: any) {
      Alert.alert('Verification Failed', err || 'Invalid OTP. Please try again.');
    }
  };

  const handleResendOTP = async () => {
    setResending(true);
    try {
      await dispatch(sendOTP(phone)).unwrap();
      Alert.alert('OTP Sent', 'A new OTP has been sent to your phone.');
    } catch (err: any) {
      Alert.alert('Error', err || 'Failed to resend OTP.');
    } finally {
      setResending(false);
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <View style={styles.content}>
        <AppText preset="h2" style={styles.title}>
          Verify OTP
        </AppText>
        <AppText preset="body" color={colors.text.secondary} style={styles.subtitle}>
          Enter the 6-digit code sent to
        </AppText>
        <AppText preset="bodyLarge" color={colors.sky.blue} style={styles.phone}>
          {phone}
        </AppText>

        <View style={styles.form}>
          <AppInput
            label="OTP Code"
            placeholder="000000"
            keyboardType="number-pad"
            maxLength={6}
            value={otp}
            onChangeText={(text) => {
              setOTP(text);
              setOTPError('');
            }}
            error={otpError || (error as string)}
            autoFocus
          />
        </View>

        <AppButton
          title="Verify & Login"
          onPress={handleVerifyOTP}
          loading={isLoading}
          fullWidth
        />

        <View style={styles.resendContainer}>
          <AppText preset="bodySmall" color={colors.text.secondary}>
            Didn't receive the code?
          </AppText>
          <AppButton
            title="Resend OTP"
            variant="outline"
            onPress={handleResendOTP}
            loading={resending}
            fullWidth
            style={styles.resendButton}
          />
        </View>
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
    marginBottom: spacing.xs,
  },
  phone: {
    marginBottom: spacing['3xl'],
  },
  form: {
    marginBottom: spacing['2xl'],
  },
  resendContainer: {
    marginTop: spacing['2xl'],
    alignItems: 'center',
  },
  resendButton: {
    marginTop: spacing.base,
  },
});

export default OTPVerifyScreen;
