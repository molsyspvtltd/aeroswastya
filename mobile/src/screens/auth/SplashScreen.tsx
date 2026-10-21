/**
 * Splash Screen
 * Initial loading screen - checks for existing session
 */

import React, { useEffect } from 'react';
import { View, ActivityIndicator, StyleSheet } from 'react-native';
import { AppText } from '../../components/AppText';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppDispatch, useAppSelector } from '../../hooks/useRedux';
import { restoreSession } from '../../store/authSlice';
import { AuthStackScreenProps } from '../../navigation/types';

type Props = AuthStackScreenProps<'Splash'>;

const SplashScreen: React.FC<Props> = ({ navigation }) => {
  const dispatch = useAppDispatch();
  const { isAuthenticated, isLoading } = useAppSelector((state) => state.auth);

  useEffect(() => {
    // Attempt to restore session from storage
    dispatch(restoreSession());
  }, [dispatch]);

  useEffect(() => {
    if (!isLoading) {
      // Session check complete
      if (isAuthenticated) {
        // User is logged in - navigate to main app (handled by RootNavigator)
        // The RootNavigator will handle role-based routing
      } else {
        // No session - navigate to role selection
        navigation.replace('RoleSelection');
      }
    }
  }, [isAuthenticated, isLoading, navigation]);

  return (
    <View style={styles.container}>
      <AppText preset="h1" style={styles.title}>
        AeroHealth
      </AppText>
      <AppText preset="h3" color={colors.sky.blue} style={styles.subtitle}>
        Sentinel
      </AppText>

      <ActivityIndicator
        size="large"
        color={colors.sky.blue}
        style={styles.loader}
      />

      <AppText preset="caption" color={colors.text.secondary} style={styles.footer}>
        Powered by AI-driven health intelligence
      </AppText>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.bg.main,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: spacing['2xl'],
  },
  title: {
    marginBottom: spacing.xs,
  },
  subtitle: {
    marginBottom: spacing['4xl'],
  },
  loader: {
    marginTop: spacing['3xl'],
  },
  footer: {
    position: 'absolute',
    bottom: spacing['3xl'],
    textAlign: 'center',
  },
});

export default SplashScreen;
