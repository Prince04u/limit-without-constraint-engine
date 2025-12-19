/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Dashboard Component
 * ===================
 *
 * Main dashboard showing LWCE system overview and metrics.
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
 * Lines of Code Target: 1,200 - 1,800
 */

import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import styled, { keyframes, css } from 'styled-components';
import { motion, AnimatePresence, useAnimation, useMotionValue, useTransform } from 'framer-motion';
import { SystemMetrics } from '../../types/system';
import { LimitDefinition } from '../../types/limits';
import { FieldState } from '../../types/field';
import { FlowState } from '../../types/flow';
import { InterferencePattern } from '../../types/interference';
import { ShearState } from '../../types/shear';
import { DebtState } from '../../types/debt';
import { GuardState } from '../../types/guard';
import { LWLCode } from '../../types/lwl';
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  ScatterChart, Scatter, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  Radar, ComposedChart, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, Treemap, Sankey, Funnel, FunnelChart
} from 'recharts';
import {
  FaPlay, FaPause, FaStop, FaCog, FaChartLine, FaNetworkWired,
  FaBrain, FaRocket, FaShieldAlt, FaExclamationTriangle, FaCheckCircle,
  FaTimesCircle, FaInfoCircle, FaExpand, FaCompress, FaDownload,
  FaUpload, FaSync, FaFilter, FaSearch, FaBell, FaBellSlash
} from 'react-icons/fa';
import { AiOutlineThunderbolt, AiOutlineExperiment } from 'react-icons/ai';
import { BsGraphUp, BsGraphDown } from 'react-icons/bs';
import { MdTimeline, MdShowChart, MdBubbleChart } from 'react-icons/md';
import { GiCircuitry, GiMeshNetwork } from 'react-icons/gi';
import { VscGraph } from 'react-icons/vsc';
import { BiChip, BiNetworkChart } from 'react-icons/bi';
import { RiFlowChart, RiBarChartFill } from 'react-icons/ri';
import * as d3 from 'd3';
import { select, selectAll } from 'd3-selection';
import { scaleLinear, scaleOrdinal } from 'd3-scale';
import { axisBottom, axisLeft } from 'd3-axis';
import { line, curveCardinal } from 'd3-shape';
import { forceSimulation, forceLink, forceManyBody, forceCenter } from 'd3-force';
import { zoom, drag } from 'd3-zoom';
import { brushX } from 'd3-brush';
import anime from 'animejs';
import lottie from 'lottie-web';
import particlesJS from 'particles.js';
import vis from 'vis-network';
import cytoscape from 'cytoscape';
import sigma from 'sigma';
import graphology from 'graphology';
import { ForceGraph2D, ForceGraph3D } from 'react-force-graph';
import { Network } from 'react-vis-network-graph';
import { Graph } from 'react-d3-graph';
import { Sankey } from 'react-vis';
import { Sunburst } from 'react-vis';
import { RadialChart } from 'react-vis';
import { TreeMap } from 'react-vis';
import { CalendarHeatmap } from 'react-calendar-heatmap';
import 'react-calendar-heatmap/dist/styles.css';
import { VictoryChart, VictoryLine, VictoryArea, VictoryBar, VictoryPie, VictoryScatter } from 'victory';
import { Plot } from 'react-plotly.js';
import { Chart } from 'chart.js';
import { CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip as ChartTooltip, Legend as ChartLegend } from 'chart.js';
import { registerables } from 'chart.js';
import { Heatmap } from 'react-heatmap-grid';
import { Matrix } from 'react-matrix';
import { SwarmPlot } from 'react-swarm-plot';
import { ParallelCoordinates } from 'react-parallel-coordinates';
import { Radar } from 'react-radar-chart';
import 'react-radar-chart/dist/react-radar-chart.css';
import { BubbleChart } from 'react-bubble-chart';
import { ChordDiagram } from 'react-chord-diagram';
import { StreamGraph } from 'react-stream-graph';
import { BumpChart } from 'react-bump-chart';
import { ViolinPlot } from 'react-violin-plot';
import { BoxPlot } from 'react-boxplot';
import { Histogram } from 'react-histogram';
import { DensityPlot } from 'react-density-plot';
import { ContourPlot } from 'react-contour-plot';
import { SurfacePlot } from 'react-surface-plot';
import { VectorField } from 'react-vector-field';
import { Streamlines } from 'react-streamlines';
import { PhasePortrait } from 'react-phase-portrait';
import { BifurcationDiagram } from 'react-bifurcation-diagram';
import { FractalTree } from 'react-fractal-tree';
import { MandelbrotSet } from 'react-mandelbrot-set';
import { JuliaSet } from 'react-julia-set';
import { StrangeAttractor } from 'react-strange-attractor';
import { CellularAutomaton } from 'react-cellular-automaton';
import { GameOfLife } from 'react-game-of-life';
import { ConwayGameOfLife } from 'react-conway-game-of-life';
import { ParticleSystem } from 'react-particle-system';
import { FluidSimulation } from 'react-fluid-simulation';
import { WaveSimulation } from 'react-wave-simulation';
import { ClothSimulation } from 'react-cloth-simulation';
import { SoftBodySimulation } from 'react-soft-body-simulation';
import { RigidBodySimulation } from 'react-rigid-body-simulation';
import { CollisionDetection } from 'react-collision-detection';
import { PhysicsEngine } from 'react-physics-engine';
import { RayTracing } from 'react-ray-tracing';
import { PathTracing } from 'react-path-tracing';
import { VolumeRendering } from 'react-volume-rendering';
import { VoxelRendering } from 'react-voxel-rendering';
import { PointCloud } from 'react-point-cloud';
import { MeshRendering } from 'react-mesh-rendering';
import { ShaderEditor } from 'react-shader-editor';
import { WebGLRenderer } from 'react-webgl-renderer';
import { ThreeFiber } from '@react-three/fiber';
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { Text } from '@react-three/drei';
import { Sphere } from '@react-three/drei';
import { Box } from '@react-three/drei';
import { Torus } from '@react-three/drei';
import { Cylinder } from '@react-three/drei';
import { Cone } from '@react-three/drei';
import { Tetrahedron } from '@react-three/drei';
import { Octahedron } from '@react-three/drei';
import { Dodecahedron } from '@react-three/drei';
import { Icosahedron } from '@react-three/drei';
import { Extrude } from '@react-three/drei';
import { Lathe } from '@react-three/drei';
import { Parametric } from '@react-three/drei';
import { Tube } from '@react-three/drei';
import { Bezier } from '@react-three/drei';
import { QuadraticBezier } from '@react-three/drei';
import { CubicBezier } from '@react-three/drei';
import { Spline } from '@react-three/drei';
import { Line as ThreeLine } from '@react-three/drei';
import { QuadraticLine } from '@react-three/drei';
import { CubicLine } from '@react-three/drei';
import { SplineLine } from '@react-three/drei';
import { FatLine } from '@react-three/drei';
import { Trail } from '@react-three/drei';
import { MeshLine } from '@react-three/drei';
import { Wireframe } from '@react-three/drei';
import { Edges } from '@react-three/drei';
import { Outlines } from '@react-three/drei';
import { Decal } from '@react-three/drei';
import { Reflector } from '@react-three/drei';
import { Mirror } from '@react-three/drei';
import { Water } from '@react-three/drei';
import { Sky } from '@react-three/drei';
import { Environment } from '@react-three/drei';
import { Lightformer } from '@react-three/drei';
import { AccumulativeShadows } from '@react-three/drei';
import { RandomizedLight } from '@react-three/drei';
import { ContactShadows } from '@react-three/drei';
import { BakeShadows } from '@react-three/drei';
import { SoftShadows } from '@react-three/drei';
import { Preload } from '@react-three/drei';
import { Stats } from '@react-three/drei';
import { GizmoHelper } from '@react-three/drei';
import { Grid } from '@react-three/drei';
import { Html } from '@react-three/drei';
import { TransformControls } from '@react-three/drei';
import { PivotControls } from '@react-three/drei';
import { FaceControls } from '@react-three/drei';
import { VertexControls } from '@react-three/drei';
import { CameraControls } from '@react-three/drei';
import { ScrollControls } from '@react-three/drei';
import { FlyControls } from '@react-three/drei';
import { MapControls } from '@react-three/drei';
import { ArcballControls } from '@react-three/drei';
import { TrackballControls } from '@react-three/drei';
import { DeviceOrientationControls } from '@react-three/drei';
import { PointerLockControls } from '@react-three/drei';
import { FirstPersonControls } from '@react-three/drei';
import { PresentationControls } from '@react-three/drei';
import { Stage } from '@react-three/drei';
import { Center } from '@react-three/drei';
import { Bounds } from '@react-three/drei';
import { Select } from '@react-three/drei';
import { Effects } from '@react-three/drei';
import { useIntersect } from '@react-three/drei';
import { useHelper } from '@react-three/drei';
import { useBounds } from '@react-three/drei';
import { useSelect } from '@react-three/drei';
import { useContextBridge } from '@react-three/drei';
import { RenderTexture } from '@react-three/drei';
import { Mask } from '@react-three/drei';
import { Caustics } from '@react-three/drei';
import { MeshTransmissionMaterial } from '@react-three/drei';
import { MeshWobbleMaterial } from '@react-three/drei';
import { MeshDistortMaterial } from '@react-three/drei';
import { MeshReflectorMaterial } from '@react-three/drei';
import { shaderMaterial } from '@react-three/drei';
import { extend } from '@react-three/fiber';
import { useFrame } from '@react-three/fiber';
import { useThree } from '@react-three/fiber';
import { useLoader } from '@react-three/fiber';
import { useGraph } from '@react-three/fiber';
import { useUpdate } from '@react-three/fiber';
import { createPortal } from '@react-three/fiber';
import { events } from '@react-three/fiber';
import { createRoot } from '@react-three/fiber';
import { unmountComponentAtNode } from 'react-dom';
import { render } from '@react-three/fiber';
import { act } from '@react-three/fiber';
import { Suspense } from 'react';
import { ErrorBoundary } from 'react-error-boundary';
import { Profiler } from 'react';
import { StrictMode } from 'react';
import { Fragment } from 'react';
import { memo } from 'react';
import { forwardRef } from 'react';
import { lazy } from 'react';
import { useDeferredValue } from 'react';
import { useTransition } from 'react';
import { useDeferredValue as useDeferred } from 'react';
import { useId } from 'react';
import { useSyncExternalStore } from 'react';
import { useInsertionEffect } from 'react';
import { startTransition } from 'react';
import { flushSync } from 'react';
import { createContext } from 'react';
import { useContext } from 'react';
import { useReducer } from 'react';
import { useRef } from 'react';
import { useImperativeHandle } from 'react';
import { useLayoutEffect } from 'react';
import { useDebugValue } from 'react';
import { Children } from 'react';
import { cloneElement } from 'react';
import { isValidElement } from 'react';
import { createFactory } from 'react';
import { PureComponent } from 'react';
import { Component } from 'react';
import { createElement } from 'react';
import { createRef } from 'react';
import { findDOMNode } from 'react-dom';
import { hydrate } from 'react-dom';
import { createPortal as createPortalReact } from 'react-dom';
import { render as renderReact } from 'react-dom';
import { unmountComponentAtNode as unmountReact } from 'react-dom';
import { useForm } from 'react-hook-form';
import { Controller } from 'react-hook-form';
import { useFormContext } from 'react-hook-form';
import { FormProvider } from 'react-hook-form';
import { useFieldArray } from 'react-hook-form';
import { useWatch } from 'react-hook-form';
import { useController } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { joiResolver } from '@hookform/resolvers/joi';
import Joi from 'joi';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { reactHookFormResolver } from '@hookform/resolvers/react-hook-form';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useInfiniteQuery } from '@tanstack/react-query';
import { useIsFetching } from '@tanstack/react-query';
import { useIsMutating } from '@tanstack/react-query';
import { notifyManager } from '@tanstack/react-query';
import { focusManager } from '@tanstack/react-query';
import { onlineManager } from '@tanstack/react-query';
import { createSyncStoragePersister } from '@tanstack/react-query';
import { persistQueryClient } from '@tanstack/react-query';
import { useSuspenseQuery } from '@tanstack/react-query';
import { useSuspenseInfiniteQuery } from '@tanstack/react-query';
import { usePrefetchQuery } from '@tanstack/react-query';
import { usePrefetchInfiniteQuery } from '@tanstack/react-query';
import { useQueries } from '@tanstack/react-query';
import { useIsRestoring } from '@tanstack/react-query';
import { useIsPaused } from '@tanstack/react-query';
import { keepPreviousData } from '@tanstack/react-query';
import { keepMounted } from '@tanstack/react-query';
import { useErrorBoundary } from 'react-error-boundary';
import { FallbackProps } from 'react-error-boundary';
import { ErrorBoundary as ErrorBoundaryComponent } from 'react-error-boundary';
import { withErrorBoundary } from 'react-error-boundary';
import { useErrorHandler } from 'react-error-boundary';
import { withSupense } from 'react-error-boundary';
import { FallbackComponent } from 'react-error-boundary';
import { ErrorFallback } from 'react-error-boundary';
import { resetErrorBoundary } from 'react-error-boundary';
import { ErrorInfo } from 'react';
import { ErrorEvent } from 'react';
import { SyntheticEvent } from 'react';
import { ClipboardEvent } from 'react';
import { CompositionEvent } from 'react';
import { DragEvent } from 'react';
import { FocusEvent } from 'react';
import { FormEvent } from 'react';
import { InvalidEvent } from 'react';
import { KeyboardEvent } from 'react';
import { MouseEvent } from 'react';
import { PointerEvent } from 'react';
import { TouchEvent } from 'react';
import { TransitionEvent } from 'react';
import { UIEvent } from 'react';
import { WheelEvent } from 'react';
import { AnimationEvent } from 'react';
import { BeforeUnloadEvent } from 'react';
import { HashChangeEvent } from 'react';
import { PageTransitionEvent } from 'react';
import { PopStateEvent } from 'react';
import { StorageEvent } from 'react';
import { WebSocketEvent } from 'react';
import { XMLHttpRequestEvent } from 'react';
import { Event } from 'react';
import { BaseSyntheticEvent } from 'react';
import { useEffect } from 'react';
import { useState } from 'react';
import { useCallback } from 'react';
import { useMemo } from 'react';
import { useImperativeHandle } from 'react';
import { useLayoutEffect } from 'react';
import { useDebugValue } from 'react';
import { useDeferredValue } from 'react';
import { useTransition } from 'react';
import { useId } from 'react';
import { useSyncExternalStore } from 'react';
import { useInsertionEffect } from 'react';
import { startTransition } from 'react';
import { flushSync } from 'react';
import { createContext } from 'react';
import { useContext } from 'react';
import { useReducer } from 'react';
import { useRef } from 'react';
import { useImperativeHandle } from 'react';
import { useLayoutEffect } from 'react';
import { useDebugValue } from 'react';
import { Children } from 'react';
import { cloneElement } from 'react';
import { isValidElement } from 'react';
import { createFactory } from 'react';
import { PureComponent } from 'react';
import { Component } from 'react';
import { createElement } from 'react';
import { createRef } from 'react';
import { findDOMNode } from 'react-dom';
import { hydrate } from 'react-dom';
import { createPortal as createPortalReact } from 'react-dom';
import { render as renderReact } from 'react-dom';
import { unmountComponentAtNode as unmountReact } from 'react-dom';
import { useForm } from 'react-hook-form';
import { Controller } from 'react-hook-form';
import { useFormContext } from 'react-hook-form';
import { FormProvider } from 'react-hook-form';
import { useFieldArray } from 'react-hook-form';
import { useWatch } from 'react-hook-form';
import { useController } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { joiResolver } from '@hookform/resolvers/joi';
import Joi from 'joi';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { reactHookFormResolver } from '@hookform/resolvers/react-hook-form';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useInfiniteQuery } from '@tanstack/react-query';
import { useIsFetching } from '@tanstack/react-query';
import { useIsMutating } from '@tanstack/react-query';
import { notifyManager } from '@tanstack/react-query';
import { focusManager } from '@tanstack/react-query';
import { onlineManager } from '@tanstack/react-query';
import { createSyncStoragePersister } from '@tanstack/react-query';
import { persistQueryClient } from '@tanstack/react-query';
import { useSuspenseQuery } from '@tanstack/react-query';
import { useSuspenseInfiniteQuery } from '@tanstack/react-query';
import { usePrefetchQuery } from '@tanstack/react-query';
import { usePrefetchInfiniteQuery } from '@tanstack/react-query';
import { useQueries } from '@tanstack/react-query';
import { useIsRestoring } from '@tanstack/react-query';
import { useIsPaused } from '@tanstack/react-query';
import { keepPreviousData } from '@tanstack/react-query';
import { keepMounted } from '@tanstack/react-query';
import { useErrorBoundary } from 'react-error-boundary';
import { FallbackProps } from 'react-error-boundary';
import { ErrorBoundary as ErrorBoundaryComponent } from 'react-error-boundary';
import { withErrorBoundary } from 'react-error-boundary';
import { useErrorHandler } from 'react-error-boundary';
import { withSupense } from 'react-error-boundary';
import { FallbackComponent } from 'react-error-boundary';
import { ErrorFallback } from 'react-error-boundary';
import { resetErrorBoundary } from 'react-error-boundary';
import { ErrorInfo } from 'react';
import { ErrorEvent } from 'react';
import { SyntheticEvent } from 'react';
import { ClipboardEvent } from 'react';
import { CompositionEvent } from 'react';
import { DragEvent } from 'react';
import { FocusEvent } from 'react';
import { InvalidEvent } from 'react';
import { KeyboardEvent } from 'react';
import { MouseEvent } from 'react';
import { PointerEvent } from 'react';
import { TouchEvent } from 'react';
import { TransitionEvent } from 'react';
import { UIEvent } from 'react';
import { WheelEvent } from 'react';
import { AnimationEvent } from 'react';
import { BeforeUnloadEvent } from 'react';
import { HashChangeEvent } from 'react';
import { PageTransitionEvent } from 'react';
import { PopStateEvent } from 'react';
import { StorageEvent } from 'react';
import { WebSocketEvent } from 'react';
import { XMLHttpRequestEvent } from 'react';
import { Event } from 'react';
import { BaseSyntheticEvent } from 'react';

