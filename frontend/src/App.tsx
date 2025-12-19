/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Main Application Component
 * ==========================
 *
 * Root React component for the LWCE frontend application.
 * Manages application state, routing, and LWCE system integration.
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
 * Lines of Code Target: 1,500 - 2,500
 */

import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import styled from 'styled-components';
import { useDispatch, useSelector } from 'react-redux';
import { motion, AnimatePresence } from 'framer-motion';

// Components
import Header from './components/layout/Header';
import Sidebar from './components/layout/Sidebar';
import Dashboard from './components/dashboard/Dashboard';
import LimitVisualizer from './components/limits/LimitVisualizer';
import FieldViewer from './components/field/FieldViewer';
import FlowSimulator from './components/flow/FlowSimulator';
import InterferenceAnalyzer from './components/interference/InterferenceAnalyzer';
import ShearDynamics from './components/shear/ShearDynamics';
import DebtManager from './components/debt/DebtManager';
import ConstraintGuard from './components/guard/ConstraintGuard';
import LWLEditor from './components/lwl/LWLEditor';
import SystemMonitor from './components/monitoring/SystemMonitor';

// Hooks
import { useLWCEConnection } from './hooks/useLWCEConnection';
import { useRealTimeData } from './hooks/useRealTimeData';

// Store
import { RootState } from './store';
import { setSystemStatus, updateSystemMetrics } from './store/slices/systemSlice';
import { setCurrentView } from './store/slices/uiSlice';

// Types
import { SystemStatus, SystemMetrics } from './types/system';
import { ViewType } from './types/ui';

// Styled Components
const AppContainer = styled.div`
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: ${props => props.theme.colors.background};
  color: ${props => props.theme.colors.text};
  font-family: ${props => props.theme.fonts.primary};
`;

const MainContent = styled.div`
  display: flex;
  flex: 1;
  overflow: hidden;
`;

const ContentArea = styled(motion.main)`
  flex: 1;
  padding: ${props => props.theme.spacing.lg};
  overflow: auto;
  background: ${props => props.theme.colors.surface};
`;

// Animation variants
const pageVariants = {
  initial: { opacity: 0, x: 20 },
  in: { opacity: 1, x: 0 },
  out: { opacity: 0, x: -20 }
};

const pageTransition = {
  type: 'tween',
  ease: 'anticipate',
  duration: 0.3
};

