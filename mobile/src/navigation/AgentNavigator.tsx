/**
 * Agent Navigator
 * Bottom tab navigator for agent role
 */

import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { AgentTabParamList } from './types';
import { colors } from '../theme/colors';
import { View, StyleSheet } from 'react-native';
import { AppText } from '../components/AppText';

// Real screens
import AgentDashboardScreen from '../screens/agent/AgentDashboardScreen';
import QRScannerScreen from '../screens/agent/QRScannerScreen';
import HealthEntryFormScreen from '../screens/agent/HealthEntryFormScreen';
import AgentProfileScreen from '../screens/agent/AgentProfileScreen';

// Placeholder for AgentCases (Phase 5)
const AgentCasesScreen = () => (
  <View style={styles.placeholder}>
    <AppText preset="h2">Cases</AppText>
    <AppText preset="body" color={colors.text.secondary}>
      Case management coming in Phase 5
    </AppText>
  </View>
);

const Tab = createBottomTabNavigator<AgentTabParamList>();

export const AgentNavigator: React.FC = () => {
  return (
    <Tab.Navigator
      screenOptions={{
        tabBarStyle: {
          backgroundColor: colors.bg.elevated,
          borderTopColor: colors.border.focus,
          borderTopWidth: 1,
          height: 60,
          paddingBottom: 8,
        },
        tabBarActiveTintColor: colors.sky.blue,
        tabBarInactiveTintColor: colors.text.secondary,
        headerStyle: {
          backgroundColor: colors.bg.surface,
          borderBottomColor: colors.border.default,
          borderBottomWidth: 1,
        },
        headerTintColor: colors.text.primary,
      }}
    >
      <Tab.Screen
        name="AgentDashboard"
        component={AgentDashboardScreen}
        options={{ title: 'Dashboard', tabBarLabel: 'Dashboard' }}
      />
      <Tab.Screen
        name="QRScanner"
        component={QRScannerScreen}
        options={{ title: 'Scan QR', tabBarLabel: 'Scan' }}
      />
      <Tab.Screen
        name="HealthEntry"
        component={HealthEntryFormScreen}
        options={{ title: 'Health Entry', tabBarLabel: 'Entry' }}
      />
      <Tab.Screen
        name="AgentCases"
        component={AgentCasesScreen}
        options={{ title: 'Cases', tabBarLabel: 'Cases' }}
      />
      <Tab.Screen
        name="AgentProfile"
        component={AgentProfileScreen}
        options={{ title: 'Profile', tabBarLabel: 'Profile' }}
      />
    </Tab.Navigator>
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
