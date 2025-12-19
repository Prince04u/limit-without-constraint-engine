/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Global Styles and Theme Configuration
 * =====================================
 *
 * Global styling system for LWCE React frontend.
 * Defines theme, colors, typography, and global styles.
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

import { createGlobalStyle } from 'styled-components';
import { Theme } from './types';

// LWCE Theme Configuration
export const theme: Theme = {
  // Colors
  colors: {
    // Primary palette
    primary: '#3f51b5',
    primaryLight: '#757de8',
    primaryDark: '#002984',
    secondary: '#f50057',
    secondaryLight: '#ff4081',
    secondaryDark: '#c51162',

    // Semantic colors
    success: '#4caf50',
    warning: '#ff9800',
    error: '#f44336',
    info: '#2196f3',

    // Neutral colors
    background: '#0a0a0a',
    surface: '#1a1a1a',
    surfaceLight: '#2a2a2a',
    surfaceDark: '#0d0d0d',

    // Text colors
    text: '#ffffff',
    textSecondary: '#b0b0b0',
    textDisabled: '#666666',

    // Limit-specific colors
    limitHigh: '#ff6b6b',
    limitMedium: '#4ecdc4',
    limitLow: '#45b7d1',
    limitField: '#f9ca24',
    limitFlow: '#f0932b',
    limitInterference: '#eb4d4b',
    limitShear: '#6c5ce7',
    limitDebt: '#a29bfe',
    limitConstraint: '#fd79a8',

    // Status colors
    connected: '#4caf50',
    disconnected: '#f44336',
    loading: '#ff9800',
    saturation: '#ff5722',
    freedom: '#8bc34a'
  },

  // Typography
  fonts: {
    primary: "'Inter', 'Roboto', 'Helvetica', 'Arial', sans-serif",
    secondary: "'JetBrains Mono', 'Monaco', 'Consolas', monospace",
    display: "'Orbitron', 'Arial Black', sans-serif"
  },

  fontSizes: {
    xs: '0.75rem',
    sm: '0.875rem',
    md: '1rem',
    lg: '1.125rem',
    xl: '1.25rem',
    xxl: '1.5rem',
    xxxl: '2rem',
    display: '3rem'
  },

  fontWeights: {
    light: 300,
    regular: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
    black: 900
  },

  lineHeights: {
    tight: 1.25,
    normal: 1.5,
    relaxed: 1.75
  },

  // Spacing
  spacing: {
    xs: '0.25rem',
    sm: '0.5rem',
    md: '1rem',
    lg: '1.5rem',
    xl: '2rem',
    xxl: '3rem',
    xxxl: '4rem'
  },

  // Border radius
  borderRadius: {
    none: '0',
    sm: '0.125rem',
    md: '0.25rem',
    lg: '0.5rem',
    xl: '0.75rem',
    xxl: '1rem',
    full: '9999px'
  },

  // Shadows
  shadows: {
    none: 'none',
    sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
    md: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
    xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
    xxl: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
    inner: 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)',
    glow: '0 0 20px rgba(63, 81, 181, 0.3)',
    limitGlow: '0 0 15px rgba(255, 107, 107, 0.4)'
  },

  // Transitions
  transitions: {
    fast: '0.15s ease-in-out',
    normal: '0.3s ease-in-out',
    slow: '0.5s ease-in-out',
    bounce: '0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55)'
  },

  // Breakpoints
  breakpoints: {
    xs: '0px',
    sm: '600px',
    md: '960px',
    lg: '1280px',
    xl: '1920px'
  },

  // Z-indices
  zIndices: {
    base: 0,
    dropdown: 1000,
    sticky: 1020,
    fixed: 1030,
    modal: 1040,
    popover: 1050,
    tooltip: 1060,
    toast: 1070
  },

  // LWCE-specific styling
  lwce: {
    limitIntensity: {
      high: {
        color: '#ff6b6b',
        glow: '0 0 20px rgba(255, 107, 107, 0.6)'
      },
      medium: {
        color: '#4ecdc4',
        glow: '0 0 20px rgba(78, 205, 196, 0.6)'
      },
      low: {
        color: '#45b7d1',
        glow: '0 0 20px rgba(69, 183, 209, 0.6)'
      }
    },

    saturationLevels: {
      low: '#4caf50',
      medium: '#ff9800',
      high: '#f44336',
      critical: '#9c27b0'
    },

    flowStates: {
      laminar: '#2196f3',
      turbulent: '#ff5722',
      transitional: '#ff9800'
    },

    interferencePatterns: {
      constructive: '#4caf50',
      destructive: '#f44336',
      complex: '#9c27b0'
    }
  }
};

