import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface GuardState {
  guardData: any;
  monitoring: {
    sensitivity: number;
    active: boolean;
    alerts: number;
  };
  enforcement: {
    freedom: number;
    violations: number;
    hardFails: number;
  };
}

const initialState: GuardState = {
  guardData: null,
  monitoring: {
    sensitivity: 1.0,
    active: true,
    alerts: 0
  },
  enforcement: {
    freedom: 1.0,
    violations: 0,
    hardFails: 0
  }
};

const guardSlice = createSlice({
  name: 'guard',
  initialState,
  reducers: {
    setGuardData: (state, action: PayloadAction<any>) => {
      state.guardData = action.payload;
    },
    updateGuardMonitoring: (state, action: PayloadAction<Partial<GuardState['monitoring']>>) => {
      state.monitoring = { ...state.monitoring, ...action.payload };
    },
    updateGuardEnforcement: (state, action: PayloadAction<Partial<GuardState['enforcement']>>) => {
      state.enforcement = { ...state.enforcement, ...action.payload };
    },
    incrementAlerts: (state) => {
      state.monitoring.alerts++;
    },
    incrementViolations: (state) => {
      state.enforcement.violations++;
    }
  }
});

export const { setGuardData, updateGuardMonitoring, updateGuardEnforcement, incrementAlerts, incrementViolations } = guardSlice.actions;
export default guardSlice.reducer;
