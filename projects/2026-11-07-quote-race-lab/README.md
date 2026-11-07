# Quote Race Lab

A dependency-free interactive prototype that prevents out-of-order asynchronous quote responses from showing a total for the wrong quantity.

## Problem

When a user changes quantity while a quote is loading, multiple requests can overlap. If an older response arrives last, a naive interface can show a one-item price beside a two-item label. That mismatch is both a software race condition and a trust problem.

## Interaction

Change quantity or replay a deterministic `1 → 2` race. The first request waits longer than the second. The request timeline shows starts, committed results, and stale work that was ignored. Random latency is available for exploration.

## UX decisions

- The quantity label and total are committed together from one response object.
- Superseded requests are aborted to avoid unnecessary work.
- A monotonically increasing version is also checked before state is committed, protecting the UI even when cancellation is unavailable or ignored downstream.
- Loading language names the requested quantity.
- The timeline exposes concurrency rather than hiding it behind a spinner.
- Input constraints are validated before a request starts.

## Accessibility

The page uses native controls and labels, a skip link, a polite status region, visible keyboard focus, text event labels, a logical heading hierarchy, responsive layouts, and reduced-motion support. State is not communicated by colour alone.

## Stack and architecture

- Semantic HTML and responsive CSS
- Vanilla JavaScript modules
- `LatestRequestCoordinator` for abort + latest-version commit control
- Pure quote calculation and quantity validation
- Node.js built-in test runner
- No dependencies, network calls, storage, or telemetry

## Run and test

Requires Node.js 20+ for tests. Serve the interface over HTTP because it uses JavaScript modules.

```sh
npm test
npm run serve
```

Open `http://localhost:8000`.

## What I learned

Preventing a race is not only about cancelling a request. The strongest boundary is at the state commit: the response must still own the latest request version, and related UI fields must update atomically. A deterministic race scenario also makes this class of defect easier for designers, engineers, and reviewers to understand.

Designed and engineered by **Soroush Etemadfar**.
