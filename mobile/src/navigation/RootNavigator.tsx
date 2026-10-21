/**
 * Root Navigator
 * Top-level navigator - handles auth state and role-based routing
 */

import React from 'react';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { NavigationContainer } from '@react-navigation/native';
import { RootStackParamList } from './types';
import { useAppSelector } from '../hooks/useRedux';
import { UserRole } from '../types';

// Navigators
import { AuthNavigator } from './AuthNavigator';
import { TravelerNavigator } from './TravelerNavigator';
import { AgentNavigator } from './AgentNavigator';

// Modal screens
import { View, StyleSheet } from 'react-native';
import { AppText, OfflineBanner } from '../components';
import { colors } from '../theme/colors';
import RiskDisplayScreen from '../screens/agent/RiskDisplayScreen';
import CaseEscalationScreen from '../screens/agent/CaseEscalationScreen';

const NotificationsScreen = () => (
  <View style={styles.placeholder}>
    <AppText preset="h2">Notifications</AppText>
    <AppText preset="body" color={colors.text.secondary}>
      Coming in Phase 5
    </AppText>
  </View>
);

const Stack = createNativeStackNavigator<RootStackParamList>();

export const RootNavigator: React.FC = () => {
  const { isAuthenticated, user } = useAppSelector((state) => state.auth);

  return (
    <>
      <NavigationContainer>
        <Stack.Navigator
          screenOptions={{
            headerShown: false,
            contentStyle: { backgroundColor: colors.bg.main },
          }}
        >
        {!isAuthenticated ? (
          // Not authenticated - show auth flow
          <Stack.Screen name="Auth" component={AuthNavigator} />
        ) : (
          // Authenticated - show main app based on role
          <>
            {user?.role === UserRole.TRAVELER ? (
              <Stack.Screen name="TravelerMain" component={TravelerNavigator} />
            ) : (
              <Stack.Screen name="AgentMain" component={AgentNavigator} />
            )}

            {/* Modal screens available to both roles */}
            <Stack.Group screenOptions={{ presentation: 'modal', headerShown: true }}>
              <Stack.Screen
                name="RiskDisplay"
                component={RiskDisplayScreen}
                options={{ title: 'Risk Assessment' }}
              />
              <Stack.Screen
                name="CaseEscalation"
                component={CaseEscalationScreen}
                options={{ title: 'Escalate Case' }}
              />
              <Stack.Screen
                name="Notifications"
                component={NotificationsScreen}
                options={{ title: 'Notifications' }}
              />
            </Stack.Group>
          </>
        )}
      </Stack.Navigator>
      </NavigationContainer>

      {/* Offline Banner */}
      <OfflineBanner />
    </>
  );
};

const styles = StyleSheet.create({
  placeholder: {
    flex: 1,
    backgroundColor: colors.bg.main,
    justifyContent: 'center',
    alignItems: 'center',
  },
});
