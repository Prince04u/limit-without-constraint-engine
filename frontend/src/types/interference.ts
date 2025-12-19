export interface InterferenceState {
  interferenceData: any;
  visualization: {
    showPatterns: boolean;
    showWaves: boolean;
    showResonances: boolean;
  };
  analysis: {
    mode: 'constructive' | 'destructive' | 'complex';
    sensitivity: number;
  };
}
