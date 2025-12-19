/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Theme Types
 * ===========
 *
 * TypeScript type definitions for LWCE theme system.
 *
 * Author: LWCE Core Team
 * Version: 10× ULTRA SCALE
 */

export interface Theme {
  // Colors
  colors: {
    // Primary palette
    primary: string;
    primaryLight: string;
    primaryDark: string;
    secondary: string;
    secondaryLight: string;
    secondaryDark: string;

    // Semantic colors
    success: string;
    warning: string;
    error: string;
    info: string;

    // Neutral colors
    background: string;
    surface: string;
    surfaceLight: string;
    surfaceDark: string;

    // Text colors
    text: string;
    textSecondary: string;
    textDisabled: string;

    // Limit-specific colors
    limitHigh: string;
    limitMedium: string;
    limitLow: string;
    limitField: string;
    limitFlow: string;
    limitInterference: string;
    limitShear: string;
    limitDebt: string;
    limitConstraint: string;

    // Status colors
    connected: string;
    disconnected: string;
    loading: string;
    saturation: string;
    freedom: string;
  };

  // Typography
  fonts: {
    primary: string;
    secondary: string;
    display: string;
  };

  fontSizes: {
    xs: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
    xxl: string;
    xxxl: string;
    display: string;
  };

  fontWeights: {
    light: number;
    regular: number;
    medium: number;
    semibold: number;
    bold: number;
    black: number;
  };

  lineHeights: {
    tight: number;
    normal: number;
    relaxed: number;
  };

  // Spacing
  spacing: {
    xs: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
    xxl: string;
    xxxl: string;
  };

  // Border radius
  borderRadius: {
    none: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
    xxl: string;
    full: string;
  };

  // Shadows
  shadows: {
    none: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
    xxl: string;
    inner: string;
    glow: string;
    limitGlow: string;
  };

  // Transitions
  transitions: {
    fast: string;
    normal: string;
    slow: string;
    bounce: string;
  };

  // Breakpoints
  breakpoints: {
    xs: string;
    sm: string;
    md: string;
    lg: string;
    xl: string;
  };

  // Z-indices
  zIndices: {
    base: number;
    dropdown: number;
    sticky: number;
    fixed: number;
    modal: number;
    popover: number;
    tooltip: number;
    toast: number;
  };

  // LWCE-specific styling
  lwce: {
    limitIntensity: {
      high: {
        color: string;
        glow: string;
      };
      medium: {
        color: string;
        glow: string;
      };
      low: {
        color: string;
        glow: string;
      };
    };

    saturationLevels: {
      low: string;
      medium: string;
      high: string;
      critical: string;
    };

    flowStates: {
      laminar: string;
      turbulent: string;
      transitional: string;
    };

    interferencePatterns: {
      constructive: string;
      destructive: string;
      complex: string;
    };
  };
}
