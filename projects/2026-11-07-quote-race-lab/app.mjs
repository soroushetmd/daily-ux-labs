import { LatestRequestCoordinator, delayedQuote, normalizeQuantity } from "./quote-engine.mjs";

const coordinator = new LatestRequestCoordinator();
const quantity = document.querySelector("#quantity");
const total = document.querySelector("#total");
const itemCount = document.querySelector("#item-count");
const status = document.querySelector("#status");
const events = document.querySelector("#events");
const mode = document.querySelector("#delay-mode");
let eventNumber = 0;

function log(message, kind = "neutral") {
  const row = document.createElement("li");
  row.className = kind;
  row.innerHTML = `<span>${String(++eventNumber).padStart(2, "0")}</span>${message}`;
  events.prepend(row);
  while (events.children.length > 6) events.lastElementChild.remove();
}

function delayFor(value) {
  if (mode.value === "out-of-order") return value === 1 ? 900 : value === 2 ? 180 : 350;
  return 250 + Math.round(Math.random() * 650);
}

async function requestQuote() {
  let count;
  try { count = normalizeQuantity(quantity.value); }
  catch (error) { status.textContent = error.message; quantity.setAttribute("aria-invalid", "true"); return; }
  quantity.removeAttribute("aria-invalid");
  const delay = delayFor(count);
  const result = await coordinator.run(
    ({ signal }) => delayedQuote(count, delay, { signal }),
    {
      onStart: ({ version }) => { status.textContent = `Loading quote for ${count} item${count === 1 ? "" : "s"}…`; log(`Request ${version}: ${count} item${count === 1 ? "" : "s"}, ${delay} ms simulated delay`); },
      onCommit: (quote, { version }) => { total.textContent = `$${quote.total.toFixed(2)}`; itemCount.textContent = `${quote.quantity} item${quote.quantity === 1 ? "" : "s"}`; status.textContent = `Quote updated for ${quote.quantity} item${quote.quantity === 1 ? "" : "s"}.`; log(`Request ${version} committed: $${quote.total.toFixed(2)}`, "committed"); },
      onError: (error, { version }) => { status.textContent = `Quote failed: ${error.message}`; log(`Request ${version} failed`, "failed"); }
    }
  );
  if (result.status === "stale") log(`Request ${result.version} ignored as stale`, "stale");
}

quantity.addEventListener("input", requestQuote);
mode.addEventListener("change", requestQuote);
document.querySelector("#replay").addEventListener("click", async () => {
  mode.value = "out-of-order";
  quantity.value = "1"; requestQuote();
  await new Promise((resolve) => setTimeout(resolve, 60));
  quantity.value = "2"; requestQuote();
});

requestQuote();
