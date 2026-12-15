# Accessible Trend Narrator

A dependency-free Python tool by **Soroush Etemadfar** that turns a small ordered CSV series into a readable, accessible, standalone HTML report.

## Problem

Charts often carry the entire meaning of a data story. A person who cannot perceive the visual line—or a reviewer who needs exact values—may receive a vague alt-text sentence or no equivalent at all. Accessible Trend Narrator keeps the visual, summary, and source table together and derives each representation from the same validated data.

## Interaction and output

The command accepts `period`, `value`, and optional `note` columns. It validates the series and generates:

- a responsive SVG line chart with a programmatic title and full description;
- a factual narrative covering direction, range, movement counts, and largest adjacent change;
- a semantic table containing every value and context note;
- a visible reminder that the tool describes correlation and does not infer causes.

The included sample uses explicitly illustrative weekly queue values. It is demonstration data, not user research or a measured product outcome.

## UX decisions

- **One source, three representations:** the graph, narrative, and table cannot silently drift apart.
- **Facts without causal claims:** generated language reports only what is present in the input series.
- **Complete alternative:** the table preserves exact values and notes instead of reducing accessibility to a short caption.
- **Useful failure states:** malformed headers, duplicate periods, missing values, non-finite numbers, and undersized series stop with specific messages.
- **Portable result:** the generated report is one HTML file with no scripts, fonts, analytics, or network requests.

## Accessibility

- The SVG uses `role="img"`, `<title>`, and `<desc>`.
- Visible labels accompany every plotted point.
- The source data uses a semantic table with row and column headers.
- Colour is not the only way values or changes are communicated.
- The report reflows into one column on narrow screens and keeps the chart horizontally scrollable when needed.
- Content remains readable with CSS unavailable because the document order is meaningful.

## Stack and architecture

- Python 3.10+ standard library (`csv`, `html`, `argparse`, `dataclasses`).
- Inline SVG and CSS inside a standalone HTML document.
- Pure analysis, narrative, SVG, and rendering functions separated from the CLI.
- `unittest` coverage for parsing, validation, analysis, escaping, and accessible output structure.
- No third-party dependencies.

## Run

From this project directory:

```bash
python3 trend_narrator.py sample-series.csv sample-report.html \
  --title "Illustrative support queue wait" \
  --unit "minutes"
```

Open `sample-report.html` in a browser.

Run tests and syntax validation:

```bash
python3 -m unittest -v
python3 -m py_compile trend_narrator.py test_trend_narrator.py
```

## CSV contract

```csv
period,value,note
Week 1,18,Illustrative baseline
Week 2,15,Optional context
```

Periods must be non-empty and unique. Values must be finite numbers. At least two rows are required.

## What I learned

Accessible data visualization works better as a synchronized set of representations than as a chart with accessibility added afterward. Separating analysis from prose also makes it possible to test that the copy remains factual and does not manufacture explanations for a trend.
