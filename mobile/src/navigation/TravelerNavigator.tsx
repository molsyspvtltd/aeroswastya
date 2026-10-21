/**
 * Traveler Navigator
 * Bottom tab navigator for traveler role
 */

import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { TravelerTabParamList } from './types';
import { colors } from '../theme/colors';

// Real screens
import TravelerHomeScreen from '../screens/traveler/TravelerHomeScreen';
import HealthPassportScreen from '../screens/traveler/HealthPassportScreen';
import JourneyTimelineScreen from '../screens/traveler/JourneyTimelineScreen';
import WearableSyncScreen from '../screens/traveler/WearableSyncScreen';
import TravelerProfileScreen from '../screens/traveler/TravelerProfileScreen';

const Tab = createBottomTabNavigator<TravelerTabParamList>();

export const TravelerNavigator: React.FC = () => {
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
        name="TravelerHome"
        component={TravelerHomeScreen}
        options={{ title: 'Home', tabBarLabel: 'Home' }}
      />
      <Tab.Screen
        name="HealthPassport"
        component={HealthPassportScreen}
        options={{ title: 'Passport', tabBarLabel: 'Passport' }}
      />
      <Tab.Screen
        name="Journey"
        component={JourneyTimelineScreen}
        options={{ title: 'Journey', tabBarLabel: 'Journey' }}
      />
      <Tab.Screen
        name="Wearable"
        component={WearableSyncScreen}
        options={{ title: 'Wearable', tabBarLabel: 'Wearable' }}
      />
      <Tab.Screen
        name="TravelerProfile"
        component={TravelerProfileScreen}
        options={{ title: 'Profile', tabBarLabel: 'Profile' }}
      />
    </Tab.Navigator>
  );
};
