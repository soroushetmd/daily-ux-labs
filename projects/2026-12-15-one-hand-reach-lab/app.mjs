import { PROFILES, evaluateLayout } from "./engine.mjs";

const actions = [
  { id: "search", label: "Search", x: 33, y: 15, size: 11, priority: "Frequent" },
  { id: "profile", label: "Profile", x: 88, y: 14, size: 10, priority: "Supporting" },
  { id: "help", label: "Help", x: 17, y: 72, size: 11, priority: "Supporting" },
  { id: "scan", label: "Scan document", x: 78, y: 72, size: 14, priority: "Primary" },
  { id: "home", label: "Home", x: 14, y: 93, size: 12, priority: "Frequent" },
  { id: "requests", label: "Requests", x: 50, y: 93, size: 12, priority: "Frequent" },
  { id: "saved", label: "Saved", x: 86, y: 93, size: 12, priority: "Supporting" }
];

const controls = {
  hand: [...document.querySelectorAll('[name="hand"]')],
  grip: document.querySelector("#grip"),
  profile: document.querySelector("#profile"),
  scale: document.querySelector("#target-scale")
};
const phone = document.querySelector("#phone");
const summary = document.querySelector("#summary");
const resultList = document.querySelector("#result-list");
const scaleOutput = document.querySelector("#scale-output");

function settings() {
  return {
    hand: controls.hand.find((input) => input.checked).value,
    grip: controls.grip.value,
    profile: controls.profile.value,
    targetScale: Number(controls.scale.value)
  };
}

function labelFor(zone) {
  return zone === "reposition" ? "Grip change" : zone[0].toUpperCase() + zone.slice(1);
}

function render() {
  const current = settings();
  const report = evaluateLayout(actions, current);
  const profile = PROFILES[current.profile];
  scaleOutput.value = `${current.targetScale}%`;
  phone.style.setProperty("--device-ratio", `${profile.height / profile.width}`);
  phone.dataset.hand = current.hand;
  phone.dataset.grip = current.grip;

  for (const result of report.results) {
    const button = document.querySelector(`[data-action="${result.id}"]`);
    button.dataset.zone = result.zone;
    button.style.setProperty("--target-scale", current.targetScale / 100);
    button.setAttribute("aria-describedby", `result-${result.id}`);
  }

  const { counts } = report;
  summary.innerHTML = `
    <div><strong>${counts.comfortable}</strong><span>comfortable</span></div>
    <div><strong>${counts.stretch}</strong><span>stretch</span></div>
    <div><strong>${counts.reposition}</strong><span>grip change</span></div>
    <p>${counts.compactTargets ? `${counts.compactTargets} target${counts.compactTargets === 1 ? " is" : "s are"} under the lab's 44 px review marker.` : "All targets meet the lab's 44 px review marker."}</p>`;

  resultList.innerHTML = report.results
    .sort((a, b) => ({ reposition: 0, stretch: 1, comfortable: 2 })[a.zone] - ({ reposition: 0, stretch: 1, comfortable: 2 })[b.zone])
    .map((result) => `
      <article class="result-card" id="result-${result.id}">
        <div><span class="status ${result.zone}">${labelFor(result.zone)}</span><span class="priority">${result.priority}</span></div>
        <h3>${result.label}</h3>
        <p>${result.recommendation}</p>
        <small>Model distance ${result.distance} · target ${result.pixels} px${result.compactTarget ? " · review size" : ""}</small>
      </article>`).join("");
}

Object.values(controls).flat().forEach((control) => control.addEventListener("input", render));
render();
