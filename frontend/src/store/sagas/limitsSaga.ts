import { takeEvery, put, select } from 'redux-saga/effects';
import { updateLimit, bulkUpdateLimits } from '../slices/limitsSlice';

function* handleLimitDataUpdate(action: any) {
  // Handle real-time limit data updates
  const currentLimits = yield select((state: any) => state.limits.limitDefinitions);

  if (action.payload && typeof action.payload === 'object') {
    const updates: any = {};
    Object.keys(action.payload).forEach(limitName => {
      if (currentLimits[limitName]) {
        updates[limitName] = {
          saturation: action.payload[limitName].saturation || 0,
          active: action.payload[limitName].active || false
        };
      }
    });

    if (Object.keys(updates).length > 0) {
      yield put(bulkUpdateLimits(updates));
    }
  }
}

export default function* limitsSaga() {
  yield takeEvery('limits/setLimitData', handleLimitDataUpdate);
}
