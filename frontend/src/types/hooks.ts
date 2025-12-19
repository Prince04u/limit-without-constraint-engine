export interface LWCEConnection {
  isConnected: boolean;
  connectionStatus: string;
  connect: () => Promise<void>;
  disconnect: () => void;
  sendMessage: (message: any) => void;
  lastMessage: any;
}

export interface RealTimeData {
  isSubscribed: boolean;
  realTimeData: any;
  subscribe: (topics: string[]) => Promise<void>;
  unsubscribe: () => void;
  dataHistory: any[];
}

export interface WebSocketMessage {
  type: string;
  payload: any;
  timestamp: number;
  id: string;
}
