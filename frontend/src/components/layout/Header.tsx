/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Header Component
 * ================
 *
 * Main application header with system status and controls.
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

import React from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { SystemStatus, ConnectionStatus } from '../../types/system';
import { getLimitColor } from '../../styles/global';

interface HeaderProps {
  systemStatus: SystemStatus;
  connectionStatus: ConnectionStatus;
  onConnect: () => void;
  onDisconnect: () => void;
}

const HeaderContainer = styled.header`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: ${props => props.theme.spacing.md} ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.surface};
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
  height: 64px;
`;

const LogoSection = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
`;

const Logo = styled(motion.h1)`
  font-size: ${props => props.theme.fontSizes.xxl};
  font-family: ${props => props.theme.fonts.display};
  color: ${props => props.theme.colors.text};
  margin: 0;
  background: linear-gradient(45deg, ${props => props.theme.colors.primary}, ${props => props.theme.colors.secondary});
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
`;

const StatusSection = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.lg};
`;

const StatusIndicator = styled.div<{ status: string }>`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  border-radius: ${props => props.theme.borderRadius.md};
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};

  ${props => {
    switch (props.status) {
      case 'connected':
        return `
          background: ${props.theme.colors.success}20;
          color: ${props.theme.colors.success};
          border: 1px solid ${props.theme.colors.success}40;
        `;
      case 'connecting':
        return `
          background: ${props.theme.colors.warning}20;
          color: ${props.theme.colors.warning};
          border: 1px solid ${props.theme.colors.warning}40;
        `;
      case 'error':
        return `
          background: ${props.theme.colors.error}20;
          color: ${props.theme.colors.error};
          border: 1px solid ${props.theme.colors.error}40;
        `;
      default:
        return `
          background: ${props.theme.colors.surfaceLight};
          color: ${props.theme.colors.textSecondary};
          border: 1px solid ${props.theme.colors.surfaceDark};
        `;
    }
  }}
`;

const StatusDot = styled(motion.div)<{ status: string }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;

  ${props => {
    switch (props.status) {
      case 'connected':
        return `background: ${props.theme.colors.success};`;
      case 'connecting':
        return `background: ${props.theme.colors.warning};`;
      case 'error':
        return `background: ${props.theme.colors.error};`;
      default:
        return `background: ${props.theme.colors.textDisabled};`;
    }
  }}
`;

const ControlsSection = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
`;

const ControlButton = styled(motion.button)<{ variant?: 'primary' | 'secondary' }>`
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  border-radius: ${props => props.theme.borderRadius.md};
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};
  cursor: pointer;
  transition: all ${props => props.theme.transitions.fast};
  border: none;

  ${props => {
    if (props.variant === 'primary') {
      return `
        background: ${props.theme.colors.primary};
        color: ${props.theme.colors.background};
        &:hover {
          background: ${props.theme.colors.primaryLight};
        }
      `;
    } else {
      return `
        background: ${props.theme.colors.surface};
        color: ${props.theme.colors.text};
        border: 1px solid ${props.theme.colors.surfaceLight};
        &:hover {
          background: ${props.theme.colors.surfaceLight};
        }
      `;
    }
  }}
`;

const Header: React.FC<HeaderProps> = ({
  systemStatus,
  connectionStatus,
  onConnect,
  onDisconnect
}) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected':
        return 'connected';
      case 'connecting':
        return 'connecting';
      case 'error':
        return 'error';
      default:
        return 'disconnected';
    }
  };

  return (
    <HeaderContainer>
      <LogoSection>
        <Logo
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5 }}
        >
          LWCE
        </Logo>
      </LogoSection>

      <StatusSection>
        <StatusIndicator status={getStatusColor(connectionStatus)}>
          <StatusDot
            status={getStatusColor(connectionStatus)}
            animate={{
              scale: connectionStatus === 'connecting' ? [1, 1.2, 1] : 1
            }}
            transition={{
              duration: 1,
              repeat: connectionStatus === 'connecting' ? Infinity : 0
            }}
          />
          {connectionStatus.toUpperCase()}
        </StatusIndicator>

        <StatusIndicator status={getStatusColor(systemStatus)}>
          <StatusDot status={getStatusColor(systemStatus)} />
          {systemStatus.toUpperCase()}
        </StatusIndicator>
      </StatusSection>

      <ControlsSection>
        {connectionStatus === 'disconnected' && (
          <ControlButton
            variant="primary"
            onClick={onConnect}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            Connect
          </ControlButton>
        )}

        {connectionStatus === 'connected' && (
          <ControlButton
            onClick={onDisconnect}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            Disconnect
          </ControlButton>
        )}
      </ControlsSection>
    </HeaderContainer>
  );
};

export default Header;
