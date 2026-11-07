import test from "node:test";
import assert from "node:assert/strict";
import { LatestRequestCoordinator, calculateQuote, normalizeQuantity } from "./quote-engine.mjs";

function deferred() { let resolve, reject; const promise = new Promise((res, rej) => { resolve = res; reject = rej; }); return { promise, resolve, reject }; }

test("quote arithmetic is deterministic", () => assert.deepEqual(calculateQuote(3), { quantity: 3, unitPrice: 18.5, total: 55.5 }));
test("quantity validation rejects fractions and bounds", () => { assert.throws(() => normalizeQuantity(0), RangeError); assert.throws(() => normalizeQuantity(2.5), RangeError); assert.throws(() => normalizeQuantity(13), RangeError); });
test("newest response commits when it resolves first", async () => {
  const coordinator = new LatestRequestCoordinator(), first = deferred(), second = deferred(), commits = [];
  const a = coordinator.run(() => first.promise, { onCommit: (value) => commits.push(value) });
  const b = coordinator.run(() => second.promise, { onCommit: (value) => commits.push(value) });
  second.resolve("two items"); first.resolve("one item");
  assert.equal((await b).status, "committed"); assert.equal((await a).status, "stale"); assert.deepEqual(commits, ["two items"]);
});
test("late stale response cannot overwrite a newer commit", async () => {
  const coordinator = new LatestRequestCoordinator(), first = deferred(), second = deferred(); let displayed = "";
  const a = coordinator.run(() => first.promise, { onCommit: (value) => { displayed = value; } });
  const b = coordinator.run(() => second.promise, { onCommit: (value) => { displayed = value; } });
  second.resolve("$37.00 · 2 items"); await b; first.resolve("$18.50 · 1 item"); await a;
  assert.equal(displayed, "$37.00 · 2 items");
});
test("stale failure is ignored", async () => {
  const coordinator = new LatestRequestCoordinator(), first = deferred(), second = deferred(); let errors = 0;
  const a = coordinator.run(() => first.promise, { onError: () => errors++ });
  const b = coordinator.run(() => second.promise); second.resolve("current"); first.reject(new Error("late failure"));
  await Promise.all([a, b]); assert.equal(errors, 0);
});
test("current failure is surfaced", async () => { const coordinator = new LatestRequestCoordinator(); let message = ""; const result = await coordinator.run(async () => { throw new Error("offline"); }, { onError: (error) => { message = error.message; } }); assert.equal(result.status, "failed"); assert.equal(message, "offline"); });
test("cancel invalidates pending work", async () => { const coordinator = new LatestRequestCoordinator(), pending = deferred(); let committed = false; const run = coordinator.run(() => pending.promise, { onCommit: () => { committed = true; } }); coordinator.cancel(); pending.resolve("old"); assert.equal((await run).status, "stale"); assert.equal(committed, false); });