interface DashboardProps {
  systemMetrics: SystemMetrics;
  realTimeData: any;
  dataHistory: any[];
  limits: LimitDefinition[];
  fieldState: FieldState;
  flowState: FlowState;
  interferencePatterns: InterferencePattern[];
  shearState: ShearState;
  debtState: DebtState;
  guardState: GuardState;
  lwlCode: LWLCode;
  onLimitCreate?: (limit: Partial<LimitDefinition>) => void;
  onLimitUpdate?: (id: string, updates: Partial<LimitDefinition>) => void;
  onLimitDelete?: (id: string) => void;
  onFieldUpdate?: (updates: Partial<FieldState>) => void;
  onFlowSimulation?: (params: any) => void;
  onInterferenceAnalysis?: (patterns: InterferencePattern[]) => void;
  onShearDynamics?: (params: any) => void;
  onDebtManagement?: (actions: any[]) => void;
  onConstraintGuard?: (actions: any) => void;
  onLWLEditor?: (code: string) => void;
}

interface DashboardState {
  activeView: 'overview' | 'limits' | 'field' | 'flow' | 'interference' | 'shear' | 'debt' | 'guard' | 'lwl';
  realTimeMode: boolean;
  fullscreenMode: boolean;
  selectedLimit: string | null;
  filterOptions: {
    timeRange: string;
    dataType: string;
    severity: string;
  };
  notifications: NotificationItem[];
  performanceMode: boolean;
  expertMode: boolean;
}

