import React from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';

interface FieldViewerProps {
  realTimeData: any;
  sendMessage: (message: any) => void;
}

const Container = styled.div`
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  background: ${props => props.theme.colors.background};
  color: ${props => props.theme.colors.text};
`;

const PlaceholderCard = styled(motion.div)`
  padding: ${props => props.theme.spacing.xxl};
  background: ${props => props.theme.colors.surface};
  border-radius: ${props => props.theme.borderRadius.lg};
  text-align: center;
  box-shadow: ${props => props.theme.shadows.xl};
`;

const FieldViewer: React.FC<FieldViewerProps> = ({ realTimeData, sendMessage }) => {
  return (
    <Container>
      <PlaceholderCard
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
      >
        <h1>🌊 Field Viewer</h1>
        <p>3D visualization of limit fields and spatial dynamics</p>
        <p style={{ fontSize: '14px', color: '#666', marginTop: '20px' }}>
          Coming soon: Interactive 3D field visualization with Three.js
        </p>
      </PlaceholderCard>
    </Container>
  );
};

export default FieldViewer;
