# Permission Prompt Contract

A dependency-free C11 developer tool that audits the documented UX contract around fictional app permission prompts.

## Problem

A technically valid permission request can still arrive without context, make refusal feel like a dead end, or leave people unsure how to change their choice later. Those interaction requirements are often scattered across designs, tickets, and implementation notes.

## Interaction

Provide a tab-separated file describing each permission, its purpose, trigger, denial fallback, and revocation path. The tool validates the schema and generates a standalone HTML review. It distinguishes complete contracts, launch-time timing reviews, and incomplete contracts without collapsing them into a score. All sample prompts are fictional.

## UX decisions

- Purpose, timing, fallback, and reversibility remain separate review dimensions.
- Launch-time prompts receive review rather than an automatic failure because context can vary.
- Missing fallback and revocation documentation remain visible.
- The tool does not decide whether a permission is legally compliant or necessary.
- Duplicate IDs, unsupported triggers, malformed rows, and oversized fields stop generation.
- TSV preserves intentionally empty fields without requiring a third-party parser.

## Accessibility

The report uses semantic headings and articles, definition lists, visible text status labels, responsive layouts, strong focus styling, and reduced-motion support. Meaning never depends on colour alone.

## Stack and architecture

- ISO C11 and standard library only
- TSV input and standalone HTML output
- Reusable audit, parsing, status, and escaping functions
- Strict compiler warnings promoted to errors
- Assertion-based contract tests
- No packages, network calls, storage, or telemetry

## Build, test, and run

Requires a C11 compiler and `make`.

```sh
make test
make run
```

Open `sample-report.html` in a browser. To audit another fictional contract file:

```sh
./permission-contract prompts.tsv report.html
```

## What I learned

Permission UX becomes easier to ship consistently when the design intent is represented as a reviewable contract. Separating structural completeness from legal or usability validation keeps a small developer tool useful without overstating what it proves.

Designed and engineered by **Soroush Etemadfar**.
