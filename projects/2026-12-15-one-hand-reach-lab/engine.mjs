export const PROFILES = Object.freeze({
  compact: Object.freeze({ label: "Compact phone", width: 360, height: 780 }),
  large: Object.freeze({ label: "Large phone", width: 430, height: 932 })
});

const LIMITS = Object.freeze({ comfortable: 32, stretch: 52 });

function requireChoice(value, choices, name) {
  if (!choices.includes(value)) throw new TypeError(`${name} must be ${choices.join(" or ")}`);
}

export function thumbAnchor(hand, grip) {
  requireChoice(hand, ["left", "right"], "hand");
  requireChoice(grip, ["low", "middle"], "grip");
  return { x: hand === "left" ? 12 : 88, y: grip === "low" ? 84 : 68 };
}

export function reachDistance(point, hand = "right", grip = "low") {
  if (!point || !Number.isFinite(point.x) || !Number.isFinite(point.y)) {
    throw new TypeError("point needs finite x and y percentages");
  }
  const anchor = thumbAnchor(hand, grip);
  const dx = (point.x - anchor.x) * 1.12;
  const dy = point.y - anchor.y;
  return Math.hypot(dx, dy);
}

export function reachZone(point, hand = "right", grip = "low") {
  const distance = reachDistance(point, hand, grip);
  if (distance <= LIMITS.comfortable) return "comfortable";
  if (distance <= LIMITS.stretch) return "stretch";
  return "reposition";
}

export function targetPixels(action, profile, targetScale = 100) {
  if (!action || !Number.isFinite(action.size)) throw new TypeError("action needs a finite size");
  if (!profile || !Number.isFinite(profile.width)) throw new TypeError("profile needs a finite width");
  if (!Number.isFinite(targetScale) || targetScale <= 0) throw new TypeError("targetScale must be positive");
  return Math.round(profile.width * (action.size / 100) * (targetScale / 100));
}

export function evaluateAction(action, settings) {
  if (!action?.id || !action?.label) throw new TypeError("action needs id and label");
  const profile = PROFILES[settings.profile];
  if (!profile) throw new TypeError("unknown profile");
  const zone = reachZone(action, settings.hand, settings.grip);
  const pixels = targetPixels(action, profile, settings.targetScale);
  return {
    ...action,
    zone,
    distance: Math.round(reachDistance(action, settings.hand, settings.grip)),
    pixels,
    compactTarget: pixels < 44,
    recommendation: zone === "reposition"
      ? "Move closer to the active thumb or provide a reachable duplicate action."
      : zone === "stretch"
        ? "Avoid making this the only path for a frequent or time-sensitive task."
        : "Position supports the selected one-handed scenario."
  };
}

export function evaluateLayout(actions, settings) {
  if (!Array.isArray(actions) || actions.length === 0) throw new TypeError("actions cannot be empty");
  const results = actions.map((action) => evaluateAction(action, settings));
  const counts = { comfortable: 0, stretch: 0, reposition: 0, compactTargets: 0 };
  for (const result of results) {
    counts[result.zone] += 1;
    if (result.compactTarget) counts.compactTargets += 1;
  }
  return { results, counts, total: results.length };
}
