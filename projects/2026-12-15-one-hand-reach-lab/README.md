# One-Hand Reach Lab

A small HCI review tool by **Soroush Etemadfar** for discussing one-handed mobile reachability before a layout reaches production.

## Problem

Mobile actions can be visually clear yet physically awkward when someone uses one hand, changes grip, or uses a larger device. Static mockups make that trade-off easy to miss. This prototype turns the review into an interactive scenario instead of declaring one universal “safe” layout.

## Interaction

Reviewers can switch the active hand, low or middle grip, compact or large phone, and target scale. The fictional service-app preview updates in place. Each action is classified as **comfortable**, **stretch**, or **grip change**, with a corresponding explanation and target-size marker.

The geometry is intentionally an illustrative model—not clinical evidence, ergonomic certification, or standards-compliance testing. Product teams should validate consequential decisions with representative people and real devices.

## UX decisions

- **Context before score:** hand, grip, and device remain visible so results are not mistaken for universal facts.
- **Explainable categories:** every result includes a recommendation and the model distance instead of only a colour.
- **Priority-aware review:** labels expose whether an awkward action is primary, frequent, or supporting.
- **No fake precision:** three broad zones help teams compare layouts without presenting the model as measured human research.
- **Size and reach stay separate:** the report flags compact targets without claiming that a large target is automatically easy to reach.

## Accessibility

- Semantic headings, fieldset, labels, buttons, navigation, and live summary.
- All controls and preview actions work with a keyboard.
- Visible high-contrast focus treatment.
- Status is expressed with text and border style, not colour alone.
- Responsive single-column layout at narrow widths.
- No animation is required to understand state changes; reduced-motion preferences are respected.

## Stack and architecture

- HTML and CSS for the interface and responsive device preview.
- Vanilla JavaScript modules for rendering and interaction.
- A pure `engine.mjs` module contains geometry, target-size, and summary logic, independent of the DOM.
- Node's built-in test runner verifies the model without external packages.

No production dependencies or network requests are used. The preview content and positions are fictional demonstration data.

## Run

Requirements: a modern browser and Node.js 18 or newer for tests.

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000/projects/2026-12-15-one-hand-reach-lab/` from the repository root.

Run validation from this project folder:

```bash
npm test
npm run check
```

## What I learned

Reachability becomes a more useful design conversation when the tool preserves interaction context and exposes the model behind the label. Separating the calculation engine from the interface also makes assumptions testable and easier to replace if a team later adopts research-backed geometry for its own users and devices.