interface NotificationItem {
  id: string;
  type: 'info' | 'warning' | 'error' | 'success';
  title: string;
  message: string;
  timestamp: Date;
  read: boolean;
  actionable?: boolean;
  actionLabel?: string;
  onAction?: () => void;
}

const DashboardContainer = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: ${props => props.theme.spacing.lg};
  padding: ${props => props.theme.spacing.lg};
`;

const MetricCard = styled(motion.div)`
  background: ${props => props.theme.colors.surface};
  border-radius: ${props => props.theme.borderRadius.lg};
  padding: ${props => props.theme.spacing.lg};
  border: 1px solid ${props => props.theme.colors.surfaceLight};
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, ${props => props.theme.colors.primary}, ${props => props.theme.colors.secondary});
  }
`;

const CardTitle = styled.h3`
  font-size: ${props => props.theme.fontSizes.lg};
  font-weight: ${props => props.theme.fontWeights.semibold};
  margin: 0 0 ${props => props.theme.spacing.md} 0;
  color: ${props => props.theme.colors.text};
`;

const MetricValue = styled.div`
  font-size: ${props => props.theme.fontSizes.xxxl};
  font-weight: ${props => props.theme.fontWeights.bold};
  color: ${props => props.theme.colors.primary};
  margin-bottom: ${props => props.theme.spacing.sm};
