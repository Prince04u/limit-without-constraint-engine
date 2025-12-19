import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface FlowState {
  flowData: any;
  visualization: {
    showStreams: boolean;
    showChannels: boolean;
    showDynamics: boolean;
    animation: boolean;
  };
  simulation: {
    running: boolean;
    speed: number;
    steps: number;
  };
}

const initialState: FlowState = {
  flowData: null,
  visualization: {
    showStreams: true,
    showChannels: true,
    showDynamics: false,
    animation: true
  },
  simulation: {
    running: false,
    speed: 1.0,
    steps: 100
  }
};

const flowSlice = createSlice({
  name: 'flow',
  initialState,
  reducers: {
    setFlowData: (state, action: PayloadAction<any>) => {
      state.flowData = action.payload;
    },
    updateFlowVisualization: (state, action: PayloadAction<Partial<FlowState['visualization']>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },
    updateFlowSimulation: (state, action: PayloadAction<Partial<FlowState['simulation']>>) => {
      state.simulation = { ...state.simulation, ...action.payload };
    },
    toggleFlowSimulation: (state) => {
      state.simulation.running = !state.simulation.running;
    }
  }
});

export const { setFlowData, updateFlowVisualization, updateFlowSimulation, toggleFlowSimulation } = flowSlice.actions;
export default flowSlice.reducer;
