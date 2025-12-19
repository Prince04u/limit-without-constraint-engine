/**
 * LIMIT-WITHOUT-CONSTRAINT ENGINE (LWCE)
 * =====================================
 *
 * Root Saga
 * =========
 *
 * Main saga orchestrator for LWCE frontend side effects.
 *
 * ABSOLUTE NON-NEGOTIABLE RULES:
 * • Constraints MUST NOT exist anywhere
 * • No rules, checks, validation, or enforcement
 * • No "allowed / forbidden / denied" logic
 * • Limits influence structure WITHOUT blocking behavior
 * • Any constraint leakage must hard-fail immediately
 *
 * PRIMARY COMPUTATIONAL AXIOM:
 * Limits act as structural pressure, not prohibition.
 * Nothing is ever blocked.
 * Termination occurs only via limit saturation.
 *
 * Author: LWCE Core Team
 * Version: 10× ULTRA SCALE
 */

import { all, fork } from 'redux-saga/effects';

// Import sagas
import systemSaga from './systemSaga';
import uiSaga from './uiSaga';
import limitsSaga from './limitsSaga';
import lwlSaga from './lwlSaga';

export default function* rootSaga() {
  yield all([
    fork(systemSaga),
    fork(uiSaga),
    fork(limitsSaga),
    fork(lwlSaga)
  ]);
}
