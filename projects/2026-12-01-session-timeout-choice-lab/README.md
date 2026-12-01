# Session Timeout Choice Lab

A dependency-free accessibility prototype for warning about session expiry, offering clear choices, and preserving a fictional draft for recovery.

## Problem

Unexpected timeouts can erase work or force people to restart a task without enough warning. A responsible timeout pattern needs to communicate remaining time, give the user control, and separate security requirements from destructive data loss.

## Interaction

Edit the fictional application draft while a deliberately short demonstration timer runs. At the warning threshold, extend the session or end it explicitly. If time expires, recover the preserved draft into a new session. A manual ten-second step makes every state easy to review.

## UX decisions

- The remaining time is continuously visible in text and a native progress element.
- The warning presents a meaningful extension action rather than only announcing expiry.
- Ending the session is an explicit user choice.
- Expiration disables editing but does not erase the draft.
- Recovery restores the draft into a new disclosed session.
- The prototype states that it is not an authentication, persistence, or compliance implementation.

## Accessibility

The interface uses semantic sections, labelled controls, native buttons and progress, visible focus, assertive live announcements only for state transitions, text statuses independent of colour, responsive layouts, and reduced-motion support. Focus is not automatically stolen when the warning appears.

## Stack and architecture

- Semantic HTML and responsive CSS
- Vanilla JavaScript ES modules
- Pure immutable session transitions in `session.mjs`
- DOM and timer orchestration isolated in `app.mjs`
- Node's dependency-free test runner
- No packages, network calls, persistent storage, or telemetry

## Run and test

Requires Node.js 20+ for tests and Python 3 for the optional local server.

```sh
npm test
npm start
```

Open `http://localhost:8000`. No install step is required.

## What I learned

Timeout UX becomes easier to reason about when time, session status, and draft lifecycle are separate states. Preserving work does not remove the need for a secure session; it prevents the security boundary from becoming an unnecessarily destructive interaction.

Designed and engineered by **Soroush Etemadfar**.
