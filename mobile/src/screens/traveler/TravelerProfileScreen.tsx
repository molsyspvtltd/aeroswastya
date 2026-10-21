/**
 * Traveler Profile Screen
 * User profile settings and account management
 */

import React, { useState } from 'react';
import { View, ScrollView, StyleSheet, Alert } from 'react-native';
import { AppText, AppCard, AppButton, AppInput } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { updateProfile, logout } from '../../store/authSlice';
import { TravelerTabScreenProps } from '../../navigation/types';

type Props = TravelerTabScreenProps<'TravelerProfile'>;

const TravelerProfileScreen: React.FC<Props> = ({ navigation }) => {
  const dispatch = useAppDispatch();
  const { user, isLoading } = useAppSelector((state) => state.auth);

  const [isEditing, setIsEditing] = useState(false);
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [passportNumber, setPassportNumber] = useState(user?.passport_number || '');
  const [nationality, setNationality] = useState(user?.nationality || '');

  const handleSave = async () => {
    try {
      await dispatch(
        updateProfile({
          full_name: fullName,
          email: email || undefined,
          passport_number: passportNumber || undefined,
          nationality: nationality || undefined,
        })
      ).unwrap();

      Alert.alert('Success', 'Profile updated successfully!');
      setIsEditing(false);
    } catch (error: any) {
      Alert.alert('Error', error || 'Failed to update profile.');
    }
  };

  const handleCancel = () => {
    setFullName(user?.full_name || '');
    setEmail(user?.email || '');
    setPassportNumber(user?.passport_number || '');
    setNationality(user?.nationality || '');
    setIsEditing(false);
  };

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
            {user?.full_name?.charAt(0).toUpperCase() || 'T'}
          </AppText>
        </View>
        <AppText preset="h2" style={styles.userName}>
          {user?.full_name}
        </AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Traveler
        </AppText>
      </View>

      {/* Account Information */}
      <AppCard style={styles.card}>
        <View style={styles.cardHeader}>
          <AppText preset="h3">Account Information</AppText>
          {!isEditing && (
            <AppButton
              title="Edit"
              variant="outline"
              onPress={() => setIsEditing(true)}
              style={styles.editButton}
            />
          )}
        </View>

        {isEditing ? (
          <View style={styles.form}>
            <AppInput
              label="Full Name"
              value={fullName}
              onChangeText={setFullName}
              placeholder="Enter your full name"
            />
            <AppInput
              label="Email (Optional)"
              value={email}
              onChangeText={setEmail}
              placeholder="Enter your email"
              keyboardType="email-address"
              autoCapitalize="none"
            />
            <AppInput
              label="Passport Number (Optional)"
              value={passportNumber}
              onChangeText={setPassportNumber}
              placeholder="Enter your passport number"
              autoCapitalize="characters"
            />
            <AppInput
              label="Nationality (Optional)"
              value={nationality}
              onChangeText={setNationality}
              placeholder="Enter your nationality"
            />

            <View style={styles.buttonRow}>
              <AppButton
                title="Save"
                onPress={handleSave}
                loading={isLoading}
                style={styles.buttonHalf}
              />
              <AppButton
                title="Cancel"
                variant="outline"
                onPress={handleCancel}
                disabled={isLoading}
                style={styles.buttonHalf}
              />
            </View>
          </View>
        ) : (
          <View style={styles.infoSection}>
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
                Passport Number
              </AppText>
              <AppText preset="body">{user?.passport_number || 'Not set'}</AppText>
            </View>

            <View style={styles.infoRow}>
              <AppText preset="label" color={colors.text.secondary}>
                Nationality
              </AppText>
              <AppText preset="body">{user?.nationality || 'Not set'}</AppText>
            </View>

            <View style={styles.infoRow}>
              <AppText preset="label" color={colors.text.secondary}>
                Traveler ID
              </AppText>
              <AppText preset="body">#{user?.id}</AppText>
            </View>

            <View style={styles.infoRow}>
              <AppText preset="label" color={colors.text.secondary}>
                Account Status
              </AppText>
              <AppText preset="body" color={colors.risk.green}>
                {user?.is_active ? 'Active' : 'Inactive'}
              </AppText>
            </View>
          </View>
        )}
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

      {/* Privacy & Security */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Privacy & Security
        </AppText>

        <AppText preset="body" color={colors.text.secondary} style={styles.privacyText}>
          Your health data is encrypted end-to-end using AES-256-GCM. We never share your
          information with third parties without your explicit consent.
        </AppText>

        <View style={styles.securityBadges}>
          <View style={styles.securityBadge}>
            <AppText preset="caption" color={colors.risk.green}>
              🔒 Encrypted
            </AppText>
          </View>
          <View style={styles.securityBadge}>
            <AppText preset="caption" color={colors.risk.green}>
              ✓ HIPAA Compliant
            </AppText>
          </View>
          <View style={styles.securityBadge}>
            <AppText preset="caption" color={colors.risk.green}>
              🛡️ SOC 2 Type II
            </AppText>
          </View>
        </View>
      </AppCard>

      {/* Support */}
      <AppCard style={styles.card}>
        <AppText preset="h3" style={styles.cardTitle}>
          Support
        </AppText>

        <AppText preset="body" color={colors.text.secondary} style={styles.supportText}>
          Need help? Contact our support team 24/7.
        </AppText>

        <AppButton
          title="Contact Support"
          variant="outline"
          onPress={() => Alert.alert('Support', 'support@aerohealth.com')}
          fullWidth
        />
      </AppCard>

      {/* Danger Zone */}
      <AppCard style={[styles.card, styles.dangerCard]}>
        <AppText preset="h3" style={styles.cardTitle}>
          Account Actions
        </AppText>

        <AppButton title="Logout" variant="danger" onPress={handleLogout} fullWidth />
      </AppCard>

      {/* Footer */}
      <View style={styles.footer}>
        <AppText preset="caption" color={colors.text.disabled} style={styles.footerText}>
          AeroHealth Sentinel
        </AppText>
        <AppText preset="caption" color={colors.text.disabled}>
          Powered by AI-driven health intelligence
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
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: spacing.base,
  },
  editButton: {
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.xs,
    minHeight: 36,
  },
  form: {
    gap: spacing.sm,
  },
  buttonRow: {
    flexDirection: 'row',
    gap: spacing.sm,
    marginTop: spacing.base,
  },
  buttonHalf: {
    flex: 1,
  },
  infoSection: {
    gap: spacing.sm,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
    borderBottomWidth: 1,
    borderBottomColor: colors.border.default,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  settingRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: spacing.sm,
  },
  privacyText: {
    lineHeight: 22,
    marginBottom: spacing.base,
  },
  securityBadges: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.sm,
  },
  securityBadge: {
    backgroundColor: colors.risk.greenBg,
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.xs,
    borderRadius: 16,
  },
  supportText: {
    marginBottom: spacing.base,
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

export default TravelerProfileScreen;
