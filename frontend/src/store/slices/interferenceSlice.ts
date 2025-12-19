import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface InterferenceState {
  interferenceData: any;
  visualization: {
    showPatterns: boolean;
    showWaves: boolean;
    showResonances: boolean;
  };
  analysis: {
    mode: 'constructive' | 'destructive' | 'complex';
    sensitivity: number;
  };
}

const initialState: InterferenceState = {
  interferenceData: null,
  visualization: {
    showPatterns: true,
    showWaves: true,
    showResonances: false
  },
  analysis: {
    mode: 'constructive',
    sensitivity: 1.0
  }
};

const interferenceSlice = createSlice({
  name: 'interference',
  initialState,
  reducers: {
    setInterferenceData: (state, action: PayloadAction<any>) => {
      state.interferenceData = action.payload;
    },
    updateInterferenceVisualization: (state, action: PayloadAction<Partial<InterferenceState['visualization']>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },
    updateInterferenceAnalysis: (state, action: PayloadAction<Partial<InterferenceState['analysis']>>) => {
      state.analysis = { ...state.analysis, ...action.payload };
    }
  }
});

export const { setInterferenceData, updateInterferenceVisualization, updateInterferenceAnalysis } = interferenceSlice.actions;
export default interferenceSlice.reducer;
