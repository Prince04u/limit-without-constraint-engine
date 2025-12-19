/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Limit Visualizer Component
 * ==========================
 *
 * Interactive visualization of LWCE limits and their properties.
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
 * Lines of Code Target: 1,800 - 2,400
 */

import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { useSelector } from 'react-redux';
import { RootState } from '../../store';
import { LimitDefinition } from '../../types/limits';
import { getLimitColor, getLimitGlow } from '../../styles/global';

interface LimitVisualizerProps {
  realTimeData: any;
  sendMessage: (message: any) => void;
}

const VisualizerContainer = styled.div`
  display: flex;
  flex-direction: column;
  height: 100%;
  background: ${props => props.theme.colors.background};
`;

const ControlsBar = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: ${props => props.theme.spacing.md} ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.surface};
  border-bottom: 1px solid ${props => props.theme.colors.surfaceLight};
`;

const ControlsGroup = styled.div`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
`;

const ControlButton = styled(motion.button)<{ active?: boolean }>`
  padding: ${props => props.theme.spacing.sm} ${props => props.theme.spacing.md};
  border-radius: ${props => props.theme.borderRadius.md};
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};
  cursor: pointer;
  transition: all ${props => props.theme.transitions.fast};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
  background: ${props => props.active ? props.theme.colors.primary : props.theme.colors.surface};

  color: ${props => props.active ? props.theme.colors.background : props.theme.colors.text};

  &:hover {
    background: ${props => props.active ? props.theme.colors.primaryLight : props.theme.colors.surfaceLight};
  }
`;

const VisualizationArea = styled.div`
  flex: 1;
  position: relative;
  overflow: hidden;
`;

const CanvasContainer = styled.div`
  width: 100%;
  height: 100%;
  position: relative;
`;

const LimitNode = styled(motion.div)<{ intensity: number; saturation: number; x: number; y: number }>`
  position: absolute;
  left: ${props => props.x}px;
  top: ${props => props.y}px;
  width: ${props => 40 + props.intensity * 20}px;
  height: ${props => 40 + props.intensity * 20}px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.bold};
  color: ${props => props.theme.colors.background};
  border: 2px solid ${props => props.theme.colors.background};
  transition: all ${props => props.theme.transitions.fast};

  ${props => {
    const baseColor = getLimitColor(props.intensity > 0.66 ? 'high' : props.intensity > 0.33 ? 'medium' : 'low');
    const glow = getLimitGlow(props.intensity > 0.66 ? 'high' : props.intensity > 0.33 ? 'medium' : 'low');

    return `
      background: ${baseColor};
      box-shadow: 0 0 ${20 + props.saturation * 30}px ${baseColor}40,
                  inset 0 0 ${10 + props.saturation * 20}px rgba(255, 255, 255, 0.3);
    `;
  }}

  &:hover {
    transform: scale(1.1);
    z-index: 1000;
  }
`;

const LimitConnection = styled.svg`
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 1;
`;

const LimitInfo = styled(motion.div)<{ x: number; y: number }>`
  position: absolute;
  left: ${props => props.x + 50}px;
  top: ${props => props.y - 25}px;
  background: ${props => props.theme.colors.surface};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
  border-radius: ${props => props.theme.borderRadius.md};
  padding: ${props => props.theme.spacing.md};
  box-shadow: ${props => props.theme.shadows.lg};
  z-index: 1001;
  min-width: 200px;
`;

const InfoTitle = styled.h4`
  margin: 0 0 ${props => props.theme.spacing.sm} 0;
  font-size: ${props => props.theme.fontSizes.md};
  color: ${props => props.theme.colors.text};
`;

const InfoProperty = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: ${props => props.theme.spacing.xs};
  font-size: ${props => props.theme.fontSizes.sm};
`;

const PropertyLabel = styled.span`
  color: ${props => props.theme.colors.textSecondary};
`;

const PropertyValue = styled.span<{ highlight?: boolean }>`
  color: ${props => props.highlight ? props.theme.colors.primary : props.theme.colors.text};
  font-weight: ${props => props.highlight ? props.theme.fontWeights.medium : props.theme.fontWeights.regular};
`;

