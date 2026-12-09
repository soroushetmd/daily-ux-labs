# Human Override Ledger

A dependency-free Python and SQLite prototype that records fictional AI suggestions alongside human decisions, final wording, and reasons.

## Problem

Many AI-assisted interfaces show only the final result. Reviewers cannot tell what the system originally proposed, whether a person changed it, or why a suggestion was rejected. That missing history makes correction and accountability harder.

## Interaction

Provide JSON files for suggestions and reviews. The tool validates the relationship between each decision and its final text, stores the record in SQLite, and produces a standalone HTML receipt. Suggestions without reviews stay visible as pending. All included content and decisions are fictional.

## UX decisions

- The AI proposal and human outcome remain visible together.
- Accepted text must match the proposal exactly.
- Edited text must be present and meaningfully different.
- Rejected suggestions cannot silently preserve final text.
- A reason and named reviewer are required for every completed decision.
- Pending items remain in the report instead of disappearing from the workflow.
- The report avoids model-quality and compliance claims.

## Accessibility

The HTML report uses semantic sections, articles, headings, definition lists, responsive layouts, explicit text statuses, visible focus styling, and reduced-motion support. Meaning does not depend on colour alone.

## Stack and architecture

- Python 3.10+ standard library only
- SQLite with foreign keys and database constraints
- Immutable typed data classes
- JSON input and standalone HTML output
- Escaping for all imported content
- Transaction cleanup if validation fails
- No packages, network calls, telemetry, or external services

## Run

```sh
python3 -m unittest -v
python3 override_ledger.py sample-suggestions.json sample-reviews.json sample-ledger.db sample-report.html
```

Open `sample-report.html` in a browser. The database path must not already exist so an earlier review history cannot be overwritten accidentally.

## What I learned

Human control becomes more credible when an interface preserves proposals, overrides, reasons, and pending work as separate states. Data constraints can reinforce UX intent by preventing ambiguous combinations before they reach the report.

Designed and engineered by **Soroush Etemadfar**.
