import { createSession, endSession, extend, formatTime, progress, recover, tick, updateDraft } from './session.mjs';

let state = createSession({ draft: 'I am applying for the fictional Community Workshop pass because…' });
let timer = null;

const el = {
  timer: document.querySelector('#timer'),
  progress: document.querySelector('#progress'),
  status: document.querySelector('#status'),
  announcement: document.querySelector('#announcement'),
  draft: document.querySelector('#draft'),
  warning: document.querySelector('#warning'),
  expired: document.querySelector('#expired'),
  ended: document.querySelector('#ended'),
  extend: document.querySelector('#extend'),
  advance: document.querySelector('#advance'),
  end: document.querySelector('#end'),
  recover: document.querySelector('#recover'),
  restart: document.querySelector('#restart'),
  preserved: document.querySelector('#preserved'),
  extensionCount: document.querySelector('#extension-count')
};

el.draft.value = state.draft;

function announceTransition(previous, next) {
  if (previous === next) return;
  const messages = {
    warning: `Session warning. ${formatTime(state.remaining)} remains. Extend or end the session.`,
    expired: 'Session expired. Your draft is preserved and can be recovered.',
    active: state.recovered ? 'Draft recovered in a new session.' : 'Session active.',
    ended: 'Session ended by your choice. Your draft remains visible.'
  };
  el.announcement.textContent = messages[next] || '';
}

function render(previous = state.status) {
  el.timer.textContent = formatTime(state.remaining);
  el.progress.value = progress(state);
  el.status.textContent = state.status;
  el.status.dataset.status = state.status;
  el.warning.hidden = state.status !== 'warning';
  el.expired.hidden = state.status !== 'expired';
  el.ended.hidden = state.status !== 'ended';
  el.draft.disabled = ['expired', 'ended'].includes(state.status);
  el.advance.disabled = !['active', 'warning'].includes(state.status);
  el.end.disabled = !['active', 'warning'].includes(state.status);
  el.preserved.textContent = state.draft || 'The draft is empty.';
  el.extensionCount.textContent = String(state.extensions);
  announceTransition(previous, state.status);
}

function move(seconds) {
  const previous = state.status;
  state = tick(state, seconds);
  render(previous);
}

function startTimer() {
  clearInterval(timer);
  timer = setInterval(() => move(1), 1000);
}

el.draft.addEventListener('input', event => { state = updateDraft(state, event.target.value); });
el.advance.addEventListener('click', () => move(10));
el.extend.addEventListener('click', () => {
  const previous = state.status;
  state = extend(state, 60);
  render(previous);
});
el.end.addEventListener('click', () => {
  const previous = state.status;
  state = endSession(state);
  render(previous);
});
el.recover.addEventListener('click', () => {
  const previous = state.status;
  state = recover(state, 60);
  render(previous);
});
el.restart.addEventListener('click', () => {
  const draft = state.draft;
  const previous = state.status;
  state = createSession({ draft });
  el.draft.disabled = false;
  render(previous);
});

render();
startTimer();
