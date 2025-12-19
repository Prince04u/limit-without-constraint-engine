/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Redux Store Configuration
 * =========================
 *
 * Main Redux store configuration for LWCE frontend application.
 * Integrates all slices and middleware for state management.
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

import { configureStore } from '@reduxjs/toolkit';
import { combineReducers } from 'redux';
import { createLogger } from 'redux-logger';
import createSagaMiddleware from 'redux-saga';

// Import slices
import systemSlice from './slices/systemSlice';
import uiSlice from './slices/uiSlice';
import limitsSlice from './slices/limitsSlice';
import fieldSlice from './slices/fieldSlice';
import flowSlice from './slices/flowSlice';
import interferenceSlice from './slices/interferenceSlice';
import shearSlice from './slices/shearSlice';
import debtSlice from './slices/debtSlice';
import guardSlice from './slices/guardSlice';
import lwlSlice from './slices/lwlSlice';

// Import sagas
import rootSaga from './sagas';

// Create saga middleware
const sagaMiddleware = createSagaMiddleware();

// Combine reducers
const rootReducer = combineReducers({
  system: systemSlice,
  ui: uiSlice,
  limits: limitsSlice,
  field: fieldSlice,
  flow: flowSlice,
  interference: interferenceSlice,
  shear: shearSlice,
  debt: debtSlice,
  guard: guardSlice,
  lwl: lwlSlice
});

// Middleware configuration
const middleware = [sagaMiddleware];

// Add logger in development
if (process.env.NODE_ENV === 'development') {
  const logger = createLogger({
    collapsed: true,
    predicate: (getState, action) => !action.type.includes('@@redux-form'),
    diff: true
  });
  middleware.push(logger);
}

// Store configuration
export const store = configureStore({
  reducer: rootReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        // Ignore these action types for serializable check
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
        // Ignore these field paths in all actions
        ignoredPaths: ['payload.timestamp', 'meta.timestamp']
      },
      immutableCheck: {
        // Ignore immutable check for large data structures
        ignoredPaths: [
          'limits.limitData',
          'field.fieldData',
          'flow.flowData',
          'interference.interferenceData',
          'shear.shearData',
          'debt.debtData'
        ]
      }
    }).concat(middleware),
  devTools: process.env.NODE_ENV === 'development',
  enhancers: []
});

// Start sagas
sagaMiddleware.run(rootSaga);

// Export types
export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

// Hot reloading for development
if (process.env.NODE_ENV === 'development' && module.hot) {
  module.hot.accept('./slices', () => {
    const newRootReducer = combineReducers({
      system: require('./slices/systemSlice').default,
      ui: require('./slices/uiSlice').default,
      limits: require('./slices/limitsSlice').default,
      field: require('./slices/fieldSlice').default,
      flow: require('./slices/flowSlice').default,
      interference: require('./slices/interferenceSlice').default,
      shear: require('./slices/shearSlice').default,
      debt: require('./slices/debtSlice').default,
      guard: require('./slices/guardSlice').default,
      lwl: require('./slices/lwlSlice').default
    });
    store.replaceReducer(newRootReducer);
  });
}

export default store;
