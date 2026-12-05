# Localization Stress Board

A dependency-free Python tool that turns fictional design-system copy contracts into a responsive localization review board.

## Problem

Interface copy often looks stable in one language but breaks when text expands or reading direction changes. Fixed character budgets can also create false confidence because they hide the difference between a planning constraint and a tested layout.

## Interaction

Give the tool a JSON file containing a component name, source text, and review budget. It generates expanded pseudo-copy, an RTL-isolated variant, a pressure ratio, and one of three explicit review states. The included data is fictional and the output is a design-review aid, not a translation.

## UX decisions

- Source, expanded, and RTL variants stay visible together.
- Pressure is reported as a ratio and label rather than a quality score.
- Budgets are treated as review inputs, never proof that content fits.
- RTL text uses Unicode isolation characters to avoid leaking direction into surrounding UI.
- Duplicate components, empty strings, invalid JSON, and invalid budgets stop generation.
- The report clearly names the work still required from translators and product testing.

## Accessibility

The generated report uses semantic articles, headings, definition lists, text status labels, responsive layouts, visible focus styling, and reduced-motion support. Status never depends on colour alone.

## Stack and architecture

- Python 3.10+ standard library only
- Typed immutable data classes
- JSON input and standalone HTML output
- HTML escaping for all user-provided strings
- Pure transformation functions covered by unit tests
- No packages, network calls, storage, or telemetry

## Run

```sh
python3 -m unittest -v
python3 localization_board.py sample-components.json sample-report.html
```

Open `sample-report.html` in a browser. To review another file:

```sh
python3 localization_board.py components.json report.html
```

Each JSON object requires `component`, `text`, and a positive integer `max_chars`.

## What I learned

Pseudo-localization is most useful when it exposes uncertainty rather than claiming to predict every translated layout. Pairing direction changes with explicit contract pressure gives designers and engineers a concrete conversation starter while preserving the need for real localized testing.

Designed and engineered by **Soroush Etemadfar**.
