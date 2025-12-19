export interface LimitDefinition {
  name: string;
  type: 'LIMIT' | 'SOFTLIMIT';
  properties: Record<string, any>;
  intensity?: number;
  curvature?: number;
  domain?: string;
  active: boolean;
  saturation: number;
}

export interface LimitVisualization {
  showIntensity: boolean;
  showCurvature: boolean;
  showSaturation: boolean;
  colorScheme: 'default' | 'thermal' | 'custom';
  opacity: number;
  scale: number;
  animation: boolean;
}

export interface LimitInteraction {
  selectedLimit?: string;
  hoveredLimit?: string;
  editingLimit?: string;
  dragMode: boolean;
  selectionBounds?: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
}

export interface LimitsState {
  limitDefinitions: Record<string, LimitDefinition>;
  visualization: LimitVisualization;
  interaction: LimitInteraction;
  limitData: any;
  history: LimitDefinition[];
  statistics: {
    totalLimits: number;
    activeLimits: number;
    saturatedLimits: number;
    averageIntensity: number;
    maxSaturation: number;
  };
  filters: {
    type: 'all' | 'LIMIT' | 'SOFTLIMIT';
    intensity: 'all' | 'high' | 'medium' | 'low';
    saturation: 'all' | 'low' | 'medium' | 'high';
    search: string;
  };
}
