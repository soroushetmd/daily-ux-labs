# Queue Delay Atlas

A dependency-free Python information-visualization tool that separates active work from waiting time in a fictional operational queue.

## Problem

An elapsed-time number can hide the difference between work that is actively moving and work that is waiting for access, information, or another dependency. Collapsing both into one productivity score removes the context people need to improve a workflow responsibly.

## Interaction

Provide a CSV of queue events and an explicit report time. Queue Delay Atlas validates the event history and produces a standalone HTML report with relative-duration lanes, exact values, stage context, and an accessible event table. The included records are entirely synthetic.

## UX decisions

- Active and waiting time remain separate instead of becoming a composite score.
- Ongoing events are labelled and measured against a disclosed `--as-of` time.
- Relative bars are paired with exact text values and a complete table.
- Context notes stay attached to events without being treated as proven root causes.
- Invalid modes, timestamps, duplicate events, future records, and reversed intervals stop generation.
- The report explicitly rejects employee-performance and service-quality interpretations.

## Accessibility

The report uses semantic headings and articles, a captioned table with scoped headers, text labels independent of colour, exact duration values, responsive layouts, visible focus, and reduced-motion support. Visual bars are decorative because the same data appears in text and table form.

## Stack and architecture

- Python 3.11 standard library only
- Immutable dataclasses
- CSV input and standalone HTML output
- Separate parsing, measurement, summarization, and rendering functions
- Escaping of all supplied content
- `unittest` test suite
- No packages, network calls, storage, or telemetry

## Run and test

```sh
python3 -m unittest -v
python3 queue_delay_atlas.py sample-events.csv sample-report.html --as-of 2026-11-29T10:00:00-05:00
```

Open `sample-report.html` in a browser. Invalid input exits with code `2`.

## What I learned

Operational visualizations become more useful when they preserve the state that produced elapsed time. Separating active and waiting spans makes the chart more honest while keeping interpretation with the people who understand the workflow context.

Designed and engineered by **Soroush Etemadfar**.