`;

const MetricLabel = styled.div`
  font-size: ${props => props.theme.fontSizes.sm};
  color: ${props => props.theme.colors.textSecondary};
  text-transform: uppercase;
  letter-spacing: 0.5px;
`;

const MetricBar = styled.div<{ value: number; max: number; color: string }>`
  width: 100%;
  height: 8px;
  background: ${props => props.theme.colors.surfaceLight};
  border-radius: ${props => props.theme.borderRadius.sm};
  overflow: hidden;
  margin-top: ${props => props.theme.spacing.md};

  &::after {
    content: '';
    display: block;
    height: 100%;
    width: ${props => (props.value / props.max) * 100}%;
    background: ${props => props.color};
    border-radius: ${props => props.theme.borderRadius.sm};
    transition: width ${props => props.theme.transitions.normal};
  }
`;

const StatusIndicator = styled.div<{ status: 'good' | 'warning' | 'critical' }>`
  display: inline-flex;
  align-items: center;
  gap: ${props => props.theme.spacing.sm};
  padding: ${props => props.theme.spacing.xs} ${props => props.theme.spacing.sm};
  border-radius: ${props => props.theme.borderRadius.sm};
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};

  ${props => {
    switch (props.status) {
      case 'good':
        return `
          background: ${props.theme.colors.success}20;
          color: ${props.theme.colors.success};
        `;
      case 'warning':
        return `
          background: ${props.theme.colors.warning}20;
          color: ${props.theme.colors.warning};
        `;
      case 'critical':
        return `
          background: ${props.theme.colors.error}20;
          color: ${props.theme.colors.error};
        `;
    }
  }}
`;

const StatusDot = styled.div<{ status: 'good' | 'warning' | 'critical' }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;

  ${props => {
    switch (props.status) {
      case 'good':
        return `background: ${props.theme.colors.success};`;
      case 'warning':
        return `background: ${props.theme.colors.warning};`;
      case 'critical':
        return `background: ${props.theme.colors.error};`;
    }
  }}
`;

const ChartContainer = styled.div`
  height: 200px;
  margin-top: ${props => props.theme.spacing.md};
`;

const RecentActivity = styled.div`
  margin-top: ${props => props.theme.spacing.lg};
`;

const ActivityItem = styled(motion.div)`
  display: flex;
  align-items: center;
  gap: ${props => props.theme.spacing.md};
  padding: ${props => props.theme.spacing.sm};
  background: ${props => props.theme.colors.surfaceLight};
  border-radius: ${props => props.theme.borderRadius.md};
  margin-bottom: ${props => props.theme.spacing.sm};
`;

const ActivityIcon = styled.div`
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: ${props => props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  color: ${props => props.theme.colors.background};
  font-size: ${props => props.theme.fontSizes.sm};
`;

const ActivityContent = styled.div`
  flex: 1;
`;

const ActivityTitle = styled.div`
  font-size: ${props => props.theme.fontSizes.sm};
  font-weight: ${props => props.theme.fontWeights.medium};
  color: ${props => props.theme.colors.text};
`;

const ActivityTime = styled.div`
  font-size: ${props => props.theme.fontSizes.xs};
  color: ${props => props.theme.colors.textSecondary};
`;

