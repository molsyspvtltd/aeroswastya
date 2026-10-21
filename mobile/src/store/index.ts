/**
 * Redux Store Configuration
 * Combines auth and checkpoint slices with persistence
 */

import { configureStore, combineReducers } from '@reduxjs/toolkit';
import {
  persistStore,
  persistReducer,
  FLUSH,
  REHYDRATE,
  PAUSE,
  PERSIST,
  PURGE,
  REGISTER,
} from 'redux-persist';
import { MMKV } from 'react-native-mmkv';
import authReducer from './authSlice';
import checkpointReducer from './checkpointSlice';

// MMKV storage for Redux persist
const mmkvStorage = new MMKV({
  id: 'redux-storage',
});

// Redux persist storage adapter for MMKV
const mmkvStorageAdapter = {
  setItem: (key: string, value: string) => {
    mmkvStorage.set(key, value);
    return Promise.resolve(true);
  },
  getItem: (key: string) => {
    const value = mmkvStorage.getString(key);
    return Promise.resolve(value);
  },
  removeItem: (key: string) => {
    mmkvStorage.delete(key);
    return Promise.resolve();
  },
};

// Persist config
const persistConfig = {
  key: 'root',
  storage: mmkvStorageAdapter,
  whitelist: ['auth'], // Only persist auth slice
  blacklist: ['checkpoint'], // Don't persist checkpoint (fetch fresh on app launch)
};

// Root reducer
const rootReducer = combineReducers({
  auth: authReducer,
  checkpoint: checkpointReducer,
});

// Persisted reducer
const persistedReducer = persistReducer(persistConfig, rootReducer);

// Configure store
export const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [FLUSH, REHYDRATE, PAUSE, PERSIST, PURGE, REGISTER],
      },
    }),
});

// Persistor
export const persistor = persistStore(store);

// Types
export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
