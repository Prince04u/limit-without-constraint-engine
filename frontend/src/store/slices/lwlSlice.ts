import { createSlice, PayloadAction } from '@reduxjs/toolkit';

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

const initialState: LWLState = {
  source: '',
  compiled: null,
  errors: [],
  editor: {
    theme: 'dark',
    fontSize: 14,
    wordWrap: true
  },
  compilation: {
    target: 'python',
    autoCompile: true,
    lastCompiled: 0
  }
};

const lwlSlice = createSlice({
  name: 'lwl',
  initialState,
  reducers: {
    setLWLSource: (state, action: PayloadAction<string>) => {
      state.source = action.payload;
    },
    setLWLCompiled: (state, action: PayloadAction<any>) => {
      state.compiled = action.payload;
      state.compilation.lastCompiled = Date.now();
    },
    setLWLErrors: (state, action: PayloadAction<any[]>) => {
      state.errors = action.payload;
    },
    updateLWLEditor: (state, action: PayloadAction<Partial<LWLState['editor']>>) => {
      state.editor = { ...state.editor, ...action.payload };
    },
    updateLWLCompilation: (state, action: PayloadAction<Partial<LWLState['compilation']>>) => {
      state.compilation = { ...state.compilation, ...action.payload };
    },
    clearLWLErrors: (state) => {
      state.errors = [];
    }
  }
});

export const { setLWLSource, setLWLCompiled, setLWLErrors, updateLWLEditor, updateLWLCompilation, clearLWLErrors } = lwlSlice.actions;
export default lwlSlice.reducer;
