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
