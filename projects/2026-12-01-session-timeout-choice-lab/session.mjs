export function createSession({ duration = 90, warningAt = 30, draft = '' } = {}) {
  if (!Number.isInteger(duration) || duration < 1) throw new RangeError('Duration must be a positive integer.');
  if (!Number.isInteger(warningAt) || warningAt < 1 || warningAt >= duration) throw new RangeError('Warning threshold must be below duration.');
  return { duration, warningAt, remaining: duration, status: 'active', draft, extensions: 0, recovered: false };
}

function requireState(state) {
  if (!state || !Number.isInteger(state.remaining) || typeof state.draft !== 'string') throw new TypeError('Valid session state required.');
}

export function tick(state, seconds = 1) {
  requireState(state);
  if (!Number.isInteger(seconds) || seconds < 1) throw new RangeError('Tick must be a positive integer.');
  if (!['active', 'warning'].includes(state.status)) return state;
  const remaining = Math.max(0, state.remaining - seconds);
  const status = remaining === 0 ? 'expired' : remaining <= state.warningAt ? 'warning' : 'active';
  return { ...state, remaining, status };
}

export function extend(state, seconds = 60) {
  requireState(state);
  if (!Number.isInteger(seconds) || seconds < 1) throw new RangeError('Extension must be a positive integer.');
  if (!['active', 'warning'].includes(state.status)) return state;
  return { ...state, remaining: state.remaining + seconds, duration: state.duration + seconds, status: 'active', extensions: state.extensions + 1 };
}

export function updateDraft(state, draft) {
  requireState(state);
  if (typeof draft !== 'string') throw new TypeError('Draft must be text.');
  return { ...state, draft };
}

export function endSession(state) {
  requireState(state);
  if (state.status === 'ended') return state;
  return { ...state, status: 'ended', remaining: 0 };
}

export function recover(state, seconds = 60) {
  requireState(state);
  if (state.status !== 'expired') return state;
  if (!Number.isInteger(seconds) || seconds < 1) throw new RangeError('Recovery duration must be positive.');
  return { ...state, duration: seconds, remaining: seconds, status: 'active', recovered: true };
}

export function progress(state) {
  requireState(state);
  return Math.round((state.remaining / state.duration) * 100);
}

export function formatTime(seconds) {
  if (!Number.isInteger(seconds) || seconds < 0) throw new RangeError('Seconds must be a non-negative integer.');
  const minutes = Math.floor(seconds / 60);
  return `${minutes}:${String(seconds % 60).padStart(2, '0')}`;
}
