import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface FieldState {
  fieldData: any;
  visualization: {
    showDensity: boolean;
    showPressure: boolean;
    colorScheme: string;
    opacity: number;
  };
  dimensions: [number, number, number];
}

const initialState: FieldState = {
  fieldData: null,
  visualization: {
    showDensity: true,
    showPressure: false,
    colorScheme: 'thermal',
    opacity: 0.7
  },
  dimensions: [100, 100, 100]
};

const fieldSlice = createSlice({
  name: 'field',
  initialState,
  reducers: {
    setFieldData: (state, action: PayloadAction<any>) => {
      state.fieldData = action.payload;
    },
    updateFieldVisualization: (state, action: PayloadAction<Partial<FieldState['visualization']>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },
    setFieldDimensions: (state, action: PayloadAction<[number, number, number]>) => {
      state.dimensions = action.payload;
    }
  }
});

export const { setFieldData, updateFieldVisualization, setFieldDimensions } = fieldSlice.actions;
export default fieldSlice.reducer;
