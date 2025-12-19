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
