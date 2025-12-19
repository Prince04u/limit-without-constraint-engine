/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * LWCE Connection Hook
 * ====================
 *
 * React hook for managing LWCE backend connection.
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

import { useState, useEffect, useCallback, useRef } from 'react';
import { useDispatch } from 'react-redux';
import { io, Socket } from 'socket.io-client';
import { setConnectionStatus, setSystemError } from '../store/slices/systemSlice';
import { ConnectionStatus } from '../types/system';

interface LWCEConnection {
  isConnected: boolean;
  connectionStatus: ConnectionStatus;
  connect: () => Promise<void>;
  disconnect: () => void;
  sendMessage: (message: any) => void;
  lastMessage: any;
}

export const useLWCEConnection = (): LWCEConnection => {
  const dispatch = useDispatch();
  const [isConnected, setIsConnected] = useState(false);
  const [connectionStatus, setConnectionStatusState] = useState<ConnectionStatus>(ConnectionStatus.DISCONNECTED);
  const [lastMessage, setLastMessage] = useState<any>(null);
  const socketRef = useRef<Socket | null>(null);

  const connect = useCallback(async () => {
    try {
      setConnectionStatusState(ConnectionStatus.CONNECTING);
      dispatch(setConnectionStatus(ConnectionStatus.CONNECTING));

      const socket = io('http://localhost:8000', {
        transports: ['websocket', 'polling'],
        timeout: 5000,
        reconnection: true,
        reconnectionAttempts: 5,
        reconnectionDelay: 1000
      });

      socket.on('connect', () => {
        setIsConnected(true);
        setConnectionStatusState(ConnectionStatus.CONNECTED);
        dispatch(setConnectionStatus(ConnectionStatus.CONNECTED));
      });

      socket.on('disconnect', () => {
        setIsConnected(false);
        setConnectionStatusState(ConnectionStatus.DISCONNECTED);
        dispatch(setConnectionStatus(ConnectionStatus.DISCONNECTED));
      });

      socket.on('connect_error', (error) => {
        setConnectionStatusState(ConnectionStatus.ERROR);
        dispatch(setConnectionStatus(ConnectionStatus.ERROR));
        dispatch(setSystemError(`Connection failed: ${error.message}`));
      });

      socket.on('message', (data) => {
        setLastMessage(data);
      });

      socketRef.current = socket;
    } catch (error) {
      setConnectionStatusState(ConnectionStatus.ERROR);
      dispatch(setConnectionStatus(ConnectionStatus.ERROR));
      dispatch(setSystemError(`Connection setup failed: ${error}`));
    }
  }, [dispatch]);

  const disconnect = useCallback(() => {
    if (socketRef.current) {
      socketRef.current.disconnect();
      socketRef.current = null;
    }
    setIsConnected(false);
    setConnectionStatusState(ConnectionStatus.DISCONNECTED);
    dispatch(setConnectionStatus(ConnectionStatus.DISCONNECTED));
  }, [dispatch]);

  const sendMessage = useCallback((message: any) => {
    if (socketRef.current && isConnected) {
      socketRef.current.emit('message', message);
    }
  }, [isConnected]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect();
      }
    };
  }, []);

  return {
    isConnected,
    connectionStatus,
    connect,
    disconnect,
    sendMessage,
    lastMessage
  };
};
