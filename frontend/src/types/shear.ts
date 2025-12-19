export interface ShearState {
  shearData: any;
  visualization: {
    showForces: boolean;
    showStrain: boolean;
    showDisplacement: boolean;
  };
  analysis: {
    deformation: number;
    stress: number;
    intensity: number;
  };
}
