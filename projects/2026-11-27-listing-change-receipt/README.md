# Listing Change Receipt

A dependency-free Marketplace UX prototype that reveals material changes between the moment a rental listing was saved and the moment it is reconsidered.

## Problem

People often return to a saved listing with the earlier price, availability, and included amenities still in mind. If the listing changes without a clear comparison, the decision context changes too—even though the page may still look familiar.

## Interaction

The prototype compares two fictional snapshots and presents a printable receipt. It shows the old and current values, distinguishes material changes from secondary details, calculates the difference in monthly rent plus mandatory fees, and retains unchanged-field context. All listing data is invented.

## UX decisions

- Old values remain visible rather than being replaced by the latest version.
- Cost, timing, and policy changes are labelled material without producing a recommendation score.
- Mandatory fees are included in the monthly-total difference.
- Removed and newly disclosed details remain explicit instead of becoming blank cells.
- Unchanged fields are counted to show the scope of the comparison.
- The prototype boundary discloses that no marketplace data is scraped or verified.

## Accessibility

The page uses semantic regions, headings, definition lists, native buttons, visible focus, text labels independent of colour, responsive layouts, print styles, and reduced-motion support.

## Stack and architecture

- Semantic HTML and responsive CSS
- Vanilla JavaScript ES modules
- Pure comparison and summary functions in `diff.mjs`
- Fictional data isolated in `data.mjs`
- Node's dependency-free test runner
- No network calls, storage, telemetry, or packages

## Run and test

Requires Node.js 20+ for tests and Python 3 for the optional local server.

```sh
npm test
npm start
```

Open `http://localhost:8000`. No install step is required.

## What I learned

Marketplace transparency is not only about showing the current truth; it is also about preserving the truth a person previously used to make a decision. A small snapshot diff can restore that continuity without pretending to judge which listing is best.

Designed and engineered by **Soroush Etemadfar**.
