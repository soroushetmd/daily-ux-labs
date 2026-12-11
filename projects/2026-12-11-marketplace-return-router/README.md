# Marketplace Return Router

A dependency-free interactive prototype that turns a fictional return scenario into a clear next action, responsible owner, handoff path, and evidence packet.

## Problem

Marketplace returns can involve a buyer, third-party seller, platform, carrier, and payment provider. Interfaces often expose all of those actors at once without explaining who owns the next step. Users then repeat their story, miss evidence, or escalate before the right handoff.

## Interaction

Choose the purchase channel, issue, days since delivery, and seller response. The router applies a deliberately fictional demonstration policy and immediately explains the next owner, recommended action, path, and evidence. No real company, policy, deadline, law, or entitlement is represented.

## UX decisions

- One next action and one owner appear before supporting detail.
- Facts entered by the user remain visible in a compact receipt.
- Evidence requirements change with the issue instead of using one generic checklist.
- Seller non-response becomes a visible platform handoff for marketplace purchases.
- Safe-window and exception-review routes remain distinct.
- Every output exposes the steps used to reach the recommendation.
- A prominent boundary prevents demonstration rules from resembling legal guidance.

## Accessibility

The form uses native labelled controls and grouped radio buttons. Results are represented with semantic headings, lists, and definition lists; updates are announced with a polite live region. The interface includes visible focus, responsive layouts, strong contrast, and reduced-motion support.

## Stack and architecture

- Semantic HTML and responsive CSS
- Dependency-free JavaScript modules
- Pure routing engine separated from DOM rendering
- Node.js built-in test runner
- No build step, packages, network calls, persistence, telemetry, or third-party assets

## Run

Requires Node.js 18+ for tests. No installation step is needed.

```sh
node --test engine.test.mjs
python3 -m http.server 8000
```

Open `http://localhost:8000`. HTTP serving is recommended because the prototype uses ES modules.

## What I learned

A complex service path feels simpler when ownership and evidence are treated as first-class interface content. Keeping the rule engine separate also makes each handoff testable without coupling policy logic to presentation.

Designed and engineered by **Soroush Etemadfar**.
