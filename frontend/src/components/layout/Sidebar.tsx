/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Sidebar Component
 * =================
 *
 * Navigation sidebar with view selection.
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
import { ViewType } from '../../types/ui';

interface SidebarProps {
  currentView: ViewType;
  onViewChange: (view: ViewType) => void;
  collapsed: boolean;
}

const SidebarContainer = styled(motion.aside)<{ collapsed: boolean }>`
  width: ${props => props.collapsed ? '64px' : '240px'};
  background: ${props => props.theme.colors.surface};
  border-right: 1px solid ${props => props.theme.colors.surfaceLight};
  display: flex;
  flex-direction: column;
  transition: width ${props => props.theme.transitions.normal};
`;

const SidebarHeader = styled.div`
  padding: ${props => props.theme.spacing.lg};
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
  display: flex;
  align-items: center;
  justify-content: space-between;
`;

const SidebarTitle = styled.h2<{ collapsed: boolean }>`
  font-size: ${props => props.theme.fontSizes.lg};
  font-weight: ${props => props.theme.fontWeights.semibold};
  margin: 0;
  opacity: ${props => props.collapsed ? 0 : 1};
  transition: opacity ${props => props.theme.transitions.fast};
`;

const CollapseButton = styled.button`
  background: none;
  border: none;
  color: ${props => props.theme.colors.textSecondary};
  cursor: pointer;
  padding: ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.sm};
  transition: all ${props => props.theme.transitions.fast};

  &:hover {
    background: ${props => props.theme.colors.surfaceLight};
    color: ${props => props.theme.colors.text};
  }
`;

const NavigationList = styled.nav`
  flex: 1;
  padding: ${props => props.theme.spacing.md} 0;
`;

const NavigationItem = styled(motion.button)<{ active: boolean; collapsed: boolean }>`
  width: 100%;
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
  padding: ${props => props.theme.spacing.md} ${props => props.theme.spacing.lg};
  background: none;
  border: none;
  color: ${props => props.active ? props.theme.colors.primary : props.theme.colors.textSecondary};
  text-align: left;
  cursor: pointer;
  transition: all ${props => props.theme.transitions.fast};
  position: relative;

  &:hover {
    background: ${props => props.theme.colors.surfaceLight};
    color: ${props => props.active ? props.theme.colors.primary : props.theme.colors.text};
  }

  &::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 3px;
    background: ${props => props.active ? props.theme.colors.primary : 'transparent'};
    transition: background ${props => props.theme.transitions.fast};
  }
`;

const NavIcon = styled.div`
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
`;

const NavText = styled.span<{ collapsed: boolean }>`
  opacity: ${props => props.collapsed ? 0 : 1};
  transition: opacity ${props => props.theme.transitions.fast};
  white-space: nowrap;
`;

const navigationItems = [
  { id: ViewType.DASHBOARD, label: 'Dashboard', icon: '📊' },
  { id: ViewType.LIMITS, label: 'Limits', icon: '🎯' },
  { id: ViewType.FIELD, label: 'Field', icon: '🌊' },
  { id: ViewType.FLOW, label: 'Flow', icon: '🌊' },
  { id: ViewType.INTERFERENCE, label: 'Interference', icon: '⚡' },
  { id: ViewType.SHEAR, label: 'Shear', icon: '🔨' },
  { id: ViewType.DEBT, label: 'Debt', icon: '💰' },
  { id: ViewType.GUARD, label: 'Guard', icon: '🛡️' },
  { id: ViewType.LWL, label: 'LWL Editor', icon: '📝' },
  { id: ViewType.MONITORING, label: 'Monitoring', icon: '📈' }
];

const Sidebar: React.FC<SidebarProps> = ({
  currentView,
  onViewChange,
  collapsed
}) => {
  return (
    <SidebarContainer
      collapsed={collapsed}
      initial={false}
      animate={{ width: collapsed ? 64 : 240 }}
    >
      <SidebarHeader>
        {!collapsed && (
          <SidebarTitle collapsed={collapsed}>
            Navigation
          </SidebarTitle>
        )}
        <CollapseButton onClick={() => {}}>
          {collapsed ? '→' : '←'}
        </CollapseButton>
      </SidebarHeader>

      <NavigationList>
        {navigationItems.map((item, index) => (
          <NavigationItem
            key={item.id}
            active={currentView === item.id}
            collapsed={collapsed}
            onClick={() => onViewChange(item.id)}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.05 }}
            whileHover={{ x: collapsed ? 0 : 5 }}
          >
            <NavIcon>{item.icon}</NavIcon>
            {!collapsed && (
              <NavText collapsed={collapsed}>
                {item.label}
              </NavText>
            )}
          </NavigationItem>
        ))}
      </NavigationList>
    </SidebarContainer>
  );
};

export default Sidebar;
