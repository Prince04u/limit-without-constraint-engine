import React from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { SystemMetrics, ConnectionStatus } from '../../types/system';

interface SystemMonitorProps {
  systemMetrics: SystemMetrics;
  realTimeData: any;
  dataHistory: any[];
  connectionStatus: ConnectionStatus;
}

const Container = styled.div`
  padding: ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.background};
  color: ${props => props.theme.colors.text};
  height: 100%;
  overflow: auto;
`;

const MonitorGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: ${props => props.theme.spacing.lg};
`;

const MonitorCard = styled(motion.div)`
  background: ${props => props.theme.colors.surface};
  border-radius: ${props => props.theme.borderRadius.lg};
  padding: ${props => props.theme.spacing.lg};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const CardTitle = styled.h3`
  margin: 0 0 ${props => props.theme.spacing.md} 0;
  color: ${props => props.theme.colors.text};
`;

const MetricDisplay = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: ${props => props.theme.spacing.sm};
`;

const MetricLabel = styled.span`
  color: ${props => props.theme.colors.textSecondary};
`;

const MetricValue = styled.span`
  font-weight: bold;
  color: ${props => props.theme.colors.primary};
`;

const StatusIndicator = styled.div<{ status: 'good' | 'warning' | 'critical' }>`
  display: inline-flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  padding: ${props => props.theme.spacing.xs} ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.sm};
  font-size: ${props => props.theme.fontSizes.sm};

  ${props => {
    switch (props.status) {
      case 'good':
        return `background: ${props.theme.colors.success}20; color: ${props.theme.colors.success};`;
      case 'warning':
        return `background: ${props.theme.colors.warning}20; color: ${props.theme.colors.warning};`;
      case 'critical':
        return `background: ${props.theme.colors.error}20; color: ${props.theme.colors.error};`;
    }
  }}
`;

const SystemMonitor: React.FC<SystemMonitorProps> = ({
  systemMetrics,
  realTimeData,
  dataHistory,
  connectionStatus
}) => {
  const getStatusFromValue = (value: number, thresholds: { warning: number; critical: number }) => {
    if (value >= thresholds.critical) return 'critical';
    if (value >= thresholds.warning) return 'warning';
    return 'good';
  };

  const connectionStatusColor = connectionStatus === 'connected' ? 'good' :
                               connectionStatus === 'connecting' ? 'warning' : 'critical';

  return (
    <Container>
      <motion.h1
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        style={{ marginBottom: '2rem' }}
      >
        System Monitor
      </motion.h1>

      <MonitorGrid>
        <MonitorCard
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.1 }}
        >
          <CardTitle>Connection Status</CardTitle>
          <StatusIndicator status={connectionStatusColor}>
            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'currentColor' }} />
            {connectionStatus.toUpperCase()}
          </StatusIndicator>
        </MonitorCard>

        <MonitorCard
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
        >
          <CardTitle>System Metrics</CardTitle>
          <MetricDisplay>
            <MetricLabel>CPU Usage:</MetricLabel>
            <MetricValue>{systemMetrics.cpuUsage.toFixed(1)}%</MetricValue>
          </MetricDisplay>
          <MetricDisplay>
            <MetricLabel>Memory Usage:</MetricLabel>
            <MetricValue>{systemMetrics.memoryUsage.toFixed(1)}%</MetricValue>
          </MetricDisplay>
          <MetricDisplay>
            <MetricLabel>Active Limits:</MetricLabel>
            <MetricValue>{systemMetrics.activeLimits}</MetricValue>
          </MetricDisplay>
        </MonitorCard>

        <MonitorCard
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
        >
          <CardTitle>Flow & Interference</CardTitle>
          <MetricDisplay>
            <MetricLabel>Flow Rate:</MetricLabel>
            <MetricValue>{systemMetrics.flowRate.toFixed(1)}/s</MetricValue>
          </MetricDisplay>
          <MetricDisplay>
            <MetricLabel>Interference Level:</MetricLabel>
            <MetricValue>{systemMetrics.interferenceLevel.toFixed(1)}%</MetricValue>
          </MetricDisplay>
          <MetricDisplay>
            <MetricLabel>Constraint Alerts:</MetricLabel>
            <MetricValue style={{ color: systemMetrics.constraintAlerts > 0 ? '#f44336' : '#4caf50' }}>
              {systemMetrics.constraintAlerts}
            </MetricValue>
          </MetricDisplay>
        </MonitorCard>

        <MonitorCard
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
        >
          <CardTitle>Real-time Data</CardTitle>
          <div style={{ fontSize: '12px', color: '#666' }}>
            {realTimeData ? (
              <pre style={{ margin: 0, fontSize: '11px', overflow: 'auto', maxHeight: '120px' }}>
                {JSON.stringify(realTimeData, null, 2)}
              </pre>
            ) : (
              'No real-time data available'
            )}
          </div>
        </MonitorCard>

        <MonitorCard
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.5 }}
          style={{ gridColumn: '1 / -1' }}
        >
          <CardTitle>Data History</CardTitle>
          <div style={{ fontSize: '12px', color: '#666' }}>
            {dataHistory.length > 0 ? (
              <div>
                Last {Math.min(dataHistory.length, 5)} entries:
                <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>
                  {dataHistory.slice(-5).reverse().map((entry: any, index: number) => (
                    <li key={index} style={{ marginBottom: '4px' }}>
                      {new Date(entry.timestamp || Date.now()).toLocaleTimeString()}: {entry.type || 'unknown'}
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              'No data history available'
            )}
          </div>
        </MonitorCard>
      </MonitorGrid>
    </Container>
  );
};

export default SystemMonitor;
