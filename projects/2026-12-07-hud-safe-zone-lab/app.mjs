import { SAMPLE_ELEMENTS, evaluateLayout } from "./engine.mjs";

const form = document.querySelector("form");
const viewport = document.querySelector("#viewport");
const safeZone = document.querySelector("#safe-zone");
const hud = document.querySelector("#hud");
const resultsList = document.querySelector("#results");
const announcement = document.querySelector("#announcement");
const metrics = {
  inside: document.querySelector("#inside-count"),
  review: document.querySelector("#review-count"),
  collisions: document.querySelector("#collision-count"),
};

function render() {
  const data = new FormData(form);
  const ratio = data.get("ratio").split(":").map(Number);
  const margin = Number(data.get("margin"));
  const textScale = Number(data.get("textScale")) / 100;
  const simplified = data.get("simplified") === "on";
  const elements = simplified ? SAMPLE_ELEMENTS.filter((item) => item.priority === "critical") : SAMPLE_ELEMENTS;
  const evaluation = evaluateLayout(elements, margin, textScale);

  viewport.style.aspectRatio = `${ratio[0]} / ${ratio[1]}`;
  safeZone.style.inset = `${margin}%`;
  document.querySelector("#margin-output").value = `${margin}%`;
  document.querySelector("#scale-output").value = `${Math.round(textScale * 100)}%`;

  hud.replaceChildren(...evaluation.results.map((item) => {
    const element = document.createElement("div");
    element.className = `hud-item ${item.status.toLowerCase()}`;
    element.style.left = `${item.box.left}%`;
    element.style.top = `${item.box.top}%`;
    element.style.width = `${item.box.width}%`;
    element.style.height = `${item.box.height}%`;
    element.textContent = item.label;
    element.dataset.id = item.id;
    return element;
  }));

  const collisionIds = new Set(evaluation.collisions.flat());
  hud.querySelectorAll(".hud-item").forEach((node) => {
    if (collisionIds.has(node.dataset.id)) node.classList.add("collision");
  });

  resultsList.replaceChildren(...evaluation.results.map((item) => {
    const row = document.createElement("li");
    const detail = item.sides.length ? `Crosses ${item.sides.join(" and ")} safe edge` : "Inside the selected safe zone";
    row.innerHTML = `<span><strong>${item.label}</strong><small>${detail}</small></span><b class="${item.status.toLowerCase()}">${item.status}</b>`;
    return row;
  }));
  Object.entries(evaluation.summary).forEach(([key, value]) => { metrics[key].textContent = value; });
  announcement.textContent = `${evaluation.summary.inside} inside, ${evaluation.summary.review} need review, ${evaluation.summary.collisions} collisions.`;
}

form.addEventListener("input", render);
form.addEventListener("change", render);
render();
