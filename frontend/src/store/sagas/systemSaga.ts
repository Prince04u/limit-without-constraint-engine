import { takeEvery, put, call, select } from 'redux-saga/effects';
import { setSystemError, setConnectionStatus } from '../slices/systemSlice';

function* handleSystemError(action: any) {
  // Handle system errors
  yield put(setSystemError(action.payload));
}

function* handleConnectionStatus(action: any) {
  // Handle connection status changes
  yield put(setConnectionStatus(action.payload));
}

export default function* systemSaga() {
  yield takeEvery('system/setSystemError', handleSystemError);
  yield takeEvery('system/setConnectionStatus', handleConnectionStatus);
}
