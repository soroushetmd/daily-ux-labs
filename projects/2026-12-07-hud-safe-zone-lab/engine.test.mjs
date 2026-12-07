import assert from "node:assert/strict";
import test from "node:test";
import { SAMPLE_ELEMENTS, boxesOverlap, evaluateElement, evaluateLayout, safeBounds, scaledBox } from "./engine.mjs";

test("safe bounds are symmetrical", () => {
  assert.deepEqual(safeBounds(5), { left: 5, top: 5, right: 95, bottom: 95 });
});

test("invalid margins are rejected", () => {
  assert.throws(() => safeBounds(50), RangeError);
});

test("text scale expands around the anchor", () => {
  const normal = scaledBox(SAMPLE_ELEMENTS[0], 1);
  const large = scaledBox(SAMPLE_ELEMENTS[0], 1.8);
  assert.ok(large.width > normal.width);
  assert.equal((large.left + large.right) / 2, SAMPLE_ELEMENTS[0].x);
});

test("invalid scale is rejected", () => {
  assert.throws(() => scaledBox(SAMPLE_ELEMENTS[0], 0), RangeError);
});

test("edge-crossing element is flagged with its side", () => {
  const result = evaluateElement(SAMPLE_ELEMENTS.find((item) => item.id === "ammo"), 8, 1);
  assert.equal(result.status, "Review");
  assert.ok(result.sides.includes("right"));
});

test("central element stays inside", () => {
  const element = { id: "center", label: "Center", x: 50, y: 50, width: 10, height: 10 };
  assert.equal(evaluateElement(element, 5).status, "Inside");
});

test("overlap detection respects the requested gap", () => {
  assert.equal(boxesOverlap({ left: 0, right: 10, top: 0, bottom: 10 }, { left: 11, right: 20, top: 0, bottom: 10 }), false);
  assert.equal(boxesOverlap({ left: 0, right: 10, top: 0, bottom: 10 }, { left: 10.5, right: 20, top: 0, bottom: 10 }), true);
});

test("layout summary matches evaluated elements", () => {
  const layout = evaluateLayout(SAMPLE_ELEMENTS, 5, 1);
  assert.equal(layout.summary.inside + layout.summary.review, SAMPLE_ELEMENTS.length);
  assert.equal(layout.results.length, 5);
});

test("empty layouts are rejected", () => {
  assert.throws(() => evaluateLayout([], 5), TypeError);
});
