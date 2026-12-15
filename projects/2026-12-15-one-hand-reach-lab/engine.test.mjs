import test from "node:test";
import assert from "node:assert/strict";
import { PROFILES, evaluateAction, evaluateLayout, reachDistance, reachZone, targetPixels, thumbAnchor } from "./engine.mjs";

const settings = { hand: "right", grip: "low", profile: "compact", targetScale: 100 };
const action = { id: "scan", label: "Scan", x: 86, y: 80, size: 13, priority: "primary" };

test("anchors mirror across the screen", () => {
  assert.deepEqual(thumbAnchor("left", "low"), { x: 12, y: 84 });
  assert.deepEqual(thumbAnchor("right", "low"), { x: 88, y: 84 });
});

test("middle grip raises the anchor", () => assert.ok(thumbAnchor("right", "middle").y < thumbAnchor("right", "low").y));
test("unknown hand is rejected", () => assert.throws(() => thumbAnchor("centre", "low"), /hand/));
test("nearby action is comfortable", () => assert.equal(reachZone(action, "right", "low"), "comfortable"));
test("far action requires repositioning", () => assert.equal(reachZone({ x: 10, y: 10 }, "right", "low"), "reposition"));

test("left and right geometry is symmetric", () => {
  assert.equal(reachDistance({ x: 20, y: 70 }, "left", "low"), reachDistance({ x: 80, y: 70 }, "right", "low"));
});

test("target scaling changes the computed pixel size", () => {
  assert.ok(targetPixels(action, PROFILES.compact, 120) > targetPixels(action, PROFILES.compact, 80));
});

test("compact targets are identified", () => {
  const result = evaluateAction({ ...action, size: 8 }, settings);
  assert.equal(result.compactTarget, true);
});

test("layout summary accounts for every action", () => {
  const summary = evaluateLayout([action, { ...action, id: "help", label: "Help", x: 10, y: 10 }], settings);
  assert.equal(summary.total, 2);
  assert.equal(summary.counts.comfortable + summary.counts.stretch + summary.counts.reposition, 2);
});

test("empty layouts are rejected", () => assert.throws(() => evaluateLayout([], settings), /empty/));
