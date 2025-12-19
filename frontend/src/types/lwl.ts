export interface LWLState {
  source: string;
  compiled: any;
  errors: any[];
  editor: {
    theme: string;
    fontSize: number;
    wordWrap: boolean;
  };
  compilation: {
    target: string;
    autoCompile: boolean;
    lastCompiled: number;
  };
}
