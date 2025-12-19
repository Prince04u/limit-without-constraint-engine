/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * UI Redux Slice
 * ==============
 *
 * Redux slice for managing LWCE frontend UI state.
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
export enum ViewType {
  DASHBOARD = 'dashboard',
  LIMITS = 'limits',
  FIELD = 'field',
  FLOW = 'flow',
  INTERFERENCE = 'interference',
  SHEAR = 'shear',
  DEBT = 'debt',
  GUARD = 'guard',
  LWL = 'lwl',
  MONITORING = 'monitoring'
}

export enum ThemeMode {
  DARK = 'dark',
  LIGHT = 'light',
  AUTO = 'auto'
}

export enum LayoutMode {
  COMPACT = 'compact',
  COMFORTABLE = 'comfortable',
  EXPANDED = 'expanded'
}

export interface NotificationItem {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
  timestamp: number;
  autoClose?: boolean;
  duration?: number;
}

export interface DialogState {
  id: string;
  type: 'modal' | 'drawer' | 'popover';
  title: string;
  content: any;
  visible: boolean;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  position?: 'center' | 'top' | 'bottom' | 'left' | 'right';
}

export interface UIState {
  currentView: ViewType;
  sidebarCollapsed: boolean;
  theme: ThemeMode;
  layout: LayoutMode;
  notifications: NotificationItem[];
  dialogs: DialogState[];
  loadingStates: Record<string, boolean>;
  errorStates: Record<string, string | null>;
  preferences: {
    autoSave: boolean;
    realTimeUpdates: boolean;
    soundEnabled: boolean;
    animationEnabled: boolean;
    compactMode: boolean;
  };
  lastInteraction: number;
  viewportSize: {
    width: number;
    height: number;
  };
}

// Initial state
const initialState: UIState = {
  currentView: ViewType.DASHBOARD,
  sidebarCollapsed: false,
  theme: ThemeMode.DARK,
  layout: LayoutMode.COMFORTABLE,
  notifications: [],
  dialogs: [],
  loadingStates: {},
  errorStates: {},
  preferences: {
    autoSave: true,
    realTimeUpdates: true,
    soundEnabled: false,
    animationEnabled: true,
    compactMode: false
  },
  lastInteraction: Date.now(),
  viewportSize: {
    width: 1920,
    height: 1080
  }
};

// Slice definition
const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setCurrentView: (state, action: PayloadAction<ViewType>) => {
      state.currentView = action.payload;
      state.lastInteraction = Date.now();
    },

    toggleSidebar: (state) => {
      state.sidebarCollapsed = !state.sidebarCollapsed;
      state.lastInteraction = Date.now();
    },

    setSidebarCollapsed: (state, action: PayloadAction<boolean>) => {
      state.sidebarCollapsed = action.payload;
      state.lastInteraction = Date.now();
    },

    setTheme: (state, action: PayloadAction<ThemeMode>) => {
      state.theme = action.payload;
      state.lastInteraction = Date.now();
    },

    setLayout: (state, action: PayloadAction<LayoutMode>) => {
      state.layout = action.payload;
      state.lastInteraction = Date.now();
    },

    addNotification: (state, action: PayloadAction<Omit<NotificationItem, 'id' | 'timestamp'>>) => {
      const notification: NotificationItem = {
        id: `notification_${Date.now()}_${Math.random()}`,
        timestamp: Date.now(),
        ...action.payload
      };
      state.notifications.push(notification);

      // Keep only last 50 notifications
      if (state.notifications.length > 50) {
        state.notifications = state.notifications.slice(-50);
      }
    },

    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(n => n.id !== action.payload);
    },

    clearNotifications: (state) => {
      state.notifications = [];
    },

    showDialog: (state, action: PayloadAction<Omit<DialogState, 'id' | 'visible'>>) => {
      const dialog: DialogState = {
        id: `dialog_${Date.now()}_${Math.random()}`,
        visible: true,
        ...action.payload
      };
      state.dialogs.push(dialog);
    },

    hideDialog: (state, action: PayloadAction<string>) => {
      state.dialogs = state.dialogs.map(dialog =>
        dialog.id === action.payload ? { ...dialog, visible: false } : dialog
      );
    },

    removeDialog: (state, action: PayloadAction<string>) => {
      state.dialogs = state.dialogs.filter(dialog => dialog.id !== action.payload);
    },

    setLoadingState: (state, action: PayloadAction<{ key: string; loading: boolean }>) => {
      state.loadingStates[action.payload.key] = action.payload.loading;
    },

    setErrorState: (state, action: PayloadAction<{ key: string; error: string | null }>) => {
      state.errorStates[action.payload.key] = action.payload.error;
    },

    clearErrorState: (state, action: PayloadAction<string>) => {
      delete state.errorStates[action.payload.key];
    },

    updatePreferences: (state, action: PayloadAction<Partial<UIState['preferences']>>) => {
      state.preferences = { ...state.preferences, ...action.payload };
      state.lastInteraction = Date.now();
    },

    setViewportSize: (state, action: PayloadAction<{ width: number; height: number }>) => {
      state.viewportSize = action.payload;
    },

    updateLastInteraction: (state) => {
      state.lastInteraction = Date.now();
    },

    resetUIState: (state) => {
      return {
        ...initialState,
        lastInteraction: Date.now()
      };
    },

    bulkUpdateUIState: (state, action: PayloadAction<Partial<UIState>>) => {
      Object.assign(state, action.payload);
      state.lastInteraction = Date.now();
    }
  }
});