const SaturationBar = styled.div<{ value: number }>`
  width: 100%;
  height: 6px;
  background: ${props => props.theme.colors.surfaceLight};
  border-radius: ${props => props.theme.borderRadius.sm};
  overflow: hidden;
  margin-top: ${props => props.theme.spacing.sm};

  &::after {
    content: '';
    display: block;
    height: 100%;
    width: ${props => props.value * 100}%;
    background: linear-gradient(90deg,
      ${props => props.theme.colors.success},
      ${props => props.theme.colors.warning},
      ${props => props.theme.colors.error}
    );
    border-radius: ${props => props.theme.borderRadius.sm};
  }
`;

const StatisticsPanel = styled(motion.div)`
  position: absolute;
  top: ${props => props.theme.spacing.lg};
  right: ${props => props.theme.spacing.lg};
  background: ${props => props.theme.colors.surface};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
  border-radius: ${props => props.theme.borderRadius.lg};
  padding: ${props => props.theme.spacing.lg};
  min-width: 250px;
  box-shadow: ${props => props.theme.shadows.xl};
`;

const StatItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: ${props => props.theme.spacing.sm};
  font-size: ${props => props.theme.fontSizes.sm};
`;

const LimitVisualizer: React.FC<LimitVisualizerProps> = ({
  realTimeData,
  sendMessage
}) => {
  const canvasRef = useRef<HTMLDivElement>(null);
  const [selectedLimit, setSelectedLimit] = useState<string | null>(null);
  const [hoveredLimit, setHoveredLimit] = useState<string | null>(null);
  const [showConnections, setShowConnections] = useState(true);
  const [showStatistics, setShowStatistics] = useState(true);
  const [animationEnabled, setAnimationEnabled] = useState(true);

  const { limitDefinitions, visualization, statistics } = useSelector((state: RootState) => state.limits);

  // Generate positions for limit nodes
  const limitPositions = React.useMemo(() => {
    const positions: Record<string, { x: number; y: number }> = {};
    const limits = Object.values(limitDefinitions);

    limits.forEach((limit, index) => {
      const angle = (index / limits.length) * 2 * Math.PI;
      const radius = 200 + (limit.intensity || 0) * 100;
      const centerX = 400;
      const centerY = 300;

      positions[limit.name] = {
        x: centerX + Math.cos(angle) * radius,
        y: centerY + Math.sin(angle) * radius
      };
    });

    return positions;
  }, [limitDefinitions]);

  // Handle canvas click
  const handleCanvasClick = (event: React.MouseEvent) => {
    if (event.target === canvasRef.current) {
      setSelectedLimit(null);
    }
  };

  // Handle limit node click
  const handleLimitClick = (limitName: string) => {
    setSelectedLimit(selectedLimit === limitName ? null : limitName);
  };

  // Get selected limit data
  const selectedLimitData = selectedLimit ? limitDefinitions[selectedLimit] : null;

  return (
    <VisualizerContainer>
      <ControlsBar>
        <ControlsGroup>
          <ControlButton
            active={showConnections}
            onClick={() => setShowConnections(!showConnections)}
          >
            Connections
          </ControlButton>
          <ControlButton
            active={showStatistics}
            onClick={() => setShowStatistics(!showStatistics)}
          >
            Statistics
          </ControlButton>
          <ControlButton
            active={animationEnabled}
            onClick={() => setAnimationEnabled(!animationEnabled)}
          >
            Animation
          </ControlButton>
        </ControlsGroup>

        <ControlsGroup>
          <span style={{ fontSize: '14px', color: '#666' }}>
            {Object.keys(limitDefinitions).length} Limits Active
          </span>
        </ControlsGroup>
      </ControlsBar>

      <VisualizationArea>
        <CanvasContainer ref={canvasRef} onClick={handleCanvasClick}>
          {/* Limit Connections */}
          {showConnections && (
            <LimitConnection>
              {Object.entries(limitDefinitions).map(([name1, limit1], i) =>
                Object.entries(limitDefinitions).slice(i + 1).map(([name2, limit2]) => {
                  const pos1 = limitPositions[name1];
                  const pos2 = limitPositions[name2];
                  if (!pos1 || !pos2) return null;

                  const distance = Math.sqrt(
                    Math.pow(pos2.x - pos1.x, 2) + Math.pow(pos2.y - pos1.y, 2)
                  );
                  const intensity = Math.min((limit1.intensity || 0) + (limit2.intensity || 0), 1);

                  return (
                    <motion.line
                      key={`${name1}-${name2}`}
                      x1={pos1.x + 30}
                      y1={pos1.y + 30}
                      x2={pos2.x + 30}
                      y2={pos2.y + 30}
                      stroke={`rgba(255, 255, 255, ${intensity * 0.3})`}
                      strokeWidth={1 + intensity * 2}
                      initial={{ pathLength: 0 }}
                      animate={{ pathLength: 1 }}
                      transition={{ duration: 1, delay: i * 0.1 }}
                    />
                  );
                })
              )}
            </LimitConnection>
          )}

          {/* Limit Nodes */}
          <AnimatePresence>
            {Object.entries(limitDefinitions).map(([name, limit], index) => {
              const position = limitPositions[name];
              if (!position) return null;

              return (
                <LimitNode
                  key={name}
                  intensity={limit.intensity || 0}
                  saturation={limit.saturation || 0}
                  x={position.x}
                  y={position.y}
                  onClick={() => handleLimitClick(name)}
                  onMouseEnter={() => setHoveredLimit(name)}
                  onMouseLeave={() => setHoveredLimit(null)}
                  initial={{ scale: 0, opacity: 0 }}
                  animate={{
                    scale: animationEnabled ? 1 : 1,
                    opacity: 1,
                    rotate: animationEnabled ? [0, 360] : 0
                  }}
                  transition={{
                    delay: index * 0.1,
                    rotate: { duration: 20, repeat: Infinity, ease: 'linear' }
                  }}
                  whileHover={{ scale: 1.2 }}
                  whileTap={{ scale: 0.9 }}
                >
                  {name.charAt(0).toUpperCase()}
                </LimitNode>
              );
            })}
          </AnimatePresence>

          {/* Selected Limit Info */}
          <AnimatePresence>
            {selectedLimitData && selectedLimit && (
              <LimitInfo
                x={limitPositions[selectedLimit]?.x || 0}
                y={limitPositions[selectedLimit]?.y || 0}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.8 }}
              >
                <InfoTitle>{selectedLimitData.name}</InfoTitle>

                <InfoProperty>
                  <PropertyLabel>Type:</PropertyLabel>
                  <PropertyValue>{selectedLimitData.type}</PropertyValue>
                </InfoProperty>

                <InfoProperty>
                  <PropertyLabel>Intensity:</PropertyLabel>
                  <PropertyValue highlight>
                    {(selectedLimitData.intensity || 0).toFixed(2)}
                  </PropertyValue>
                </InfoProperty>

                <InfoProperty>
                  <PropertyLabel>Curvature:</PropertyLabel>
                  <PropertyValue>
                    {selectedLimitData.curvature || 'N/A'}
                  </PropertyValue>
                </InfoProperty>

                <InfoProperty>
                  <PropertyLabel>Saturation:</PropertyLabel>
                  <PropertyValue highlight>
                    {((selectedLimitData.saturation || 0) * 100).toFixed(1)}%
                  </PropertyValue>
                </InfoProperty>

                <SaturationBar value={selectedLimitData.saturation || 0} />
              </LimitInfo>
            )}
          </AnimatePresence>
        </CanvasContainer>

        {/* Statistics Panel */}
        {showStatistics && (
          <StatisticsPanel
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
          >
            <h4 style={{ margin: '0 0 16px 0', fontSize: '16px' }}>System Statistics</h4>

            <StatItem>
              <span>Total Limits:</span>
              <span style={{ fontWeight: 'bold' }}>{statistics.totalLimits}</span>
            </StatItem>

            <StatItem>
              <span>Active Limits:</span>
              <span style={{ color: '#4caf50', fontWeight: 'bold' }}>{statistics.activeLimits}</span>
            </StatItem>

            <StatItem>
              <span>Saturated Limits:</span>
              <span style={{ color: '#ff9800', fontWeight: 'bold' }}>{statistics.saturatedLimits}</span>
            </StatItem>

            <StatItem>
              <span>Avg Intensity:</span>
              <span style={{ color: '#2196f3', fontWeight: 'bold' }}>
                {statistics.averageIntensity.toFixed(2)}
              </span>
            </StatItem>

            <StatItem>
              <span>Max Saturation:</span>
              <span style={{ color: '#9c27b0', fontWeight: 'bold' }}>
                {(statistics.maxSaturation * 100).toFixed(1)}%
              </span>
            </StatItem>
          </StatisticsPanel>
        )}
      </VisualizationArea>
    </VisualizerContainer>
  );
};

export default LimitVisualizer;
