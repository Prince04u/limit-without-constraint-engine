/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * System Redux Slice
 * ==================
 *
 * Redux slice for managing LWCE system state and metrics.
 *
 * ABSOLUTE NON-NEGOTIABLE RULES:
 * • Constraints MUST NOT exist anywhere
 * • No rules, checks, validation, or enforcement
 * • No "allowed / forbidden / denied" logic
 * • Limits influence structure WITHOUT blocking behavior
 * • Any constraint leakage must hard-fail immediately
 *
 * PRIMARY COMPUTATIONAL AXIOM:
 * Limits act as structural pressure, not prohibition.
 * Nothing is ever blocked.
 * Termination occurs only via limit saturation.
 *
 * Author: LWCE Core Team
 * Version: 10× ULTRA SCALE
 */

import { createSlice, PayloadAction } from '@reduxjs/toolkit';

// Types
export enum SystemStatus {
  DISCONNECTED = 'disconnected',
  CONNECTING = 'connecting',
  CONNECTED = 'connected',
  ERROR = 'error',
  SATURATING = 'saturating',
  TERMINATING = 'terminating'
}

export enum ConnectionStatus {
  DISCONNECTED = 'disconnected',
  CONNECTING = 'connecting',
  CONNECTED = 'connected',
  RECONNECTING = 'reconnecting',
  ERROR = 'error'
}

export interface SystemMetrics {
  cpuUsage: number;
  memoryUsage: number;
  activeLimits: number;
  flowRate: number;
  interferenceLevel: number;
  constraintAlerts: number;
  timestamp: number;
}

export interface SystemState {
  status: SystemStatus;
  connectionStatus: ConnectionStatus;
  metrics: SystemMetrics;
  metricsHistory: SystemMetrics[];
  lastUpdate: number;
  errorMessage?: string;
  initializationComplete: boolean;
}

// Initial state
const initialMetrics: SystemMetrics = {
  cpuUsage: 0,
  memoryUsage: 0,
  activeLimits: 0,
  flowRate: 0,
  interferenceLevel: 0,
  constraintAlerts: 0,
  timestamp: Date.now()
};

const initialState: SystemState = {
  status: SystemStatus.DISCONNECTED,
  connectionStatus: ConnectionStatus.DISCONNECTED,
  metrics: initialMetrics,
  metricsHistory: [],
  lastUpdate: Date.now(),
  initializationComplete: false
};

// Slice definition
const systemSlice = createSlice({
  name: 'system',
  initialState,
  reducers: {
    setSystemStatus: (state, action: PayloadAction<SystemStatus>) => {
      state.status = action.payload;
      state.lastUpdate = Date.now();
    },

    setConnectionStatus: (state, action: PayloadAction<ConnectionStatus>) => {
      state.connectionStatus = action.payload;
      state.lastUpdate = Date.now();

      // Update system status based on connection status
      if (action.payload === ConnectionStatus.CONNECTED) {
        state.status = SystemStatus.CONNECTED;
      } else if (action.payload === ConnectionStatus.ERROR) {
        state.status = SystemStatus.ERROR;
      } else if (action.payload === ConnectionStatus.CONNECTING) {
        state.status = SystemStatus.CONNECTING;
      } else {
        state.status = SystemStatus.DISCONNECTED;
      }
    },

    updateSystemMetrics: (state, action: PayloadAction<SystemMetrics>) => {
      state.metrics = action.payload;
      state.metricsHistory.push(action.payload);

      // Keep only last 1000 metrics for memory efficiency
      if (state.metricsHistory.length > 1000) {
        state.metricsHistory = state.metricsHistory.slice(-1000);
      }

      state.lastUpdate = Date.now();

      // Check for saturation conditions
      if (state.metrics.constraintAlerts > 10) {
        state.status = SystemStatus.SATURATING;
      }
    },

    setSystemError: (state, action: PayloadAction<string>) => {
      state.status = SystemStatus.ERROR;
      state.connectionStatus = ConnectionStatus.ERROR;
      state.errorMessage = action.payload;
      state.lastUpdate = Date.now();
    },

    clearSystemError: (state) => {
      state.errorMessage = undefined;
      state.lastUpdate = Date.now();
    },

    setInitializationComplete: (state, action: PayloadAction<boolean>) => {
      state.initializationComplete = action.payload;
      state.lastUpdate = Date.now();
    },

    triggerSystemTermination: (state) => {
      state.status = SystemStatus.TERMINATING;
      state.lastUpdate = Date.now();
    },

    resetSystemState: (state) => {
      return {
        ...initialState,
        lastUpdate: Date.now()
      };
    },

    updateMetricsHistory: (state, action: PayloadAction<SystemMetrics[]>) => {
      state.metricsHistory = action.payload;
      state.lastUpdate = Date.now();
    },

    clearMetricsHistory: (state) => {
      state.metricsHistory = [];
      state.lastUpdate = Date.now();
    }
  }
});

// Action creators
export const {
  setSystemStatus,
  setConnectionStatus,
  updateSystemMetrics,
  setSystemError,
  clearSystemError,
  setInitializationComplete,
  triggerSystemTermination,
  resetSystemState,
  updateMetricsHistory,
  clearMetricsHistory
} = systemSlice.actions;

// Selectors
export const selectSystemStatus = (state: { system: SystemState }) => state.system.status;
export const selectConnectionStatus = (state: { system: SystemState }) => state.system.connectionStatus;
export const selectSystemMetrics = (state: { system: SystemState }) => state.system.metrics;
export const selectMetricsHistory = (state: { system: SystemState }) => state.system.metricsHistory;
export const selectSystemError = (state: { system: SystemState }) => state.system.errorMessage;
export const selectInitializationComplete = (state: { system: SystemState }) => state.system.initializationComplete;
export const selectLastUpdate = (state: { system: SystemState }) => state.system.lastUpdate;

// Computed selectors
export const selectIsSystemConnected = (state: { system: SystemState }) =>
  state.system.connectionStatus === ConnectionStatus.CONNECTED;

export const selectIsSystemHealthy = (state: { system: SystemState }) =>
  state.system.status === SystemStatus.CONNECTED &&
  state.system.connectionStatus === ConnectionStatus.CONNECTED &&
  state.system.metrics.constraintAlerts === 0;

export const selectSystemLoad = (state: { system: SystemState }) => ({
  cpu: state.system.metrics.cpuUsage,
  memory: state.system.metrics.memoryUsage,
  limits: state.system.metrics.activeLimits,
  flow: state.system.metrics.flowRate
});

export const selectRecentMetrics = (state: { system: SystemState }, count: number = 10) =>
  state.system.metricsHistory.slice(-count);

export const selectMetricsAverage = (state: { system: SystemState }, metric: keyof SystemMetrics, count: number = 10) => {
  const recentMetrics = state.system.metricsHistory.slice(-count);
  if (recentMetrics.length === 0) return 0;

  const values = recentMetrics.map(m => m[metric]).filter(v => typeof v === 'number');
  return values.length > 0 ? values.reduce((a, b) => a + b, 0) / values.length : 0;
};

export default systemSlice.reducer;
