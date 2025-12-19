import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface DebtState {
  debtData: any;
  visualization: {
    showObligations: boolean;
    showPortfolios: boolean;
    showAmortization: boolean;
  };
  management: {
    consolidation: boolean;
    refinancing: boolean;
    restructuring: boolean;
  };
}

const initialState: DebtState = {
  debtData: null,
  visualization: {
    showObligations: true,
    showPortfolios: true,
    showAmortization: false
  },
  management: {
    consolidation: false,
    refinancing: false,
    restructuring: false
  }
};

const debtSlice = createSlice({
  name: 'debt',
  initialState,
  reducers: {
    setDebtData: (state, action: PayloadAction<any>) => {
      state.debtData = action.payload;
    },
    updateDebtVisualization: (state, action: PayloadAction<Partial<DebtState['visualization']>>) => {
      state.visualization = { ...state.visualization, ...action.payload };
    },
    updateDebtManagement: (state, action: PayloadAction<Partial<DebtState['management']>>) => {
      state.management = { ...state.management, ...action.payload };
    }
  }
});

export const { setDebtData, updateDebtVisualization, updateDebtManagement } = debtSlice.actions;
export default debtSlice.reducer;