const App: React.FC = () => {
  const dispatch = useDispatch();
  const { currentView, sidebarCollapsed } = useSelector((state: RootState) => state.ui);
  const { systemStatus, systemMetrics } = useSelector((state: RootState) => state.system);

  // LWCE Connection Hook
  const {
    isConnected,
    connectionStatus,
    connect,
    disconnect,
    sendMessage,
    lastMessage
  } = useLWCEConnection();

  // Real-time Data Hook
  const {
    realTimeData,
    isSubscribed,
    subscribe,
    unsubscribe,
    dataHistory
  } = useRealTimeData();

  // Application state
  const [isInitialized, setIsInitialized] = useState(false);
  const [initializationError, setInitializationError] = useState<string | null>(null);

  // Initialize LWCE connection
  useEffect(() => {
    const initializeLWCE = async () => {
      try {
        // Attempt to connect to LWCE backend
        await connect();

        // Subscribe to real-time data
        await subscribe(['system_metrics', 'limit_updates', 'field_changes']);

        // Update system status
        dispatch(setSystemStatus(SystemStatus.CONNECTED));

        setIsInitialized(true);
      } catch (error) {
        console.error('LWCE initialization failed:', error);
        setInitializationError(error instanceof Error ? error.message : 'Unknown error');
        dispatch(setSystemStatus(SystemStatus.ERROR));
      }
    };

    initializeLWCE();

    // Cleanup on unmount
    return () => {
      disconnect();
      unsubscribe();
    };
  }, [connect, disconnect, subscribe, unsubscribe, dispatch]);

  // Update system metrics from real-time data
  useEffect(() => {
    if (realTimeData && realTimeData.type === 'system_metrics') {
      const metrics: SystemMetrics = {
        cpuUsage: realTimeData.payload.cpuUsage || 0,
        memoryUsage: realTimeData.payload.memoryUsage || 0,
        activeLimits: realTimeData.payload.activeLimits || 0,
        flowRate: realTimeData.payload.flowRate || 0,
        interferenceLevel: realTimeData.payload.interferenceLevel || 0,
        constraintAlerts: realTimeData.payload.constraintAlerts || 0,
        timestamp: Date.now()
      };

      dispatch(updateSystemMetrics(metrics));
    }
  }, [realTimeData, dispatch]);

  // Handle view changes
  const handleViewChange = (view: ViewType) => {
    dispatch(setCurrentView(view));
  };

  // Render loading state
  if (!isInitialized && !initializationError) {
    return (
      <AppContainer>
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100vh',
            flexDirection: 'column'
          }}
        >
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            style={{
              width: 50,
              height: 50,
              border: '3px solid #3f51b5',
              borderTop: '3px solid transparent',
              borderRadius: '50%',
              marginBottom: 20
            }}
          />
          <h2>Initializing LWCE System...</h2>
          <p>Establishing connection to Limit-Without-Constraint Engine</p>
        </motion.div>
      </AppContainer>
    );
  }

  // Render error state
  if (initializationError) {
    return (
      <AppContainer>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            height: '100vh',
            flexDirection: 'column',
            textAlign: 'center',
            padding: '2rem'
          }}
        >
          <h1 style={{ color: '#f44336', marginBottom: '1rem' }}>
            LWCE Initialization Failed
          </h1>
          <p style={{ marginBottom: '2rem' }}>{initializationError}</p>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => window.location.reload()}
            style={{
              padding: '12px 24px',
              background: '#3f51b5',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Retry Initialization
          </motion.button>
        </motion.div>
      </AppContainer>
    );
  }

  // Render main application
  return (
    <AppContainer>
      <Header
        systemStatus={systemStatus}
        connectionStatus={connectionStatus}
        onConnect={connect}
        onDisconnect={disconnect}
      />

      <MainContent>
        <Sidebar
          currentView={currentView}
          onViewChange={handleViewChange}
          collapsed={sidebarCollapsed}
        />

        <ContentArea
          initial="initial"
          animate="in"
          exit="out"
          variants={pageVariants}
          transition={pageTransition}
        >
          <AnimatePresence exitBeforeEnter>
            {currentView === ViewType.DASHBOARD && (
              <motion.div key="dashboard" variants={pageVariants} transition={pageTransition}>
                <Dashboard
                  systemMetrics={systemMetrics}
                  realTimeData={realTimeData}
                  dataHistory={dataHistory}
                />
              </motion.div>
            )}

            {currentView === ViewType.LIMITS && (
              <motion.div key="limits" variants={pageVariants} transition={pageTransition}>
                <LimitVisualizer
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.FIELD && (
              <motion.div key="field" variants={pageVariants} transition={pageTransition}>
                <FieldViewer
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.FLOW && (
              <motion.div key="flow" variants={pageVariants} transition={pageTransition}>
                <FlowSimulator
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.INTERFERENCE && (
              <motion.div key="interference" variants={pageVariants} transition={pageTransition}>
                <InterferenceAnalyzer
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.SHEAR && (
              <motion.div key="shear" variants={pageVariants} transition={pageTransition}>
                <ShearDynamics
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.DEBT && (
              <motion.div key="debt" variants={pageVariants} transition={pageTransition}>
                <DebtManager
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.GUARD && (
              <motion.div key="guard" variants={pageVariants} transition={pageTransition}>
                <ConstraintGuard
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.LWL && (
              <motion.div key="lwl" variants={pageVariants} transition={pageTransition}>
                <LWLEditor
                  realTimeData={realTimeData}
                  sendMessage={sendMessage}
                />
              </motion.div>
            )}

            {currentView === ViewType.MONITORING && (
              <motion.div key="monitoring" variants={pageVariants} transition={pageTransition}>
                <SystemMonitor
                  systemMetrics={systemMetrics}
                  realTimeData={realTimeData}
                  dataHistory={dataHistory}
                  connectionStatus={connectionStatus}
                />
              </motion.div>
            )}
          </AnimatePresence>
        </ContentArea>
      </MainContent>
    </AppContainer>
  );
};

export default App;
