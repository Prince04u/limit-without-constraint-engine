/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Real-Time Data Hook
 * ===================
 *
 * React hook for managing real-time LWCE data streams.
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

import { useState, useEffect, useCallback } from 'react';
import { useLWCEConnection } from './useLWCEConnection';

interface RealTimeData {
  isSubscribed: boolean;
  realTimeData: any;
  subscribe: (topics: string[]) => Promise<void>;
  unsubscribe: () => void;
  dataHistory: any[];
}

export const useRealTimeData = (): RealTimeData => {
  const { isConnected, sendMessage, lastMessage } = useLWCEConnection();
  const [isSubscribed, setIsSubscribed] = useState(false);
  const [realTimeData, setRealTimeData] = useState<any>(null);
  const [dataHistory, setDataHistory] = useState<any[]>([]);

  const subscribe = useCallback(async (topics: string[]) => {
    if (isConnected) {
      sendMessage({
        type: 'subscribe',
        topics: topics,
        timestamp: Date.now()
      });
      setIsSubscribed(true);
    }
  }, [isConnected, sendMessage]);

  const unsubscribe = useCallback(() => {
    if (isConnected) {
      sendMessage({
        type: 'unsubscribe',
        timestamp: Date.now()
      });
    }
    setIsSubscribed(false);
  }, [isConnected, sendMessage]);

  // Handle incoming real-time data
  useEffect(() => {
    if (lastMessage && lastMessage.type === 'data') {
      setRealTimeData(lastMessage);
      setDataHistory(prev => {
        const newHistory = [...prev, lastMessage];
        // Keep only last 1000 data points
        return newHistory.slice(-1000);
      });
    }
  }, [lastMessage]);

  // Auto-unsubscribe on disconnect
  useEffect(() => {
    if (!isConnected) {
      setIsSubscribed(false);
    }
  }, [isConnected]);

  return {
    isSubscribed,
    realTimeData,
    subscribe,
    unsubscribe,
    dataHistory
  };
};
