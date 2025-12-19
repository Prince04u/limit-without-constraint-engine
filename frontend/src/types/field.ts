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
