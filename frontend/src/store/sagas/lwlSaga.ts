import { takeEvery, put, select, delay } from 'redux-saga/effects';
import { setLWLCompiled, setLWLErrors } from '../slices/lwlSlice';

function* handleLWLCompilation(action: any) {
  // Simulate LWL compilation
  yield delay(100); // Simulate compilation time

  const source = action.payload;
  const compilationResult = {
    compiled: { source, timestamp: Date.now() },
    errors: []
  };

  yield put(setLWLCompiled(compilationResult.compiled));
  yield put(setLWLErrors(compilationResult.errors));
}

export default function* lwlSaga() {
  yield takeEvery('lwl/compile', handleLWLCompilation);
}
