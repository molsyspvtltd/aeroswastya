/**
 * Wearable Sync Screen
 * Simulated wearable device data sync and vitals history
 */

import React, { useState, useEffect } from 'react';
import { View, ScrollView, StyleSheet, Alert } from 'react-native';
import { AppText, AppCard, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { useAppSelector } from '../../hooks/useRedux';

interface WearableReading {
  timestamp: Date;
  heart_rate: number;
  temperature: number;
  spo2: number;
  steps: number;
}

const WearableSyncScreen: React.FC = () => {
  const { user } = useAppSelector((state) => state.auth);
  const [isSyncing, setIsSyncing] = useState(false);
  const [lastSync, setLastSync] = useState<Date | null>(null);
  const [readings, setReadings] = useState<WearableReading[]>([]);

  // Simulated device connection
  const [isConnected, setIsConnected] = useState(false);
  const [deviceName] = useState('Apple Watch Series 8');

  useEffect(() => {
    // Load cached readings from local storage
    loadCachedReadings();
  }, []);

  const loadCachedReadings = () => {
    // In real app, load from MMKV storage
    // Simulated data for demo
    const mockReadings: WearableReading[] = Array.from({ length: 5 }, (_, i) => ({
      timestamp: new Date(Date.now() - i * 3600000), // Last 5 hours
      heart_rate: 70 + Math.floor(Math.random() * 20),
      temperature: 36.5 + Math.random() * 0.7,
      spo2: 96 + Math.floor(Math.random() * 3),
      steps: Math.floor(Math.random() * 3000),
    }));
    setReadings(mockReadings);
  };

  const handleConnectDevice = async () => {
    setIsSyncing(true);
    // Simulate Bluetooth connection
    await new Promise((resolve) => setTimeout(resolve, 1500));
    setIsConnected(true);
    setIsSyncing(false);
    Alert.alert('Device Connected', `${deviceName} is now connected.`);
  };

  const handleDisconnectDevice = () => {
    setIsConnected(false);
    Alert.alert('Device Disconnected', `${deviceName} has been disconnected.`);
  };

  const handleSyncData = async () => {
    if (!isConnected) {
      Alert.alert('No Device', 'Please connect a wearable device first.');
      return;
    }

    setIsSyncing(true);

    // Simulate data sync
    await new Promise((resolve) => setTimeout(resolve, 2000));

    // Add new reading
    const newReading: WearableReading = {
      timestamp: new Date(),
      heart_rate: 72 + Math.floor(Math.random() * 15),
      temperature: 36.6 + Math.random() * 0.5,
      spo2: 97 + Math.floor(Math.random() * 2),
      steps: Math.floor(Math.random() * 1000),
    };

    setReadings([newReading, ...readings]);
    setLastSync(new Date());
    setIsSyncing(false);

    Alert.alert('Sync Complete', 'Your vitals have been updated successfully.');
  };

  const getHeartRateColor = (hr: number) => {
    if (hr < 60) return colors.sky.blue;
    if (hr >= 60 && hr <= 100) return colors.risk.green;
    if (hr > 100 && hr <= 120) return colors.risk.amber;
    return colors.risk.red;
  };

  const getSpO2Color = (spo2: number) => {
    if (spo2 >= 95) return colors.risk.green;
    if (spo2 >= 90) return colors.risk.amber;
    return colors.risk.red;
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header */}
      <View style={styles.header}>
        <AppText preset="h2">Wearable Sync</AppText>
        <AppText preset="body" color={colors.text.secondary}>
          Connect your device to track continuous vitals
        </AppText>
      </View>

      {/* Device Status Card */}
      <AppCard variant="elevated" style={styles.card}>
        <View style={styles.deviceHeader}>
          <View>
            <AppText preset="h4">Device Status</AppText>
            <AppText preset="body" color={colors.text.secondary}>
              {deviceName}
            </AppText>
          </View>
          <View
            style={[
              styles.statusBadge,
              { backgroundColor: isConnected ? colors.risk.greenBg : colors.bg.main },
            ]}
          >
            <AppText preset="label" color={isConnected ? colors.risk.green : colors.text.disabled}>
              {isConnected ? 'Connected' : 'Disconnected'}
            </AppText>
          </View>
        </View>

        {lastSync && (
          <AppText preset="caption" color={colors.text.disabled} style={styles.lastSync}>
            Last synced: {lastSync.toLocaleTimeString()}
          </AppText>
        )}

        <View style={styles.buttonRow}>
          {!isConnected ? (
            <AppButton
              title="Connect Device"
              onPress={handleConnectDevice}
              loading={isSyncing}
              fullWidth
            />
          ) : (
            <>
              <AppButton
                title="Sync Now"
                onPress={handleSyncData}
                loading={isSyncing}
                style={styles.buttonHalf}
              />
              <AppButton
                title="Disconnect"
                variant="outline"
                onPress={handleDisconnectDevice}
                disabled={isSyncing}
                style={styles.buttonHalf}
              />
            </>
          )}
        </View>
      </AppCard>

      {/* Latest Reading */}
      {readings.length > 0 && (
        <AppCard style={styles.card}>
          <AppText preset="h3" style={styles.cardTitle}>
            Latest Reading
          </AppText>

          <View style={styles.vitalsGrid}>
            <View style={styles.vitalCard}>
              <AppText preset="caption" color={colors.text.secondary}>
                Heart Rate
              </AppText>
              <AppText preset="h2" color={getHeartRateColor(readings[0].heart_rate)}>
                {readings[0].heart_rate}
              </AppText>
              <AppText preset="caption" color={colors.text.disabled}>
                bpm
              </AppText>
            </View>

            <View style={styles.vitalCard}>
              <AppText preset="caption" color={colors.text.secondary}>
                Temperature
              </AppText>
              <AppText preset="h2" color={colors.sky.blue}>
                {readings[0].temperature.toFixed(1)}°C
              </AppText>
            </View>

            <View style={styles.vitalCard}>
              <AppText preset="caption" color={colors.text.secondary}>
                SpO2
              </AppText>
              <AppText preset="h2" color={getSpO2Color(readings[0].spo2)}>
                {readings[0].spo2}%
              </AppText>
            </View>

            <View style={styles.vitalCard}>
              <AppText preset="caption" color={colors.text.secondary}>
                Steps
              </AppText>
              <AppText preset="h2" color={colors.sky.blue}>
                {readings[0].steps.toLocaleString()}
              </AppText>
            </View>
          </View>

          <AppText preset="caption" color={colors.text.disabled} style={styles.timestamp}>
            {readings[0].timestamp.toLocaleString()}
          </AppText>
        </AppCard>
      )}

      {/* Reading History */}
      <AppText preset="h3" style={styles.historyTitle}>
        Recent Readings
      </AppText>

      {readings.length > 0 ? (
        readings.slice(0, 10).map((reading, index) => (
          <AppCard key={index} style={styles.historyCard}>
            <View style={styles.historyHeader}>
              <AppText preset="label">
                {reading.timestamp.toLocaleDateString()} at{' '}
                {reading.timestamp.toLocaleTimeString([], {
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </AppText>
            </View>

            <View style={styles.historyStats}>
              <View style={styles.historyStat}>
                <AppText preset="caption" color={colors.text.secondary}>
                  HR
                </AppText>
                <AppText preset="body" color={getHeartRateColor(reading.heart_rate)}>
                  {reading.heart_rate}
                </AppText>
              </View>

              <View style={styles.historyStat}>
                <AppText preset="caption" color={colors.text.secondary}>
                  Temp
                </AppText>
                <AppText preset="body">{reading.temperature.toFixed(1)}°C</AppText>
              </View>

              <View style={styles.historyStat}>
                <AppText preset="caption" color={colors.text.secondary}>
                  SpO2
                </AppText>
                <AppText preset="body" color={getSpO2Color(reading.spo2)}>
                  {reading.spo2}%
                </AppText>
              </View>

              <View style={styles.historyStat}>
                <AppText preset="caption" color={colors.text.secondary}>
                  Steps
                </AppText>
                <AppText preset="body">{reading.steps}</AppText>
              </View>
            </View>
          </AppCard>
        ))
      ) : (
        <AppCard style={styles.emptyCard}>
          <AppText preset="body" color={colors.text.secondary}>
            No readings yet. Connect your device and sync to see your vitals.
          </AppText>
        </AppCard>
      )}

      {/* Info Card */}
      <AppCard style={styles.card}>
        <AppText preset="h4" style={styles.cardTitle}>
          Supported Devices
        </AppText>
        <AppText preset="body" color={colors.text.secondary} style={styles.infoText}>
          • Apple Watch (Series 4 and later){'\n'}
          • Fitbit Sense / Versa{'\n'}
          • Samsung Galaxy Watch{'\n'}
          • Garmin Forerunner{'\n'}
          • Polar H10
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
  card: {
    marginBottom: spacing.base,
  },
  cardTitle: {
    marginBottom: spacing.base,
  },
  deviceHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: spacing.base,
  },
  statusBadge: {
    paddingHorizontal: spacing.base,
    paddingVertical: spacing.xs,
    borderRadius: 16,
  },
  lastSync: {
    marginBottom: spacing.base,
  },
  buttonRow: {
    flexDirection: 'row',
    gap: spacing.sm,
  },
  buttonHalf: {
    flex: 1,
  },
  vitalsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: spacing.md,
    marginBottom: spacing.base,
  },
  vitalCard: {
    flex: 1,
    minWidth: '45%',
    backgroundColor: colors.bg.main,
    padding: spacing.base,
    borderRadius: 12,
    alignItems: 'center',
  },
  timestamp: {
    marginTop: spacing.sm,
    textAlign: 'center',
  },
  historyTitle: {
    marginTop: spacing.base,
    marginBottom: spacing.base,
  },
  historyCard: {
    marginBottom: spacing.sm,
  },
  historyHeader: {
    marginBottom: spacing.sm,
  },
  historyStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  historyStat: {
    alignItems: 'center',
  },
  emptyCard: {
    padding: spacing['2xl'],
    alignItems: 'center',
  },
  infoText: {
    lineHeight: 24,
  },
});

export default WearableSyncScreen;
