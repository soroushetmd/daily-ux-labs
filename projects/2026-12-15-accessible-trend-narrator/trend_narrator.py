"""Create accessible, dependency-free HTML trend reports from CSV data."""

from __future__ import annotations

import argparse
import csv
import html
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Point:
    period: str
    value: float
    note: str = ""


@dataclass(frozen=True)
class Analysis:
    minimum: Point
    maximum: Point
    start: Point
    end: Point
    delta: float
    direction: str
    rises: int
    falls: int
    unchanged: int
    largest_change_from: Point
    largest_change_to: Point


def format_number(value: float) -> str:
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def read_points(path: Path) -> list[Point]:
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"period", "value"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain period and value columns")
        points: list[Point] = []
        seen: set[str] = set()
        for line_number, row in enumerate(reader, start=2):
            period = (row.get("period") or "").strip()
            if not period:
                raise ValueError(f"line {line_number}: period cannot be empty")
            if period in seen:
                raise ValueError(f"line {line_number}: duplicate period {period!r}")
            try:
                value = float(row.get("value", ""))
            except (TypeError, ValueError) as error:
                raise ValueError(f"line {line_number}: value must be numeric") from error
            if not math.isfinite(value):
                raise ValueError(f"line {line_number}: value must be finite")
            points.append(Point(period, value, (row.get("note") or "").strip()))
            seen.add(period)
    if len(points) < 2:
        raise ValueError("at least two data rows are required")
    return points


def analyse(points: Iterable[Point]) -> Analysis:
    series = list(points)
    if len(series) < 2:
        raise ValueError("at least two points are required")
    changes = [(series[index - 1], series[index], series[index].value - series[index - 1].value)
               for index in range(1, len(series))]
    rises = sum(change > 0 for _, _, change in changes)
    falls = sum(change < 0 for _, _, change in changes)
    unchanged = len(changes) - rises - falls
    start, end = series[0], series[-1]
    delta = end.value - start.value
    direction = "higher" if delta > 0 else "lower" if delta < 0 else "unchanged"
    largest_from, largest_to, _ = max(changes, key=lambda item: abs(item[2]))
    return Analysis(
        minimum=min(series, key=lambda point: point.value),
        maximum=max(series, key=lambda point: point.value),
        start=start,
        end=end,
        delta=delta,
        direction=direction,
        rises=rises,
        falls=falls,
        unchanged=unchanged,
        largest_change_from=largest_from,
        largest_change_to=largest_to,
    )


def narrative(analysis: Analysis, unit: str) -> list[str]:
    suffix = f" {unit}" if unit else ""
    absolute_delta = format_number(abs(analysis.delta))
    largest_delta = analysis.largest_change_to.value - analysis.largest_change_from.value
    verb = "increased" if largest_delta > 0 else "decreased" if largest_delta < 0 else "did not change"
    return [
        f"The series ends {absolute_delta}{suffix} {analysis.direction} than it starts.",
        f"The highest value is {format_number(analysis.maximum.value)}{suffix} in {analysis.maximum.period}; "
        f"the lowest is {format_number(analysis.minimum.value)}{suffix} in {analysis.minimum.period}.",
        f"Across adjacent periods, the value rose {analysis.rises} time(s), fell {analysis.falls} time(s), "
        f"and stayed unchanged {analysis.unchanged} time(s).",
        f"The largest adjacent change is from {analysis.largest_change_from.period} to "
        f"{analysis.largest_change_to.period}, when the value {verb} by {format_number(abs(largest_delta))}{suffix}.",
    ]


def svg_chart(points: list[Point], title: str, unit: str) -> str:
    width, height = 760, 330
    left, right, top, bottom = 62, 28, 38, 58
    plot_width, plot_height = width - left - right, height - top - bottom
    values = [point.value for point in points]
    low, high = min(values), max(values)
    padding = max((high - low) * 0.12, 1)
    y_min, y_max = low - padding, high + padding
    x_step = plot_width / (len(points) - 1)

    def x_at(index: int) -> float:
        return left + index * x_step

    def y_at(value: float) -> float:
        return top + ((y_max - value) / (y_max - y_min)) * plot_height

    coordinates = " ".join(f"{x_at(index):.1f},{y_at(point.value):.1f}" for index, point in enumerate(points))
    labels = []
    for index, point in enumerate(points):
        x, y = x_at(index), y_at(point.value)
        labels.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" />'
            f'<text class="value" x="{x:.1f}" y="{y - 13:.1f}" text-anchor="middle">{html.escape(format_number(point.value))}</text>'
            f'<text class="period" x="{x:.1f}" y="{height - 25}" text-anchor="middle">{html.escape(point.period)}</text>'
        )
    description = f"Line chart with {len(points)} points. " + " ".join(
        f"{point.period}: {format_number(point.value)}{f' {unit}' if unit else ''}." for point in points
    )
    return f'''<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="chart-title chart-description">
      <title id="chart-title">{html.escape(title)}</title>
      <desc id="chart-description">{html.escape(description)}</desc>
      <line class="axis" x1="{left}" y1="{top + plot_height}" x2="{width - right}" y2="{top + plot_height}" />
      <polyline points="{coordinates}" />
      {''.join(labels)}
    </svg>'''


