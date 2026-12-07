# HUD Safe-Zone Lab

An interactive, dependency-free Game UX prototype for reviewing a fictional HUD under changing screen shapes, safe margins, and interface text scales.

## Problem

HUDs are often designed around one ideal screenshot. Critical information can cross a safe edge or collide when displays, overscan assumptions, content density, or accessibility settings change. Static mockups make those relationships easy to miss.

## Interaction

Choose a screen shape, increase the safe margin, enlarge interface text, or switch to a critical-only HUD. The preview recomputes every item around its anchor and reports which edges need review. Collision detection remains separate from safe-zone status so one label does not hide another problem. All layout data and content are fictional.

## UX decisions

- Critical and supporting HUD elements can be reviewed together or separately.
- Results name the crossed edge instead of returning a vague pass/fail score.
- Text scaling expands around each anchor to expose layout pressure.
- Safe-zone violations and element collisions are independent signals.
- The preview and a text report present the same state.
- The boundary note prevents a structural prototype from becoming a compliance claim.

## Accessibility

Every control has a visible label and works with a keyboard. Results use explicit text, not colour alone, and updates are announced through a polite live region. The layout is responsive, focus is visible, motion is optional, and the canvas-like preview is backed by a semantic list.

## Stack and architecture

- Semantic HTML, responsive CSS, and JavaScript modules
- Pure geometry and evaluation functions in `engine.mjs`
- Browser orchestration isolated in `app.mjs`
- Node's built-in test runner; no packages or build step
- No network calls, persistence, telemetry, or third-party assets

## Run

Requires Node.js 18+ for tests. No installation step is needed.

```sh
node --test engine.test.mjs
python3 -m http.server 8000
```

Open `http://localhost:8000`. Serving over HTTP is recommended because the prototype uses ES modules.

## What I learned

Responsive HUD review becomes more actionable when the tool identifies the affected edge and keeps collision risk distinct. A visual preview makes the pressure intuitive, while the parallel text report keeps the outcome inspectable and accessible.

Designed and engineered by **Soroush Etemadfar**.
