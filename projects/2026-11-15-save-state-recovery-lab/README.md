# Save State Recovery Lab

A small Game UX prototype for honest checkpoint feedback, failed-save recovery, and race-safe state transitions.

## Problem

Games can display a reassuring “saved” message before storage or sync is verified. If a save fails—or the player keeps progressing while a request is in flight—the interface needs to distinguish current progress from the last recoverable checkpoint.

## Interaction

Play forward in five-minute steps, choose how the next simulated save responds, and save a checkpoint. A failed verification presents three explicit options: retry, restore the last verified state, or continue while accepting disclosed risk. The session log makes every transition inspectable. All session content is fictional.

## UX decisions

- “Verified” is reserved for a successful response, not the start of a request.
- Current, verified, and at-risk progress remain visible at the same time.
- A save captures a snapshot; progress made during verification stays marked unsaved.
- Late responses from older attempts cannot overwrite a newer attempt.
- Recovery choices explain consequences and apply no hidden penalty.
- The prototype boundary states that no real persistence or behavioural measurement occurs.

## Accessibility

The interface uses semantic sections, native buttons, a labelled select, a fieldset for recovery choices, an `aria-live` status message, visible focus, text labels that do not rely on colour, responsive layouts, and reduced-motion support.

## Stack and architecture

- Semantic HTML and responsive CSS
- Vanilla JavaScript ES modules
- Pure immutable state transitions in `model.mjs`
- DOM orchestration isolated in `app.mjs`
- Node's dependency-free test runner
- No packages, network calls, storage, or telemetry

## Run

Requires Node.js 20+ for tests and Python 3 for the optional local server.

```sh
npm test
npm start
```

Then open `http://localhost:8000`. No install step is required.

## What I learned

Save UX is easier to reason about when “current progress,” “attempted snapshot,” and “last verified checkpoint” are separate states. That model also turns failure recovery and out-of-order responses into testable product behaviour instead of incidental UI messages.

Designed and engineered by **Soroush Etemadfar**.