def render_html(points: list[Point], title: str, unit: str, source_label: str) -> str:
    analysis = analyse(points)
    bullets = "".join(f"<li>{html.escape(item)}</li>" for item in narrative(analysis, unit))
    rows = "".join(
        f"<tr><th scope=\"row\">{html.escape(point.period)}</th>"
        f"<td>{html.escape(format_number(point.value))} {html.escape(unit)}</td>"
        f"<td>{html.escape(point.note) if point.note else '<span class=\"muted\">No note</span>'}</td></tr>"
        for point in points
    )
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} — Accessible Trend Narrator</title>
  <style>
    :root {{ color-scheme: light; --ink:#17201c; --muted:#66706a; --paper:#f4f1e9; --card:#fffdf8; --line:#d9d5ca; --accent:#5545d9; }}
    * {{ box-sizing:border-box }} body {{ margin:0; color:var(--ink); background:var(--paper); font:16px/1.55 system-ui,sans-serif }}
    header,main,footer {{ width:min(1040px,calc(100% - 2rem)); margin:auto }} header {{ padding:4rem 0 2rem }}
    .eyebrow {{ color:var(--accent); font-size:.75rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase }}
    h1 {{ max-width:800px; margin:.4rem 0; font-size:clamp(2.4rem,7vw,5.5rem); line-height:.95; letter-spacing:-.055em }}
    .lede,.muted,footer {{ color:var(--muted) }} .grid {{ display:grid; grid-template-columns:1.2fr .8fr; gap:1rem }}
    section {{ margin-bottom:1rem; padding:1.3rem; border:1px solid var(--line); border-radius:1rem; background:var(--card) }}
    .chart {{ grid-column:1/-1; overflow-x:auto }} svg {{ min-width:650px; width:100%; height:auto }}
    .axis {{ stroke:#9d9b92; stroke-width:1 }} polyline {{ fill:none; stroke:var(--accent); stroke-width:5; stroke-linecap:round; stroke-linejoin:round }}
    circle {{ fill:var(--card); stroke:var(--accent); stroke-width:4 }} text {{ fill:var(--ink); font-family:system-ui,sans-serif }} .value {{ font-size:13px;font-weight:800 }} .period {{ font-size:12px }}
    li+li {{ margin-top:.65rem }} table {{ width:100%; border-collapse:collapse }} th,td {{ padding:.75rem; border-bottom:1px solid var(--line); text-align:left; vertical-align:top }}
    thead th {{ font-size:.74rem; letter-spacing:.06em; text-transform:uppercase }} footer {{ padding:1rem 0 3rem; font-size:.85rem }}
    @media(max-width:720px) {{ .grid {{ grid-template-columns:1fr }} header {{ padding-top:2.5rem }} }}
  </style>
</head>
<body>
  <header><p class="eyebrow">Accessible Trend Narrator · Soroush Etemadfar</p><h1>{html.escape(title)}</h1>
    <p class="lede">A factual, multi-format view of {len(points)} ordered data points. Source: {html.escape(source_label)}.</p></header>
  <main class="grid">
    <section class="chart" aria-labelledby="visual-heading"><h2 id="visual-heading">Visual trend</h2>{svg_chart(points, title, unit)}</section>
    <section aria-labelledby="summary-heading"><h2 id="summary-heading">What the data says</h2><ul>{bullets}</ul>
      <p class="muted">These statements describe the supplied values only. They do not infer causes or outcomes.</p></section>
    <section aria-labelledby="range-heading"><h2 id="range-heading">Range</h2>
      <p><strong>{html.escape(format_number(analysis.minimum.value))}–{html.escape(format_number(analysis.maximum.value))} {html.escape(unit)}</strong></p>
      <p class="muted">From {html.escape(analysis.minimum.period)} minimum to {html.escape(analysis.maximum.period)} maximum.</p></section>
    <section class="chart" aria-labelledby="table-heading"><h2 id="table-heading">Complete data</h2><table>
      <thead><tr><th scope="col">Period</th><th scope="col">Value</th><th scope="col">Context note</th></tr></thead><tbody>{rows}</tbody></table></section>
  </main>
  <footer>Generated by Accessible Trend Narrator, designed and built by <strong>Soroush Etemadfar</strong>.</footer>
</body></html>'''


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file with period, value, and optional note columns")
    parser.add_argument("output", type=Path, help="destination HTML file")
    parser.add_argument("--title", default="Trend report")
    parser.add_argument("--unit", default="")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    points = read_points(args.input)
    report = render_html(points, args.title, args.unit, args.input.name)
    args.output.write_text(report, encoding="utf-8")
    print(f"Wrote {args.output} with {len(points)} data points.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