// Global Styles
export const GlobalStyles = createGlobalStyle`
  /* Reset and base styles */
  *, *::before, *::after {
    box-sizing: border-box;
  }

  html, body, #root {
    margin: 0;
    padding: 0;
    height: 100%;
    font-family: ${theme.fonts.primary};
    background-color: ${theme.colors.background};
    color: ${theme.colors.text};
    overflow-x: hidden;
  }

  /* Typography */
  h1, h2, h3, h4, h5, h6 {
    margin: 0 0 ${theme.spacing.md} 0;
    font-weight: ${theme.fontWeights.semibold};
    line-height: ${theme.lineHeights.tight};
  }

  h1 {
    font-size: ${theme.fontSizes.xxxl};
    font-family: ${theme.fonts.display};
  }

  h2 {
    font-size: ${theme.fontSizes.xxl};
  }

  h3 {
    font-size: ${theme.fontSizes.xl};
  }

  h4 {
    font-size: ${theme.fontSizes.lg};
  }

  p {
    margin: 0 0 ${theme.spacing.md} 0;
    line-height: ${theme.lineHeights.normal};
  }

  /* Links */
  a {
    color: ${theme.colors.primary};
    text-decoration: none;
    transition: color ${theme.transitions.fast};

    &:hover {
      color: ${theme.colors.primaryLight};
    }
  }

  /* Buttons */
  button {
    font-family: inherit;
    border: none;
    border-radius: ${theme.borderRadius.md};
    cursor: pointer;
    transition: all ${theme.transitions.fast};
    font-weight: ${theme.fontWeights.medium};

    &:focus {
      outline: 2px solid ${theme.colors.primary};
      outline-offset: 2px;
    }

    &:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  }

  /* Inputs */
  input, textarea, select {
    font-family: inherit;
    border: 1px solid ${theme.colors.surfaceLight};
    border-radius: ${theme.borderRadius.md};
    padding: ${theme.spacing.sm} ${theme.spacing.md};
    background-color: ${theme.colors.surface};
    color: ${theme.colors.text};
    transition: border-color ${theme.transitions.fast};

    &:focus {
      outline: none;
      border-color: ${theme.colors.primary};
    }

    &::placeholder {
      color: ${theme.colors.textDisabled};
    }
  }

  /* Scrollbars */
  ::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }

  ::-webkit-scrollbar-track {
    background: ${theme.colors.surfaceDark};
  }

  ::-webkit-scrollbar-thumb {
    background: ${theme.colors.surfaceLight};
    border-radius: ${theme.borderRadius.sm};

    &:hover {
      background: ${theme.colors.textDisabled};
    }
  }

  /* Selection */
  ::selection {
    background-color: ${theme.colors.primary};
    color: ${theme.colors.background};
  }

  /* LWCE-specific styles */
  .lwce-limit-high {
    color: ${theme.lwce.limitIntensity.high.color};
    text-shadow: ${theme.lwce.limitIntensity.high.glow};
  }

  .lwce-limit-medium {
    color: ${theme.lwce.limitIntensity.medium.color};
    text-shadow: ${theme.lwce.limitIntensity.medium.glow};
  }

  .lwce-limit-low {
    color: ${theme.lwce.limitIntensity.low.color};
    text-shadow: ${theme.lwce.limitIntensity.low.glow};
  }

  .lwce-saturation-critical {
    animation: pulse 2s infinite;
  }

  @keyframes pulse {
    0% {
      opacity: 1;
    }
    50% {
      opacity: 0.5;
    }
    100% {
      opacity: 1;
    }
  }

  /* Responsive design */
  @media (max-width: ${theme.breakpoints.md}) {
    ${'' /* Mobile styles */}
    .mobile-hidden {
      display: none !important;
    }

    h1 {
      font-size: ${theme.fontSizes.xxl};
    }

    h2 {
      font-size: ${theme.fontSizes.xl};
    }
  }

  /* Dark theme optimizations */
  @media (prefers-color-scheme: dark) {
    html {
      color-scheme: dark;
    }
  }

  /* High contrast mode */
  @media (prefers-contrast: high) {
    * {
      --border-width: 2px;
    }

    button, input, textarea, select {
      border-width: 2px;
    }
  }

  /* Reduced motion */
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.01ms !important;
    }
  }

  /* Print styles */
  @media print {
    body {
      background: white !important;
      color: black !important;
    }

    .no-print {
      display: none !important;
    }
  }
`;

// Utility functions for theme usage
export const getLimitColor = (intensity: 'high' | 'medium' | 'low') => {
  return theme.lwce.limitIntensity[intensity].color;
};

export const getLimitGlow = (intensity: 'high' | 'medium' | 'low') => {
  return theme.lwce.limitIntensity[intensity].glow;
};

export const getSaturationColor = (level: 'low' | 'medium' | 'high' | 'critical') => {
  return theme.lwce.saturationLevels[level];
};

export const getFlowColor = (state: 'laminar' | 'turbulent' | 'transitional') => {
  return theme.lwce.flowStates[state];
};

export const getInterferenceColor = (pattern: 'constructive' | 'destructive' | 'complex') => {
  return theme.lwce.interferencePatterns[pattern];
};