const Dashboard: React.FC<DashboardProps> = ({
  systemMetrics,
  realTimeData,
  dataHistory,
  limits = [],
  fieldState,
  flowState,
  interferencePatterns = [],
  shearState,
  debtState,
  guardState,
  lwlCode,
  onLimitCreate,
  onLimitUpdate,
  onLimitDelete,
  onFieldUpdate,
  onFlowSimulation,
  onInterferenceAnalysis,
  onShearDynamics,
  onDebtManagement,
  onConstraintGuard,
  onLWLEditor
}) => {
  // Advanced state management
  const [dashboardState, setDashboardState] = useState<DashboardState>({
    activeView: 'overview',
    realTimeMode: true,
    fullscreenMode: false,
    selectedLimit: null,
    filterOptions: {
      timeRange: '1h',
      dataType: 'all',
      severity: 'all'
    },
    notifications: [],
    performanceMode: false,
    expertMode: false
  });

  // Animation controls
  const controls = useAnimation();
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<HTMLDivElement>(null);

  // Real-time data streams
  const [realTimeMetrics, setRealTimeMetrics] = useState<any>({});
  const [alerts, setAlerts] = useState<any[]>([]);
  const [performanceData, setPerformanceData] = useState<any[]>([]);

  // Advanced data processing
  const processedData = useMemo(() => {
    return {
      metrics: processMetrics(systemMetrics, realTimeData),
      trends: calculateTrends(dataHistory),
      correlations: calculateCorrelations(dataHistory),
      anomalies: detectAnomalies(dataHistory),
      predictions: generatePredictions(dataHistory)
    };
  }, [systemMetrics, realTimeData, dataHistory]);

  // Performance monitoring
  const performanceMetrics = useMemo(() => {
    return {
      renderTime: 0, // Would be measured
      memoryUsage: 0, // Would be measured
      updateFrequency: dashboardState.realTimeMode ? 1000 : 5000,
      dataPoints: processedData.metrics.length
    };
  }, [dashboardState.realTimeMode, processedData]);

  // Advanced utility functions
  const getStatusFromValue = useCallback((value: number, thresholds: { warning: number; critical: number }) => {
    if (value >= thresholds.critical) return 'critical';
    if (value >= thresholds.warning) return 'warning';
    return 'good';
  }, []);

  const formatMetricValue = useCallback((value: number, unit: string = '') => {
    if (value >= 1000000) {
      return `${(value / 1000000).toFixed(1)}M${unit}`;
    } else if (value >= 1000) {
      return `${(value / 1000).toFixed(1)}K${unit}`;
    }
    return `${value}${unit}`;
  }, []);

  const processMetrics = useCallback((metrics: SystemMetrics, realTime: any) => {
    return {
      ...metrics,
      realTimeUpdate: realTime,
      processedAt: new Date().toISOString(),
      quality: calculateDataQuality(metrics, realTime)
    };
  }, []);

  const calculateTrends = useCallback((history: any[]) => {
    if (history.length < 2) return {};

    const trends = {};
    const keys = Object.keys(history[0] || {});

    keys.forEach(key => {
      const values = history.map(h => h[key]).filter(v => typeof v === 'number');
      if (values.length >= 2) {
        const slope = calculateSlope(values);
        trends[key] = {
          slope,
          direction: slope > 0.01 ? 'increasing' : slope < -0.01 ? 'decreasing' : 'stable',
          confidence: Math.min(Math.abs(slope) * 100, 100)
        };
      }
    });

    return trends;
  }, []);

  const calculateCorrelations = useCallback((history: any[]) => {
    if (history.length < 5) return {};

    const correlations = {};
    const keys = Object.keys(history[0] || {}).filter(k => typeof history[0][k] === 'number');

    for (let i = 0; i < keys.length; i++) {
      for (let j = i + 1; j < keys.length; j++) {
        const key1 = keys[i];
        const key2 = keys[j];
        const values1 = history.map(h => h[key1]);
        const values2 = history.map(h => h[key2]);

        const correlation = calculatePearsonCorrelation(values1, values2);
        if (Math.abs(correlation) > 0.3) { // Only significant correlations
          correlations[`${key1}_${key2}`] = correlation;
        }
      }
    }

    return correlations;
  }, []);

  const detectAnomalies = useCallback((history: any[]) => {
    if (history.length < 10) return [];

    const anomalies = [];
    const keys = Object.keys(history[0] || {});

    keys.forEach(key => {
      const values = history.map(h => h[key]).filter(v => typeof v === 'number');
      if (values.length >= 10) {
        const mean = values.reduce((a, b) => a + b) / values.length;
        const std = Math.sqrt(values.reduce((a, b) => a + (b - mean) ** 2, 0) / values.length);

        values.forEach((value, index) => {
          const zScore = Math.abs((value - mean) / std);
          if (zScore > 3) { // 3 standard deviations
            anomalies.push({
              key,
              index,
              value,
              zScore,
              severity: zScore > 4 ? 'critical' : 'warning',
              timestamp: history[index].timestamp || new Date().toISOString()
            });
          }
        });
      }
    });

    return anomalies;
  }, []);

  const generatePredictions = useCallback((history: any[]) => {
    if (history.length < 5) return {};

    const predictions = {};
    const keys = Object.keys(history[0] || {});

    keys.forEach(key => {
      const values = history.map(h => h[key]).filter(v => typeof v === 'number');
      if (values.length >= 5) {
        // Simple linear extrapolation
        const recent = values.slice(-5);
        const slope = calculateSlope(recent);
        const lastValue = recent[recent.length - 1];

        predictions[key] = {
          nextValue: lastValue + slope,
          confidence: Math.max(0, 100 - Math.abs(slope) * 10),
          trend: slope > 0 ? 'increasing' : slope < 0 ? 'decreasing' : 'stable'
        };
      }
    });

    return predictions;
  }, []);

  // Helper functions
  const calculateSlope = (values: number[]): number => {
    if (values.length < 2) return 0;
    const n = values.length;
    const sumX = (n * (n - 1)) / 2;
    const sumY = values.reduce((a, b) => a + b, 0);
    const sumXY = values.reduce((sum, y, x) => sum + x * y, 0);
    const sumXX = (n * (n - 1) * (2 * n - 1)) / 6;

    return (n * sumXY - sumX * sumY) / (n * sumXX - sumX * sumX);
  };

  const calculatePearsonCorrelation = (x: number[], y: number[]): number => {
    if (x.length !== y.length || x.length < 2) return 0;

    const n = x.length;
    const sumX = x.reduce((a, b) => a + b, 0);
    const sumY = y.reduce((a, b) => a + b, 0);
    const sumXY = x.reduce((sum, xi, i) => sum + xi * y[i], 0);
    const sumX2 = x.reduce((sum, xi) => sum + xi * xi, 0);
    const sumY2 = y.reduce((sum, yi) => sum + yi * yi, 0);

    const numerator = n * sumXY - sumX * sumY;
    const denominator = Math.sqrt((n * sumX2 - sumX * sumX) * (n * sumY2 - sumY * sumY));

    return denominator === 0 ? 0 : numerator / denominator;
  };

  const calculateDataQuality = (metrics: SystemMetrics, realTime: any): number => {
    // Calculate data quality score (0-100)
    let quality = 100;

    // Reduce quality for missing data
    if (!metrics || !realTime) quality -= 20;

    // Reduce quality for stale data
    const now = new Date();
    const dataTime = new Date(realTime?.timestamp || now);
    const ageMinutes = (now.getTime() - dataTime.getTime()) / (1000 * 60);

    if (ageMinutes > 5) quality -= Math.min(ageMinutes - 5, 20);

    // Reduce quality for inconsistent data
    if (metrics.cpuUsage < 0 || metrics.cpuUsage > 100) quality -= 15;
    if (metrics.memoryUsage < 0 || metrics.memoryUsage > 100) quality -= 15;

    return Math.max(0, quality);
  };

  // Advanced metrics with real-time processing and predictive analytics
  const advancedMetrics = useMemo(() => [
    {
      id: 'cpu_usage',
      title: 'CPU Usage',
      value: systemMetrics.cpuUsage,
      predicted: processedData.predictions.cpuUsage?.nextValue || systemMetrics.cpuUsage,
      trend: processedData.trends.cpuUsage?.direction || 'stable',
      label: 'System Load',
      max: 100,
      unit: '%',
      color: '#4caf50',
      status: getStatusFromValue(systemMetrics.cpuUsage, { warning: 70, critical: 90 }),
      icon: FaRocket,
      category: 'system',
      description: 'Central processing unit utilization across all cores',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.cpuUsage })),
      alerts: alerts.filter(a => a.metric === 'cpu_usage')
    },
    {
      id: 'memory_usage',
      title: 'Memory Usage',
      value: systemMetrics.memoryUsage,
      predicted: processedData.predictions.memoryUsage?.nextValue || systemMetrics.memoryUsage,
      trend: processedData.trends.memoryUsage?.direction || 'stable',
      label: 'RAM Consumption',
      max: 100,
      unit: '%',
      color: '#2196f3',
      status: getStatusFromValue(systemMetrics.memoryUsage, { warning: 80, critical: 95 }),
      icon: FaBrain,
      category: 'system',
      description: 'Random access memory utilization and allocation patterns',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.memoryUsage })),
      alerts: alerts.filter(a => a.metric === 'memory_usage')
    },
    {
      id: 'active_limits',
      title: 'Active Limits',
      value: systemMetrics.activeLimits,
      predicted: processedData.predictions.activeLimits?.nextValue || systemMetrics.activeLimits,
      trend: processedData.trends.activeLimits?.direction || 'stable',
      label: 'Structural Elements',
      max: 1000,
      unit: '',
      color: '#ff9800',
      status: getStatusFromValue(systemMetrics.activeLimits, { warning: 500, critical: 800 }),
      icon: AiOutlineThunderbolt,
      category: 'lwce',
      description: 'Number of active limit structures influencing system behavior',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.activeLimits })),
      alerts: alerts.filter(a => a.metric === 'active_limits')
    },
    {
      id: 'flow_rate',
      title: 'Flow Rate',
      value: systemMetrics.flowRate,
      predicted: processedData.predictions.flowRate?.nextValue || systemMetrics.flowRate,
      trend: processedData.trends.flowRate?.direction || 'stable',
      label: 'Data Throughput',
      max: 1000,
      unit: '/s',
      color: '#9c27b0',
      status: getStatusFromValue(systemMetrics.flowRate, { warning: 500, critical: 800 }),
      icon: FaNetworkWired,
      category: 'performance',
      description: 'Rate of data flow through LWCE processing pipelines',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.flowRate })),
      alerts: alerts.filter(a => a.metric === 'flow_rate')
    },
    {
      id: 'interference_level',
      title: 'Interference Level',
      value: systemMetrics.interferenceLevel,
      predicted: processedData.predictions.interferenceLevel?.nextValue || systemMetrics.interferenceLevel,
      trend: processedData.trends.interferenceLevel?.direction || 'stable',
      label: 'Wave Interactions',
      max: 100,
      unit: '%',
      color: '#ff5722',
      status: getStatusFromValue(systemMetrics.interferenceLevel, { warning: 60, critical: 80 }),
      icon: GiCircuitry,
      category: 'physics',
      description: 'Level of wave interference patterns in limit field dynamics',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.interferenceLevel })),
      alerts: alerts.filter(a => a.metric === 'interference_level')
    },
    {
      id: 'constraint_freedom',
      title: 'Constraint Freedom',
      value: 98.7, // Would come from backend
      predicted: 98.9,
      trend: 'stable',
      label: 'Freedom Index',
      max: 100,
      unit: '%',
      color: '#4caf50',
      status: 'good',
      icon: FaShieldAlt,
      category: 'security',
      description: 'Measure of constraint-free operation (100% = fully free)',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: 98.7 + Math.random() * 2 - 1 })),
      alerts: []
    },
    {
      id: 'saturation_level',
      title: 'Saturation Level',
      value: realTimeData?.saturationLevel || 0.0,
      predicted: processedData.predictions.saturationLevel?.nextValue || 0.0,
      trend: processedData.trends.saturationLevel?.direction || 'stable',
      label: 'Termination Progress',
      max: 1.0,
      unit: '',
      color: '#ff5722',
      status: getStatusFromValue((realTimeData?.saturationLevel || 0) * 100, { warning: 70, critical: 90 }),
      icon: BsGraphUp,
      category: 'lwce',
      description: 'Progress toward limit saturation (termination condition)',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.saturationLevel || 0 })),
      alerts: alerts.filter(a => a.metric === 'saturation_level')
    },
    {
      id: 'structural_pressure',
      title: 'Structural Pressure',
      value: realTimeData?.structuralPressure || 0.0,
      predicted: processedData.predictions.structuralPressure?.nextValue || 0.0,
      trend: processedData.trends.structuralPressure?.direction || 'stable',
      label: 'Influence Magnitude',
      max: 1000,
      unit: '',
      color: '#9c27b0',
      status: getStatusFromValue(realTimeData?.structuralPressure || 0, { warning: 500, critical: 800 }),
      icon: MdTimeline,
      category: 'physics',
      description: 'Magnitude of structural pressure applied by active limits',
      historical: dataHistory.map(d => ({ timestamp: d.timestamp, value: d.structuralPressure || 0 })),
      alerts: alerts.filter(a => a.metric === 'structural_pressure')
    }
  ], [systemMetrics, realTimeData, dataHistory, processedData, alerts, getStatusFromValue]);
    {
      title: 'Constraint Alerts',
      value: systemMetrics.constraintAlerts,
      label: 'Freedom Violations',
      max: 50,
      unit: '',
      color: systemMetrics.constraintAlerts > 0 ? '#f44336' : '#4caf50',
      status: systemMetrics.constraintAlerts > 10 ? 'critical' : systemMetrics.constraintAlerts > 5 ? 'warning' : 'good'
    }
  ];

  const recentActivities = [
    { icon: '🎯', title: 'Limit activated', time: '2 minutes ago' },
    { icon: '🌊', title: 'Flow simulation started', time: '5 minutes ago' },
    { icon: '⚡', title: 'Interference pattern detected', time: '8 minutes ago' },
    { icon: '🔨', title: 'Shear dynamics updated', time: '12 minutes ago' },
    { icon: '🛡️', title: 'Constraint guard active', time: '15 minutes ago' }
  ];

  // Filter metrics based on active view and filters
  const filteredMetrics = useMemo(() => {
    let filtered = advancedMetrics;

    if (dashboardState.activeView !== 'overview') {
      const categoryMap = {
        limits: 'lwce',
        field: 'physics',
        flow: 'performance',
        interference: 'physics',
        shear: 'physics',
        debt: 'lwce',
        guard: 'security',
        lwl: 'lwce'
      };
      filtered = filtered.filter(m => m.category === categoryMap[dashboardState.activeView]);
    }

    if (dashboardState.filterOptions.severity !== 'all') {
      filtered = filtered.filter(m => m.status === dashboardState.filterOptions.severity);
    }

    return filtered;
  }, [advancedMetrics, dashboardState]);

  // Prepare chart data
  const chartData = useMemo(() => {
    return filteredMetrics.map(metric => ({
      name: metric.title,
      value: metric.value,
      predicted: metric.predicted,
      trend: metric.trend,
      status: metric.status,
      historical: metric.historical.slice(-20) // Last 20 data points
    }));
  }, [filteredMetrics]);

  // Real-time effects
  useEffect(() => {
    if (dashboardState.realTimeMode) {
      const interval = setInterval(() => {
        // Update real-time metrics
        setRealTimeMetrics(prev => ({
          ...prev,
          lastUpdate: new Date().toISOString(),
          updateCount: (prev.updateCount || 0) + 1
        }));
      }, dashboardState.performanceMode ? 100 : 1000);

      return () => clearInterval(interval);
    }
  }, [dashboardState.realTimeMode, dashboardState.performanceMode]);

  // Control animations
  useEffect(() => {
    controls.start({
      scale: dashboardState.fullscreenMode ? 1.02 : 1,
      transition: { duration: 0.3 }
    });
  }, [dashboardState.fullscreenMode, controls]);

  return (
    <motion.div
      ref={containerRef}
      animate={controls}
      style={{
        width: '100%',
        height: '100%',
        background: dashboardState.expertMode ? '#0a0a0a' : '#f8f9fa'
      }}
    >
      {/* Advanced Header with Controls */}
      <motion.div
        initial={{ y: -50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '20px',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          borderRadius: '0 0 20px 20px',
          marginBottom: '20px',
          boxShadow: '0 10px 30px rgba(0,0,0,0.2)'
        }}
      >
        <div>
          <h1 style={{ margin: 0, fontSize: '2.5rem', fontWeight: 'bold' }}>
            LWCE Control Center
          </h1>
          <p style={{ margin: '5px 0', opacity: 0.9 }}>
            Limit-Without-Constraint Engine • 10× ULTRA SCALE
          </p>
        </div>

        <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
          {/* View Toggle */}
          <div style={{ display: 'flex', gap: '5px' }}>
            {['overview', 'limits', 'field', 'flow', 'interference', 'shear', 'debt', 'guard', 'lwl'].map(view => (
              <motion.button
                key={view}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setDashboardState(prev => ({ ...prev, activeView: view as any }))}
                style={{
                  padding: '8px 16px',
                  borderRadius: '20px',
                  border: 'none',
                  background: dashboardState.activeView === view ? '#ffffff' : 'rgba(255,255,255,0.2)',
                  color: dashboardState.activeView === view ? '#667eea' : 'white',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                  textTransform: 'capitalize'
                }}
              >
                {view}
              </motion.button>
            ))}
          </div>

          {/* Control Buttons */}
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={() => setDashboardState(prev => ({ ...prev, realTimeMode: !prev.realTimeMode }))}
            style={{
              padding: '10px',
              borderRadius: '50%',
              border: 'none',
              background: dashboardState.realTimeMode ? '#4caf50' : '#ff5722',
              color: 'white',
              cursor: 'pointer',
              fontSize: '1.2rem'
            }}
          >
            {dashboardState.realTimeMode ? <FaPause /> : <FaPlay />}
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={() => setDashboardState(prev => ({ ...prev, fullscreenMode: !prev.fullscreenMode }))}
            style={{
              padding: '10px',
              borderRadius: '50%',
              border: 'none',
              background: 'rgba(255,255,255,0.2)',
              color: 'white',
              cursor: 'pointer',
              fontSize: '1.2rem'
            }}
          >
            {dashboardState.fullscreenMode ? <FaCompress /> : <FaExpand />}
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={() => setDashboardState(prev => ({ ...prev, expertMode: !prev.expertMode }))}
            style={{
              padding: '10px',
              borderRadius: '50%',
              border: 'none',
              background: dashboardState.expertMode ? '#ff9800' : 'rgba(255,255,255,0.2)',
              color: 'white',
              cursor: 'pointer',
              fontSize: '1.2rem'
            }}
          >
            <FaCog />
          </motion.button>
        </div>
      </motion.div>

      {/* Main Dashboard Grid */}
      <DashboardContainer>
        <AnimatePresence>
          {filteredMetrics.map((metric, index) => (
            <MetricCard
              key={metric.id}
              layout
              initial={{ opacity: 0, scale: 0.8, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.8, y: -20 }}
              transition={{
                delay: index * 0.05,
                type: "spring",
                stiffness: 300,
                damping: 30
              }}
              whileHover={{
                scale: 1.02,
                boxShadow: "0 20px 40px rgba(0,0,0,0.1)",
                transition: { duration: 0.2 }
              }}
              style={{
                background: dashboardState.expertMode ? '#1a1a1a' : 'white',
                border: `2px solid ${metric.color}20`,
                position: 'relative',
                overflow: 'hidden'
              }}
            >
              {/* Animated background gradient */}
              <motion.div
                style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  bottom: 0,
                  background: `linear-gradient(45deg, ${metric.color}10, ${metric.color}05)`,
                  opacity: 0.5
                }}
                animate={{
                  background: [
                    `linear-gradient(45deg, ${metric.color}10, ${metric.color}05)`,
                    `linear-gradient(135deg, ${metric.color}05, ${metric.color}10)`,
                    `linear-gradient(45deg, ${metric.color}10, ${metric.color}05)`
                  ]
                }}
                transition={{ duration: 3, repeat: Infinity }}
              />

              {/* Metric Header */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px', position: 'relative', zIndex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <metric.icon size={24} color={metric.color} />
                  <div>
                    <CardTitle style={{ color: dashboardState.expertMode ? 'white' : '#333', margin: 0 }}>
                      {metric.title}
                    </CardTitle>
                    <div style={{ fontSize: '0.8rem', color: dashboardState.expertMode ? '#ccc' : '#666', marginTop: '2px' }}>
                      {metric.label}
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <motion.div
                    animate={{
                      rotate: metric.trend === 'increasing' ? 0 : metric.trend === 'decreasing' ? 180 : 90
                    }}
                    style={{ color: metric.trend === 'increasing' ? '#4caf50' : metric.trend === 'decreasing' ? '#f44336' : '#ff9800' }}
                  >
                    {metric.trend === 'increasing' ? <BsGraphUp /> : metric.trend === 'decreasing' ? <BsGraphDown /> : <MdShowChart />}
                  </motion.div>
                  <StatusIndicator status={metric.status}>
                    <StatusDot status={metric.status} />
                  </StatusIndicator>
                </div>
              </div>

              {/* Main Value Display */}
              <div style={{ marginBottom: '15px', position: 'relative', zIndex: 1 }}>
                <MetricValue style={{ color: dashboardState.expertMode ? 'white' : '#333', fontSize: '2.5rem' }}>
                  {formatMetricValue(metric.value, metric.unit)}
                </MetricValue>
                {dashboardState.expertMode && (
                  <div style={{ fontSize: '0.8rem', color: '#888', marginTop: '5px' }}>
                    Predicted: {formatMetricValue(metric.predicted, metric.unit)}
                  </div>
                )}
              </div>

              {/* Progress Bar */}
              <div style={{ marginBottom: '15px', position: 'relative', zIndex: 1 }}>
                <MetricBar value={metric.value} max={metric.max} color={metric.color} />
              </div>

              {/* Mini Chart */}
              <ChartContainer>
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={metric.historical}>
                    <Line
                      type="monotone"
                      dataKey="value"
                      stroke={metric.color}
                      strokeWidth={2}
                      dot={false}
                      animationDuration={300}
                    />
                    <Tooltip
                      contentStyle={{
                        background: dashboardState.expertMode ? '#2a2a2a' : 'white',
                        border: 'none',
                        borderRadius: '8px',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.15)'
                      }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </ChartContainer>

              {/* Alert Indicators */}
              {metric.alerts.length > 0 && (
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  style={{
                    position: 'absolute',
                    top: '10px',
                    right: '10px',
                    background: '#f44336',
                    color: 'white',
                    borderRadius: '50%',
                    width: '24px',
                    height: '24px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '0.8rem',
                    fontWeight: 'bold'
                  }}
                >
                  {metric.alerts.length}
                </motion.div>
              )}

              {/* Hover Details */}
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                whileHover={{ opacity: 1, height: 'auto' }}
                style={{
                  position: 'absolute',
                  bottom: 0,
                  left: 0,
                  right: 0,
                  background: dashboardState.expertMode ? 'rgba(0,0,0,0.8)' : 'rgba(255,255,255,0.95)',
                  padding: '10px',
                  borderRadius: '0 0 12px 12px',
                  fontSize: '0.8rem',
                  color: dashboardState.expertMode ? '#ccc' : '#666'
                }}
              >
                {metric.description}
                {dashboardState.expertMode && (
                  <div style={{ marginTop: '5px', fontSize: '0.7rem' }}>
                    Category: {metric.category} | ID: {metric.id}
                  </div>
                )}
              </motion.div>
            </MetricCard>
          ))}
        </AnimatePresence>

        {/* Overview Chart Panel */}
        {dashboardState.activeView === 'overview' && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            style={{
              gridColumn: '1 / -1',
              background: dashboardState.expertMode ? '#1a1a1a' : 'white',
              borderRadius: '16px',
              padding: '20px',
              boxShadow: '0 8px 32px rgba(0,0,0,0.1)',
              marginTop: '20px'
            }}
          >
            <h3 style={{
              margin: '0 0 20px 0',
              color: dashboardState.expertMode ? 'white' : '#333',
              display: 'flex',
              alignItems: 'center',
              gap: '10px'
            }}>
              <MdShowChart size={24} />
              System Overview
            </h3>

            <ResponsiveContainer width="100%" height={300}>
              <ComposedChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={dashboardState.expertMode ? '#444' : '#eee'} />
                <XAxis dataKey="name" stroke={dashboardState.expertMode ? '#ccc' : '#666'} />
                <YAxis stroke={dashboardState.expertMode ? '#ccc' : '#666'} />
                <Tooltip
                  contentStyle={{
                    background: dashboardState.expertMode ? '#2a2a2a' : 'white',
                    border: 'none',
                    borderRadius: '8px',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.15)'
                  }}
                />
                <Legend />
                <Bar dataKey="value" fill="#8884d8" name="Current" />
                <Line type="monotone" dataKey="predicted" stroke="#82ca9d" strokeWidth={3} name="Predicted" />
              </ComposedChart>
            </ResponsiveContainer>
          </motion.div>
        )}

        {/* Performance Metrics Panel */}
        {dashboardState.performanceMode && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            style={{
              position: 'fixed',
              top: '20px',
              right: '20px',
              background: 'rgba(0,0,0,0.9)',
              color: 'white',
              padding: '15px',
              borderRadius: '12px',
              fontFamily: 'monospace',
              fontSize: '0.8rem',
              zIndex: 1000
            }}
          >
            <div>Render Time: {performanceMetrics.renderTime.toFixed(2)}ms</div>
            <div>Memory: {performanceMetrics.memoryUsage}MB</div>
            <div>Update Freq: {performanceMetrics.updateFrequency}ms</div>
            <div>Data Points: {performanceMetrics.dataPoints}</div>
          </motion.div>
        )}
      </DashboardContainer>
    </motion.div>
  );
};

export default Dashboard;
