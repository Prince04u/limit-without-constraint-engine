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
