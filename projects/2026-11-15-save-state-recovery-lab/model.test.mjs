import test from 'node:test';
import assert from 'node:assert/strict';
import {
  advance,
  beginSave,
  createSession,
  keepPlaying,
  resolveSave,
  restoreVerified,
  unsavedMinutes
} from './model.mjs';

test('advancing marks progress as unsaved', () => {
  const state = advance(createSession(), 5);
  assert.equal(state.progress, 25);
  assert.equal(state.status, 'unsaved');
  assert.equal(unsavedMinutes(state), 5);
});

test('a verified response commits the attempted snapshot', () => {
  const saving = beginSave(advance(createSession(), 5));
  const saved = resolveSave(saving, saving.attempt, 'success', '09:20');
  assert.equal(saved.verifiedProgress, 25);
  assert.equal(saved.status, 'verified');
});

test('progress made during a save remains visibly unsaved', () => {
  const saving = beginSave(advance(createSession(), 5));
  const movedOn = advance(saving, 5);
  const saved = resolveSave(movedOn, saving.attempt, 'success');
  assert.equal(saved.verifiedProgress, 25);
  assert.equal(saved.progress, 30);
  assert.equal(saved.status, 'unsaved');
});

test('a stale response cannot overwrite a newer attempt', () => {
  const first = beginSave(advance(createSession(), 5));
  const second = beginSave(advance(first, 5));
  assert.deepEqual(resolveSave(second, first.attempt, 'success'), second);
});

test('failure preserves the last verified checkpoint', () => {
  const saving = beginSave(advance(createSession(), 10));
  const failed = resolveSave(saving, saving.attempt, 'failure');
  assert.equal(failed.verifiedProgress, 20);
  assert.equal(failed.progress, 30);
  assert.equal(failed.status, 'failed');
});

test('restore discards only unverified progress', () => {
  const restored = restoreVerified(advance(createSession(), 10));
  assert.equal(restored.progress, 20);
  assert.equal(restored.status, 'verified');
});

test('keep playing discloses risk without deleting progress', () => {
  const state = keepPlaying(advance(createSession(), 5));
  assert.equal(state.progress, 25);
  assert.equal(state.status, 'unsaved');
  assert.match(state.message, /may be lost/i);
});

test('invalid transitions are rejected', () => {
  assert.throws(() => advance(createSession(), 0), RangeError);
  assert.throws(() => resolveSave(beginSave(createSession()), 1, 'maybe'), RangeError);
});
