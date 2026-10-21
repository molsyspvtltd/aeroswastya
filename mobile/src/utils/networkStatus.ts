/**
 * Network Status Utility
 * Detects online/offline status and provides hooks
 */

import { useEffect, useState } from 'react';
import NetInfo, { NetInfoState } from '@react-native-community/netinfo';

/**
 * Check if device is currently online
 */
export const isOnline = async (): Promise<boolean> => {
  const state = await NetInfo.fetch();
  return state.isConnected === true && state.isInternetReachable === true;
};

/**
 * Hook to monitor network status
 */
export const useNetworkStatus = () => {
  const [isConnected, setIsConnected] = useState<boolean>(true);
  const [isInternetReachable, setIsInternetReachable] = useState<boolean>(true);

  useEffect(() => {
    // Subscribe to network state updates
    const unsubscribe = NetInfo.addEventListener((state: NetInfoState) => {
      setIsConnected(state.isConnected === true);
      setIsInternetReachable(state.isInternetReachable === true);
    });

    // Fetch initial state
    NetInfo.fetch().then((state) => {
      setIsConnected(state.isConnected === true);
      setIsInternetReachable(state.isInternetReachable === true);
    });

    return () => {
      unsubscribe();
    };
  }, []);

  return {
    isConnected,
    isInternetReachable,
    isOnline: isConnected && isInternetReachable,
  };
};

/**
 * Wait for network to be available
 */
export const waitForNetwork = async (
  timeout: number = 10000
): Promise<boolean> => {
  const startTime = Date.now();

  while (Date.now() - startTime < timeout) {
    const online = await isOnline();
    if (online) {
      return true;
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }

  return false;
};

/**
 * Execute function with network check
 */
export const withNetworkCheck = async <T>(
  fn: () => Promise<T>,
  offlineMessage: string = 'No internet connection. Please check your network and try again.'
): Promise<T> => {
  const online = await isOnline();

  if (!online) {
    throw new Error(offlineMessage);
  }

  return fn();
};
