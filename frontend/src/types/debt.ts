export interface DebtState {
  debtData: any;
  visualization: {
    showObligations: boolean;
    showPortfolios: boolean;
    showAmortization: boolean;
  };
  management: {
    consolidation: boolean;
    refinancing: boolean;
    restructuring: boolean;
  };
}
