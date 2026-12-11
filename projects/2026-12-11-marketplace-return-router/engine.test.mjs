import assert from "node:assert/strict";
import test from "node:test";
import { routeReturn } from "./engine.mjs";

const base = { channel: "marketplace", issue: "damaged", days: 5, response: "not-contacted" };

test("new marketplace issue starts with seller", () => {
  const result = routeReturn(base);
  assert.equal(result.owner, "Marketplace seller");
  assert.equal(result.status, "Contact seller");
});

test("unresponsive marketplace seller escalates to platform", () => {
  const result = routeReturn({ ...base, response: "unresponsive" });
  assert.equal(result.status, "Escalate");
  assert.equal(result.owner, "Marketplace platform");
  assert.ok(result.evidence.includes("Seller contact attempt"));
});

test("direct purchase stays with retailer support", () => {
  const result = routeReturn({ ...base, channel: "direct" });
  assert.equal(result.owner, "Retailer support");
});

test("late route becomes manual review", () => {
  const result = routeReturn({ ...base, days: 31 });
  assert.equal(result.status, "Manual review");
  assert.ok(result.path.includes("Exception review"));
});

test("product issue requests visual evidence", () => {
  const result = routeReturn({ ...base, issue: "wrong-item" });
  assert.ok(result.evidence.includes("Photos of packaging and item"));
});

test("changed mind avoids damage evidence", () => {
  const result = routeReturn({ ...base, issue: "changed-mind" });
  assert.equal(result.evidence.includes("Photos of packaging and item"), false);
});

test("responded seller advances to review", () => {
  const result = routeReturn({ ...base, response: "responded" });
  assert.equal(result.status, "Seller review");
});

test("singular timing label is grammatical", () => {
  assert.equal(routeReturn({ ...base, days: 1 }).facts.timing, "1 day since delivery");
});

test("unsupported values are rejected", () => {
  assert.throws(() => routeReturn({ ...base, channel: "unknown" }), RangeError);
});

test("negative days are rejected", () => {
  assert.throws(() => routeReturn({ ...base, days: -1 }), RangeError);
});
