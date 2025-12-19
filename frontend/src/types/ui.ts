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
