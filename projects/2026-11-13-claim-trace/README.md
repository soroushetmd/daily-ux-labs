# Claim Trace

A dependency-free Python tool that audits whether claims in an AI-assisted summary are explicitly connected to current supporting evidence, stale evidence, contradictory evidence, or no evidence.

## Problem

An AI response can sound confident even when its claims come from old, mixed, or missing evidence. Reviewers need an inspectable trace from each claim to the supplied evidence—not a hidden confidence score.

## Interaction

Provide a JSON file containing claims, evidence items, observation dates, and evidence stance. Claim Trace validates the references, applies a disclosed review window, and generates a standalone HTML report with claim outcomes and the complete evidence register. The included sample is entirely fictional.

## UX decisions

- Every status includes a plain-language reason.
- Supported, stale, conflicting, contradicted, unsupported, and future-dated cases stay distinct.
- Claims and evidence retain stable IDs for review conversations.
- The configurable age window is disclosed instead of presented as a universal standard.
- No composite score hides disagreement or missing traceability.
- Unknown references and duplicate IDs stop report generation.

## Accessibility

The report uses semantic headings, captioned tables, scoped headers, machine-readable dates, visible text status labels, responsive overflow, focus styles, and reduced-motion support. Meaning does not depend on colour.

## Stack and architecture

- Python 3.11 standard library only
- Immutable dataclasses for evidence, claims, and findings
- Separate parsing, auditing, and HTML rendering functions
- JSON input and standalone HTML output
- `unittest` test suite
- No network calls, storage, telemetry, or external packages

## Run and test

```sh
python3 -m unittest -v
python3 claim_trace.py sample-input.json sample-report.html --as-of 2026-11-13
```

Invalid inputs exit with code `2` and do not claim a successful report.

## What I learned

Trustworthy AI review benefits from preserving disagreement rather than collapsing evidence into one confidence number. Separating traceability, freshness, and stance makes the boundary between “supported” and “needs human review” easier to explain and test.

Designed and engineered by **Soroush Etemadfar**.
