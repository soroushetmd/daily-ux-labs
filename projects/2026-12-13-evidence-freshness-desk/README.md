# Evidence Freshness Desk

A dependency-free C++17 tool that reviews whether fictional documents are present and current on a planned public-service submission date.

## Problem

Document checklists often answer only “Do you have it?” A document may exist but expire before the user submits the form. Treating presence and timing as the same state creates avoidable surprises and unclear recovery work.

## Interaction

Provide a CSV with each document, issue date, expiry date, planned submission date, and whether it is required. The tool validates the data and generates a responsive HTML desk with five explicit states: valid, review soon, expired, required missing, and optional not supplied. All records and rules are fictional.

## UX decisions

- Presence and freshness remain separate concepts.
- The exact submission date stays visible on every card.
- A 30-day demonstration threshold creates a review state rather than an automatic failure.
- Required and optional missing documents use distinct labels.
- Invalid dates, impossible date order, duplicate IDs, and malformed rows stop generation.
- The report explicitly limits itself to structural date review.

## Accessibility

The report uses semantic articles, headings, definition lists, responsive layouts, explicit text statuses, visible focus styling, and reduced-motion support. Colour reinforces but never replaces status text.

## Stack and architecture

- ISO C++17 and standard library only
- CSV input and standalone HTML output
- Reusable date parsing, civil-date arithmetic, classification, and escaping functions
- Strict compiler warnings promoted to errors
- Assertion-based tests for leap years, date math, validation, states, and escaping
- No packages, network calls, storage, telemetry, or third-party assets

## Build, test, and run

Requires a C++17 compiler and `make`.

```sh
make test
make run
```

Open `sample-report.html` in a browser. To review another fictional file:

```sh
./evidence-freshness documents.csv report.html
```

## What I learned

Document readiness becomes clearer when the interface separates missing evidence from evidence that will age out. Keeping the date engine independent from presentation also makes the review rules testable and easy to replace with verified policy later.

Designed and engineered by **Soroush Etemadfar**.
