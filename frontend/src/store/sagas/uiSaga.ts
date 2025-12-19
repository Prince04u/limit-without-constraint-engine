import { takeEvery, put, delay } from 'redux-saga/effects';
import { removeNotification } from '../slices/uiSlice';

function* handleNotificationTimeout(action: any) {
  if (action.payload.autoClose) {
    yield delay(action.payload.duration || 5000);
    yield put(removeNotification(action.payload.id));
  }
}

export default function* uiSaga() {
  yield takeEvery('ui/addNotification', handleNotificationTimeout);
}
