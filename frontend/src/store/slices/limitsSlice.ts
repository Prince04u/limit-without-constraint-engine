/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Limits Redux Slice
 * ==================
 *
 * Redux slice for managing limit visualization and control state.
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

import { createSlice, PayloadAction } from '@reduxjs/toolkit';

// Types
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
  limitData: any; // Real-time limit data from backend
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

// Initial state
const initialState: LimitsState = {
  limitDefinitions: {},
  visualization: {
    showIntensity: true,
    showCurvature: true,
    showSaturation: false,
    colorScheme: 'default',
    opacity: 0.8,
    scale: 1.0,
    animation: true
  },
  interaction: {
    dragMode: false
  },
  limitData: null,
  history: [],
  statistics: {
    totalLimits: 0,
    activeLimits: 0,
    saturatedLimits: 0,
    averageIntensity: 0,
    maxSaturation: 0
  },
  filters: {
    type: 'all',
    intensity: 'all',
    saturation: 'all',
    search: ''
  }
};

// Slice definition
const limitsSlice = createSlice({
  name: 'limits',
  initialState,
  reducers: {
    addLimit: (state, action: PayloadAction<LimitDefinition>) => {
      state.limitDefinitions[action.payload.name] = action.payload;
      state.history.push(action.payload);
      state._updateStatistics();
    },

    updateLimit: (state, action: PayloadAction<{ name: string; updates: Partial<LimitDefinition> }>) => {
      const { name, updates } = action.payload;
      if (state.limitDefinitions[name]) {
        state.limitDefinitions[name] = { ...state.limitDefinitions[name], ...updates };
        state.history.push(state.limitDefinitions[name]);
        state._updateStatistics();
      }
    },

    removeLimit: (state, action: PayloadAction<string>) => {
      if (state.limitDefinitions[action.payload]) {
        delete state.limitDefinitions[action.payload];
        state._updateStatistics();
      }
    },

    setLimitData: (state, action: PayloadAction<any>) => {
      state.limitData = action.payload;
      // Update limit definitions with real-time data
      if (action.payload && typeof action.payload === 'object') {
        Object.keys(action.payload).forEach(limitName => {
          if (state.limitDefinitions[limitName]) {
            const realTimeData = action.payload[limitName];
            state.limitDefinitions[limitName] = {
              ...state.limitDefinitions[limitName],
              saturation: realTimeData.saturation || 0,
              active: realTimeData.active || false
            };
          }
        });
        state._updateStatistics();
      }
    },

    updateVisualization: (state, action: PayloadAction<Partial<LimitVisualization>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },

    setSelectedLimit: (state, action: PayloadAction<string | undefined>) => {
      state.interaction.selectedLimit = action.payload;
    },

    setHoveredLimit: (state, action: PayloadAction<string | undefined>) => {
      state.interaction.hoveredLimit = action.payload;
    },

    setEditingLimit: (state, action: PayloadAction<string | undefined>) => {
      state.interaction.editingLimit = action.payload;
    },

    toggleDragMode: (state) => {
      state.interaction.dragMode = !state.interaction.dragMode;
    },

    setSelectionBounds: (state, action: PayloadAction<LimitInteraction['selectionBounds']>) => {
      state.interaction.selectionBounds = action.payload;
    },

    updateFilters: (state, action: PayloadAction<Partial<LimitsState['filters']>>) => {
      state.filters = { ...state.filters, ...action.payload };
    },

    clearFilters: (state) => {
      state.filters = initialState.filters;
    },

    resetLimitsState: (state) => {
      return {
        ...initialState,
        limitDefinitions: state.limitDefinitions // Preserve limit definitions
      };
    },

    bulkUpdateLimits: (state, action: PayloadAction<Record<string, Partial<LimitDefinition>>>) => {
      Object.entries(action.payload).forEach(([name, updates]) => {
        if (state.limitDefinitions[name]) {
          state.limitDefinitions[name] = { ...state.limitDefinitions[name], ...updates };
        }
      });
      state._updateStatistics();
    }
  }
});

