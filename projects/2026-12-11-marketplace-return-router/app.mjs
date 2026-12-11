import { routeReturn } from "./engine.mjs";

const form = document.querySelector("form");
const output = document.querySelector("#route-output");
const announcement = document.querySelector("#announcement");

function makeList(items, ordered = false) {
  const list = document.createElement(ordered ? "ol" : "ul");
  list.replaceChildren(...items.map((item) => {
    const row = document.createElement("li");
    row.textContent = item;
    return row;
  }));
  return list;
}

function render() {
  const values = new FormData(form);
  const result = routeReturn({
    channel: values.get("channel"),
    issue: values.get("issue"),
    days: Number(values.get("days")),
    response: values.get("response"),
  });

  output.querySelector("#status").textContent = result.status;
  output.querySelector("#owner").textContent = result.owner;
  output.querySelector("#action").textContent = result.action;
  output.querySelector("#facts").replaceChildren(...Object.entries(result.facts).map(([label, value]) => {
    const wrapper = document.createElement("div");
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = value;
    wrapper.append(term, detail);
    return wrapper;
  }));
  output.querySelector("#path").replaceWith(Object.assign(makeList(result.path, true), { id: "path", className: "path" }));
  output.querySelector("#evidence").replaceWith(Object.assign(makeList(result.evidence), { id: "evidence", className: "evidence" }));
  announcement.textContent = `Route updated. ${result.status}. Next owner: ${result.owner}.`;
}

form.addEventListener("input", render);
form.addEventListener("change", render);
render();
