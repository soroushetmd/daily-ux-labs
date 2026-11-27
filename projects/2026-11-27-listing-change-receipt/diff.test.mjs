import test from 'node:test';
import assert from 'node:assert/strict';
import { buildSummary, compareSnapshots, formatValue, impactText, monthlyTotal } from './diff.mjs';

const before = { rent: 2100, mandatoryFees: 0, availableDate: 'Dec 1', leaseTerm: '12 months', pets: 'Cats allowed', parking: 'Included', laundry: 'In unit' };
const after = { ...before, rent: 2195, mandatoryFees: 75, availableDate: 'Dec 15', parking: null };

test('unchanged fields are omitted', () => {
  assert.equal(compareSnapshots(before, before).length, 0);
});

test('changed fields preserve old and new values', () => {
  const rent = compareSnapshots(before, after).find(change => change.key === 'rent');
  assert.equal(rent.before, 2100);
  assert.equal(rent.after, 2195);
});

test('money changes receive a direction', () => {
  assert.equal(compareSnapshots(before, after).find(change => change.key === 'rent').direction, 'increased');
});

test('removed details stay explicit', () => {
  const parking = compareSnapshots(before, after).find(change => change.key === 'parking');
  assert.equal(parking.direction, 'removed');
  assert.match(impactText(parking), /no longer available/i);
});

test('monthly total includes mandatory fees', () => {
  assert.equal(monthlyTotal(after), 2270);
});

test('summary separates material and unchanged fields', () => {
  const summary = buildSummary(before, after, compareSnapshots(before, after));
  assert.deepEqual(summary, { changeCount: 4, materialCount: 3, totalDelta: 170, unchangedCount: 3 });
});

test('money formatting uses Canadian dollars', () => {
  assert.match(formatValue(2195, 'money'), /2,195/);
});

test('missing snapshots are rejected', () => {
  assert.throws(() => compareSnapshots(null, after), TypeError);
});
