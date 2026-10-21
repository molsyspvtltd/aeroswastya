/**
 * QR Scanner Screen
 * Scan traveler's health passport QR code using Vision Camera
 */

import React, { useState, useEffect } from 'react';
import { View, StyleSheet, Alert, Linking, Platform } from 'react-native';
import { AppText, AppButton } from '../../components';
import { colors } from '../../theme/colors';
import { spacing } from '../../theme/spacing';
import { AgentTabScreenProps } from '../../navigation/types';
// import { Camera, useCameraDevice, useCodeScanner } from 'react-native-vision-camera';

type Props = AgentTabScreenProps<'QRScanner'>;

const QRScannerScreen: React.FC<Props> = ({ navigation }) => {
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [isScanning, setIsScanning] = useState(true);
  const [scannedData, setScannedData] = useState<string | null>(null);

  useEffect(() => {
    requestCameraPermission();
  }, []);

  const requestCameraPermission = async () => {
    // In real app with Vision Camera installed:
    // const permission = await Camera.requestCameraPermission();
    // setHasPermission(permission === 'granted');

    // Simulated for demo without Vision Camera
    setHasPermission(true);
  };

  const handleQRCodeScanned = (data: string) => {
    if (!isScanning) {
      // Reset scanning state to allow re-scan
      setIsScanning(true);
      return;
    }

    setIsScanning(false);
    setScannedData(data);

    // Parse QR data: format is {traveler_id}|{pnr}|{checkpoint_number}
    const parts = data.split('|');
    if (parts.length >= 2) {
      const traveler_id = parseInt(parts[0]);
      const pnr = parts[1];

      Alert.alert(
        'Traveler Scanned ✓',
        `Traveler ID: ${traveler_id}\nPNR: ${pnr}\n\nProceed to health screening?`,
        [
          {
            text: 'Cancel',
            style: 'cancel',
            onPress: () => {
              setIsScanning(true);
              setScannedData(null);
            },
          },
          {
            text: 'Start Screening',
            onPress: () => {
              // Navigate to health entry form with traveler data
              navigation.navigate('HealthEntry', { traveler_id, pnr });
              // Reset state after navigation
              setTimeout(() => {
                setIsScanning(true);
                setScannedData(null);
              }, 500);
            },
          },
        ],
        { cancelable: false }
      );
    } else {
      Alert.alert('Invalid QR Code', 'Please scan a valid health passport QR code.');
      setIsScanning(true);
      setScannedData(null);
    }
  };

  const handleManualEntry = () => {
    // For demo: Use sample data directly
    // In production, this would open a form to enter traveler_id and PNR
    Alert.alert(
      'Manual Entry',
      'Using sample traveler data for demo.\n\nTraveler ID: 1247\nPNR: AI302',
      [
        {
          text: 'Cancel',
          style: 'cancel',
        },
        {
          text: 'Continue',
          onPress: () => handleQRCodeScanned('1247|AI302|2'),
        },
      ]
    );
  };

  const openSettings = () => {
    Linking.openSettings();
  };

  // Camera permission denied
  if (hasPermission === false) {
    return (
      <View style={styles.container}>
        <View style={styles.errorContainer}>
          <AppText preset="h2" style={styles.errorTitle}>
            Camera Permission Required
          </AppText>
          <AppText preset="body" color={colors.text.secondary} style={styles.errorText}>
            AeroHealth Sentinel needs camera access to scan traveler QR codes.
          </AppText>
          <AppButton title="Open Settings" onPress={openSettings} fullWidth />
          <AppButton
            title="Manual Entry"
            variant="outline"
            onPress={handleManualEntry}
            fullWidth
            style={styles.manualButton}
          />
        </View>
      </View>
    );
  }

  // Camera permission loading
  if (hasPermission === null) {
    return (
      <View style={styles.container}>
        <View style={styles.loadingContainer}>
          <AppText preset="h3">Requesting camera permission...</AppText>
        </View>
      </View>
    );
  }

  // Real implementation would use Vision Camera here:
  /*
  const device = useCameraDevice('back');
  const codeScanner = useCodeScanner({
    codeTypes: ['qr'],
    onCodeScanned: (codes) => {
      if (codes.length > 0 && codes[0].value) {
        handleQRCodeScanned(codes[0].value);
      }
    },
  });

  if (!device) {
    return (
      <View style={styles.container}>
        <AppText preset="h3">Camera not available</AppText>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Camera
        style={StyleSheet.absoluteFill}
        device={device}
        isActive={isScanning}
        codeScanner={codeScanner}
      />
      <View style={styles.overlay}>
        <View style={styles.scanArea}>
          <View style={[styles.corner, styles.topLeft]} />
          <View style={[styles.corner, styles.topRight]} />
          <View style={[styles.corner, styles.bottomLeft]} />
          <View style={[styles.corner, styles.bottomRight]} />
        </View>
        <AppText preset="h3" style={styles.instructionText}>
          Scan Traveler QR Code
        </AppText>
      </View>
    </View>
  );
  */

  // DEMO VERSION - Simulated scanner without Vision Camera
  return (
    <View style={styles.container}>
      {/* Simulated Camera View */}
      <View style={styles.simulatedCamera}>
        <AppText preset="h1" color={colors.text.disabled}>
          📷
        </AppText>
        <AppText preset="body" color={colors.text.disabled} style={styles.cameraText}>
          Camera View
        </AppText>
        <AppText preset="caption" color={colors.text.disabled}>
          (Vision Camera integration ready)
        </AppText>
      </View>

      {/* Scan Overlay */}
      <View style={styles.overlay}>
        <View style={styles.scanArea}>
          <View style={[styles.corner, styles.topLeft]} />
          <View style={[styles.corner, styles.topRight]} />
          <View style={[styles.corner, styles.bottomLeft]} />
          <View style={[styles.corner, styles.bottomRight]} />
        </View>

        <AppText preset="h3" style={styles.instructionText}>
          Align QR code within frame
        </AppText>

        {scannedData && (
          <View style={styles.scannedDataBox}>
            <AppText preset="caption" color={colors.risk.green}>
              ✓ Scanned: {scannedData}
            </AppText>
          </View>
        )}
      </View>

      {/* Bottom Actions */}
      <View style={styles.bottomActions}>
        <AppButton
          title="Simulate Scan"
          onPress={() => handleQRCodeScanned('1247|AI302|2')}
          fullWidth
        />
        <AppButton
          title="Manual Entry"
          variant="outline"
          onPress={handleManualEntry}
          fullWidth
        />
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.bg.main,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: spacing['2xl'],
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    padding: spacing['2xl'],
  },
  errorTitle: {
    marginBottom: spacing.base,
    textAlign: 'center',
  },
  errorText: {
    textAlign: 'center',
    marginBottom: spacing['2xl'],
    lineHeight: 22,
  },
  manualButton: {
    marginTop: spacing.base,
  },
  simulatedCamera: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#000000',
  },
  cameraText: {
    marginTop: spacing.base,
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: 'center',
    alignItems: 'center',
  },
  scanArea: {
    width: 250,
    height: 250,
    position: 'relative',
    marginBottom: spacing['3xl'],
  },
  corner: {
    position: 'absolute',
    width: 40,
    height: 40,
    borderColor: colors.sky.blue,
  },
  topLeft: {
    top: 0,
    left: 0,
    borderTopWidth: 4,
    borderLeftWidth: 4,
  },
  topRight: {
    top: 0,
    right: 0,
    borderTopWidth: 4,
    borderRightWidth: 4,
  },
  bottomLeft: {
    bottom: 0,
    left: 0,
    borderBottomWidth: 4,
    borderLeftWidth: 4,
  },
  bottomRight: {
    bottom: 0,
    right: 0,
    borderBottomWidth: 4,
    borderRightWidth: 4,
  },
  instructionText: {
    textAlign: 'center',
    backgroundColor: colors.bg.surface,
    paddingVertical: spacing.base,
    paddingHorizontal: spacing.lg,
    borderRadius: 8,
  },
  scannedDataBox: {
    marginTop: spacing.lg,
    backgroundColor: colors.risk.greenBg,
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.base,
    borderRadius: 8,
  },
  bottomActions: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    padding: spacing['2xl'],
    backgroundColor: 'rgba(7, 26, 43, 0.9)',
    gap: spacing.base,
  },
});

export default QRScannerScreen;