// Action creators
export const {
  setCurrentView,
  toggleSidebar,
  setSidebarCollapsed,
  setTheme,
  setLayout,
  addNotification,
  removeNotification,
  clearNotifications,
  showDialog,
  hideDialog,
  removeDialog,
  setLoadingState,
  setErrorState,
  clearErrorState,
  updatePreferences,
  setViewportSize,
  updateLastInteraction,
  resetUIState,
  bulkUpdateUIState
} = uiSlice.actions;

// Selectors
export const selectCurrentView = (state: { ui: UIState }) => state.ui.currentView;
export const selectSidebarCollapsed = (state: { ui: UIState }) => state.ui.sidebarCollapsed;
export const selectTheme = (state: { ui: UIState }) => state.ui.theme;
export const selectLayout = (state: { ui: UIState }) => state.ui.layout;
export const selectNotifications = (state: { ui: UIState }) => state.ui.notifications;
export const selectDialogs = (state: { ui: UIState }) => state.ui.dialogs;
export const selectLoadingStates = (state: { ui: UIState }) => state.ui.loadingStates;
export const selectErrorStates = (state: { ui: UIState }) => state.ui.errorStates;
export const selectPreferences = (state: { ui: UIState }) => state.ui.preferences;
export const selectViewportSize = (state: { ui: UIState }) => state.ui.viewportSize;
export const selectLastInteraction = (state: { ui: UIState }) => state.ui.lastInteraction;

// Computed selectors
export const selectVisibleNotifications = (state: { ui: UIState }) =>
  state.ui.notifications.filter(n => !n.autoClose || Date.now() - n.timestamp < (n.duration || 5000));

export const selectActiveDialogs = (state: { ui: UIState }) =>
  state.ui.dialogs.filter(dialog => dialog.visible);

export const selectIsLoading = (state: { ui: UIState }, key: string) =>
  Boolean(state.ui.loadingStates[key]);

export const selectHasError = (state: { ui: UIState }, key: string) =>
  Boolean(state.ui.errorStates[key]);

export const selectErrorMessage = (state: { ui: UIState }, key: string) =>
  state.ui.errorStates[key];

export const selectIsCompactMode = (state: { ui: UIState }) =>
  state.ui.layout === LayoutMode.COMPACT || state.ui.preferences.compactMode;

export const selectIsDarkTheme = (state: { ui: UIState }) =>
  state.ui.theme === ThemeMode.DARK ||
  (state.ui.theme === ThemeMode.AUTO && window.matchMedia('(prefers-color-scheme: dark)').matches);

export const selectNotificationCount = (state: { ui: UIState }) =>
  state.ui.notifications.length;

export const selectRecentNotifications = (state: { ui: UIState }, count: number = 5) =>
  state.ui.notifications.slice(-count);

export const selectViewportAspectRatio = (state: { ui: UIState }) =>
  state.ui.viewportSize.width / state.ui.viewportSize.height;

export default uiSlice.reducer;
