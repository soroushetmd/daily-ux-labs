import {
  advance,
  beginSave,
  createSession,
  keepPlaying,
  resolveSave,
  restoreVerified,
  unsavedMinutes
} from './model.mjs';

let state = createSession();
let pendingTimer = null;
const log = [];

const elements = {
  progress: document.querySelector('#progress'),
  verified: document.querySelector('#verified'),
  unsaved: document.querySelector('#unsaved'),
  status: document.querySelector('#status'),
  message: document.querySelector('#message'),
  save: document.querySelector('#save'),
  advance: document.querySelector('#advance'),
  outcome: document.querySelector('#outcome'),
  recovery: document.querySelector('#recovery'),
  retry: document.querySelector('#retry'),
  restore: document.querySelector('#restore'),
  keep: document.querySelector('#keep'),
  history: document.querySelector('#history')
};

function addLog(text) {
  log.unshift(text);
  log.splice(6);
}

function render() {
  elements.progress.textContent = `${state.progress} min`;
  elements.verified.textContent = `${state.verifiedProgress} min`;
  elements.unsaved.textContent = `${unsavedMinutes(state)} min`;
  elements.status.textContent = state.status;
  elements.status.dataset.status = state.status;
  elements.message.textContent = state.message;
  elements.save.disabled = state.status === 'saving';
  elements.recovery.hidden = state.status !== 'failed';
  elements.history.innerHTML = log.map(item => `<li>${item}</li>`).join('');
}

function finishSave(attemptId, outcome) {
  const before = state;
  state = resolveSave(state, attemptId, outcome, new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
  if (state !== before) addLog(state.message);
  render();
}

function save() {
  state = beginSave(state);
  const attemptId = state.attempt;
  const outcome = elements.outcome.value;
  addLog(`Attempt ${attemptId}: ${state.message}`);
  render();
  clearTimeout(pendingTimer);
  pendingTimer = setTimeout(() => finishSave(attemptId, outcome === 'failure' ? 'failure' : 'success'), outcome === 'slow' ? 2200 : 700);
}

elements.advance.addEventListener('click', () => {
  state = advance(state, 5);
  addLog('Played 5 more minutes.');
  render();
});
elements.save.addEventListener('click', save);
elements.retry.addEventListener('click', save);
elements.restore.addEventListener('click', () => {
  state = restoreVerified(state);
  addLog(state.message);
  render();
});
elements.keep.addEventListener('click', () => {
  state = keepPlaying(state);
  addLog(state.message);
  render();
});

addLog(state.message);
render();