// Helper method for statistics (added to slice)
(limitsSlice as any).caseReducers._updateStatistics = (state: LimitsState) => {
  const definitions = Object.values(state.limitDefinitions);
  state.statistics = {
    totalLimits: definitions.length,
    activeLimits: definitions.filter(l => l.active).length,
    saturatedLimits: definitions.filter(l => l.saturation > 0.8).length,
    averageIntensity: definitions.length > 0
      ? definitions.reduce((sum, l) => sum + (l.intensity || 0), 0) / definitions.length
      : 0,
    maxSaturation: definitions.length > 0
      ? Math.max(...definitions.map(l => l.saturation || 0))
      : 0
  };
};

// Action creators
export const {
  addLimit,
  updateLimit,
  removeLimit,
  setLimitData,
  updateVisualization,
  setSelectedLimit,
  setHoveredLimit,
  setEditingLimit,
  toggleDragMode,
  setSelectionBounds,
  updateFilters,
  clearFilters,
  resetLimitsState,
  bulkUpdateLimits
} = limitsSlice.actions;

// Selectors
export const selectLimitDefinitions = (state: { limits: LimitsState }) => state.limits.limitDefinitions;
export const selectLimitVisualization = (state: { limits: LimitsState }) => state.limits.visualization;
export const selectLimitInteraction = (state: { limits: LimitsState }) => state.limits.interaction;
export const selectLimitData = (state: { limits: LimitsState }) => state.limits.limitData;
export const selectLimitStatistics = (state: { limits: LimitsState }) => state.limits.statistics;
export const selectLimitFilters = (state: { limits: LimitsState }) => state.limits.filters;
export const selectLimitHistory = (state: { limits: LimitsState }) => state.limits.history;

// Computed selectors
export const selectActiveLimits = (state: { limits: LimitsState }) =>
  Object.values(state.limits.limitDefinitions).filter(limit => limit.active);

export const selectSaturatedLimits = (state: { limits: LimitsState }) =>
  Object.values(state.limits.limitDefinitions).filter(limit => limit.saturation > 0.8);

export const selectFilteredLimits = (state: { limits: LimitsState }) => {
  const { limitDefinitions, filters } = state.limits;
  let filtered = Object.values(limitDefinitions);

  // Type filter
  if (filters.type !== 'all') {
    filtered = filtered.filter(limit => limit.type.toLowerCase() === filters.type.toLowerCase());
  }

  // Intensity filter
  if (filters.intensity !== 'all') {
    const intensityMap = { low: [0, 0.33], medium: [0.33, 0.66], high: [0.66, 1.0] };
    const [min, max] = intensityMap[filters.intensity as keyof typeof intensityMap];
    filtered = filtered.filter(limit => {
      const intensity = limit.intensity || 0;
      return intensity >= min && intensity <= max;
    });
  }

  // Saturation filter
  if (filters.saturation !== 'all') {
    const saturationMap = { low: [0, 0.33], medium: [0.33, 0.66], high: [0.66, 1.0] };
    const [min, max] = saturationMap[filters.saturation as keyof typeof saturationMap];
    filtered = filtered.filter(limit => {
      const saturation = limit.saturation || 0;
      return saturation >= min && saturation <= max;
    });
  }

  // Search filter
  if (filters.search) {
    const searchTerm = filters.search.toLowerCase();
    filtered = filtered.filter(limit =>
      limit.name.toLowerCase().includes(searchTerm) ||
      limit.type.toLowerCase().includes(searchTerm)
    );
  }

  return filtered;
};

export const selectSelectedLimit = (state: { limits: LimitsState }) => {
  const selectedName = state.limits.interaction.selectedLimit;
  return selectedName ? state.limits.limitDefinitions[selectedName] : null;
};

export const selectHoveredLimit = (state: { limits: LimitsState }) => {
  const hoveredName = state.limits.interaction.hoveredLimit;
  return hoveredName ? state.limits.limitDefinitions[hoveredName] : null;
};

export const selectEditingLimit = (state: { limits: LimitsState }) => {
  const editingName = state.limits.interaction.editingLimit;
  return editingName ? state.limits.limitDefinitions[editingName] : null;
};

export const selectLimitSaturationLevels = (state: { limits: LimitsState }) => {
  const levels = { low: 0, medium: 0, high: 0, critical: 0 };
  Object.values(state.limits.limitDefinitions).forEach(limit => {
    const saturation = limit.saturation || 0;
    if (saturation < 0.33) levels.low++;
    else if (saturation < 0.66) levels.medium++;
    else if (saturation < 0.9) levels.high++;
    else levels.critical++;
  });
  return levels;
};

export default limitsSlice.reducer;
