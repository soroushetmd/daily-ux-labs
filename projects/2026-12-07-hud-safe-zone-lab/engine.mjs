export const SAMPLE_ELEMENTS = Object.freeze([
  { id: "objective", label: "Objective", x: 50, y: 8, width: 28, height: 7, priority: "critical" },
  { id: "squad", label: "Squad status", x: 12, y: 82, width: 20, height: 15, priority: "critical" },
  { id: "ammo", label: "Ammo", x: 87, y: 86, width: 18, height: 12, priority: "critical" },
  { id: "feed", label: "Event feed", x: 88, y: 16, width: 22, height: 18, priority: "supporting" },
  { id: "prompt", label: "Context prompt", x: 50, y: 91, width: 24, height: 8, priority: "supporting" },
]);

export function safeBounds(marginPercent) {
  if (!Number.isFinite(marginPercent) || marginPercent < 0 || marginPercent >= 50) {
    throw new RangeError("Safe margin must be between 0 and 50 percent");
  }
  return { left: marginPercent, top: marginPercent, right: 100 - marginPercent, bottom: 100 - marginPercent };
}

export function scaledBox(element, textScale = 1) {
  if (!Number.isFinite(textScale) || textScale <= 0) throw new RangeError("Text scale must be positive");
  const growth = 1 + (textScale - 1) * 0.55;
  const width = element.width * growth;
  const height = element.height * growth;
  return {
    left: element.x - width / 2,
    top: element.y - height / 2,
    right: element.x + width / 2,
    bottom: element.y + height / 2,
    width,
    height,
  };
}

export function evaluateElement(element, marginPercent, textScale = 1) {
  const safe = safeBounds(marginPercent);
  const box = scaledBox(element, textScale);
  const sides = [];
  if (box.left < safe.left) sides.push("left");
  if (box.right > safe.right) sides.push("right");
  if (box.top < safe.top) sides.push("top");
  if (box.bottom > safe.bottom) sides.push("bottom");
  return { ...element, box, status: sides.length ? "Review" : "Inside", sides };
}

export function boxesOverlap(a, b, gap = 1) {
  return !(a.right + gap <= b.left || a.left >= b.right + gap || a.bottom + gap <= b.top || a.top >= b.bottom + gap);
}

export function evaluateLayout(elements, marginPercent, textScale = 1) {
  if (!Array.isArray(elements) || elements.length === 0) throw new TypeError("At least one HUD element is required");
  const results = elements.map((element) => evaluateElement(element, marginPercent, textScale));
  const collisions = [];
  for (let first = 0; first < results.length; first += 1) {
    for (let second = first + 1; second < results.length; second += 1) {
      if (boxesOverlap(results[first].box, results[second].box)) {
        collisions.push([results[first].id, results[second].id]);
      }
    }
  }
  return {
    results,
    collisions,
    summary: {
      inside: results.filter((item) => item.status === "Inside").length,
      review: results.filter((item) => item.status === "Review").length,
      collisions: collisions.length,
    },
  };
}
