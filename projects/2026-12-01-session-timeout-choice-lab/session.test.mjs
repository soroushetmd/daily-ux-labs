import test from 'node:test';
import assert from 'node:assert/strict';
import { createSession, endSession, extend, formatTime, progress, recover, tick, updateDraft } from './session.mjs';

test('session starts active with disclosed duration', () => {
  const state = createSession();
  assert.equal(state.status, 'active');
  assert.equal(state.remaining, 90);
});

test('warning begins at the configured threshold', () => {
  assert.equal(tick(createSession(), 60).status, 'warning');
});

test('tick expires without producing negative time', () => {
  const state = tick(createSession(), 100);
  assert.equal(state.status, 'expired');
  assert.equal(state.remaining, 0);
});

test('extension returns warning state to active', () => {
  const state = extend(tick(createSession(), 70));
  assert.equal(state.status, 'active');
  assert.equal(state.remaining, 80);
  assert.equal(state.extensions, 1);
});

test('draft survives expiration', () => {
  const state = tick(updateDraft(createSession(), 'Unsaved application note'), 90);
  assert.equal(state.draft, 'Unsaved application note');
});

test('recovery restores time and preserves draft', () => {
  const expired = tick(updateDraft(createSession(), 'Keep me'), 90);
  const state = recover(expired);
  assert.equal(state.status, 'active');
  assert.equal(state.draft, 'Keep me');
  assert.equal(state.recovered, true);
});

test('ending the session is explicit and final', () => {
  const ended = endSession(createSession());
  assert.equal(ended.status, 'ended');
  assert.equal(tick(ended, 10), ended);
});

test('formatting and progress are deterministic', () => {
  const state = tick(createSession(), 45);
  assert.equal(formatTime(state.remaining), '0:45');
  assert.equal(progress(state), 50);
});

test('invalid configuration is rejected', () => {
  assert.throws(() => createSession({ duration: 30, warningAt: 30 }), RangeError);
  assert.throws(() => tick(createSession(), 0), RangeError);
});
