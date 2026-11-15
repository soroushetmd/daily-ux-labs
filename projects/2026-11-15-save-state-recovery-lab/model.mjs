export function createSession() {
  return {
    progress: 20,
    verifiedProgress: 20,
    verifiedAt: "09:10",
    status: "verified",
    attempt: 0,
    activeAttempt: null,
    message: "Checkpoint verified at minute 20."
  };
}

function requireSession(state) {
  if (!state || !Number.isInteger(state.progress) || !Number.isInteger(state.verifiedProgress)) {
    throw new TypeError("A valid session state is required.");
  }
}

export function advance(state, minutes = 5) {
  requireSession(state);
  if (!Number.isInteger(minutes) || minutes < 1) throw new RangeError("Minutes must be a positive integer.");
  return {
    ...state,
    progress: state.progress + minutes,
    status: state.activeAttempt ? "saving" : "unsaved",
    message: `${minutes} minutes of progress are not yet verified.`
  };
}

export function beginSave(state) {
  requireSession(state);
  const attempt = state.attempt + 1;
  return {
    ...state,
    attempt,
    activeAttempt: { id: attempt, progress: state.progress },
    status: "saving",
    message: `Verifying checkpoint at minute ${state.progress}…`
  };
}

export function resolveSave(state, attemptId, outcome, verifiedAt = "now") {
  requireSession(state);
  if (!Number.isInteger(attemptId)) throw new TypeError("Attempt ID must be an integer.");
  if (!['success', 'failure'].includes(outcome)) throw new RangeError("Outcome must be success or failure.");
  if (!state.activeAttempt || state.activeAttempt.id !== attemptId) return state;

  if (outcome === "failure") {
    return {
      ...state,
      activeAttempt: null,
      status: "failed",
      message: `Save failed. Minute ${state.verifiedProgress} remains the last verified checkpoint.`
    };
  }

  const savedProgress = state.activeAttempt.progress;
  const hasNewerProgress = state.progress > savedProgress;
  return {
    ...state,
    verifiedProgress: savedProgress,
    verifiedAt,
    activeAttempt: null,
    status: hasNewerProgress ? "unsaved" : "verified",
    message: hasNewerProgress
      ? `Minute ${savedProgress} is verified; newer progress is still unsaved.`
      : `Checkpoint verified at minute ${savedProgress}.`
  };
}

export function restoreVerified(state) {
  requireSession(state);
  return {
    ...state,
    progress: state.verifiedProgress,
    activeAttempt: null,
    status: "verified",
    message: `Restored the verified checkpoint at minute ${state.verifiedProgress}.`
  };
}

export function keepPlaying(state) {
  requireSession(state);
  return {
    ...state,
    activeAttempt: null,
    status: state.progress === state.verifiedProgress ? "verified" : "unsaved",
    message: "Continuing without a verified save. Progress may be lost."
  };
}

export function unsavedMinutes(state) {
  requireSession(state);
  return Math.max(0, state.progress - state.verifiedProgress);
}
