import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface ShearState {
  shearData: any;
  visualization: {
    showForces: boolean;
    showStrain: boolean;
    showDisplacement: boolean;
  };
  analysis: {
    deformation: number;
    stress: number;
    intensity: number;
  };
}

const initialState: ShearState = {
  shearData: null,
  visualization: {
    showForces: true,
    showStrain: true,
    showDisplacement: false
  },
  analysis: {
    deformation: 0,
    stress: 0,
    intensity: 1.0
  }
};

const shearSlice = createSlice({
  name: 'shear',
  initialState,
  reducers: {
    setShearData: (state, action: PayloadAction<any>) => {
      state.shearData = action.payload;
    },
    updateShearVisualization: (state, action: PayloadAction<Partial<ShearState['visualization']>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },
    updateShearAnalysis: (state, action: PayloadAction<Partial<ShearState['analysis']>>) => {
      state.analysis = { ...state.analysis, ...action.payload };
    }
  }
});

export const { setShearData, updateShearVisualization, updateShearAnalysis } = shearSlice.actions;
export default shearSlice.reducer;
