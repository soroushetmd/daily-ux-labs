#!/usr/bin/env python3
"""Turn a queue event CSV into an accessible delay atlas."""

from __future__ import annotations

import argparse
import csv
import html
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class Event:
    item_id: str
    label: str
    stage: str
    mode: str
    started_at: datetime
    ended_at: datetime | None
    note: str


@dataclass(frozen=True)
class Span:
    event: Event
    minutes: int
    ongoing: bool


def parse_time(value: str, field: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{field} must use ISO 8601") from error
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone offset")
    return parsed


def load_events(path: Path) -> tuple[Event, ...]:
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source)
        required = {"item_id", "label", "stage", "mode", "started_at", "ended_at", "note"}
        if set(rows.fieldnames or ()) != required:
            raise ValueError("CSV headers must be item_id,label,stage,mode,started_at,ended_at,note")
        events: list[Event] = []
        seen: set[tuple[str, str]] = set()
        for line, row in enumerate(rows, start=2):
            values = {key: (value or "").strip() for key, value in row.items()}
            if any(not values[key] for key in ("item_id", "label", "stage", "mode", "started_at", "note")):
                raise ValueError(f"line {line} has a missing required value")
            if values["mode"] not in {"active", "waiting"}:
                raise ValueError(f"line {line} mode must be active or waiting")
            identity = (values["item_id"], values["started_at"])
            if identity in seen:
                raise ValueError(f"duplicate event for {values['item_id']} at {values['started_at']}")
            seen.add(identity)
            start = parse_time(values["started_at"], f"line {line} started_at")
            end = parse_time(values["ended_at"], f"line {line} ended_at") if values["ended_at"] else None
            if end and end <= start:
                raise ValueError(f"line {line} ended_at must be later than started_at")
            events.append(Event(values["item_id"], values["label"], values["stage"], values["mode"], start, end, values["note"]))
    if not events:
        raise ValueError("CSV must include at least one event")
    return tuple(events)


def measure(events: tuple[Event, ...], as_of: datetime) -> tuple[Span, ...]:
    spans: list[Span] = []
    for event in events:
        end = event.ended_at or as_of
        if event.started_at > as_of:
            raise ValueError(f"event {event.item_id} starts after the report time")
        if end > as_of:
            raise ValueError(f"event {event.item_id} ends after the report time")
        minutes = int((end - event.started_at).total_seconds() // 60)
        spans.append(Span(event, minutes, event.ended_at is None))
    return tuple(sorted(spans, key=lambda span: span.event.started_at))


def summarize(spans: tuple[Span, ...]) -> dict[str, int]:
    active = sum(span.minutes for span in spans if span.event.mode == "active")
    waiting = sum(span.minutes for span in spans if span.event.mode == "waiting")
    return {
        "active": active,
        "waiting": waiting,
        "total": active + waiting,
        "ongoing": sum(span.ongoing for span in spans),
    }


def fmt_minutes(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    return f"{hours}h {remainder}m" if hours else f"{remainder}m"


def render(spans: tuple[Span, ...], as_of: datetime) -> str:
    summary = summarize(spans)
    scale = max(span.minutes for span in spans)
    lanes: list[str] = []
    rows: list[str] = []
    for span in spans:
        event = span.event
        width = max(4, round(span.minutes / scale * 100))
        ongoing = " · ongoing" if span.ongoing else ""
        lanes.append(
            f'<article class="lane"><div><strong>{html.escape(event.label)}</strong><span>{html.escape(event.stage)} · '
            f'{html.escape(event.mode)}{ongoing}</span></div><div class="track" aria-hidden="true"><span class="{event.mode}" '
            f'style="width:{width}%"></span></div><b>{fmt_minutes(span.minutes)}</b></article>'
        )
        rows.append(
            f'<tr><th scope="row"><code>{html.escape(event.item_id)}</code><span>{html.escape(event.label)}</span></th>'
            f'<td>{html.escape(event.stage)}</td><td>{html.escape(event.mode.title())}</td><td>{fmt_minutes(span.minutes)}{ongoing}</td>'
            f'<td>{html.escape(event.note)}</td></tr>'
        )
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Queue Delay Atlas</title><style>
:root{{--ink:#172018;--muted:#5e685f;--paper:#eff2e9;--card:#fff;--line:#bdc7b8;--active:#2d6f55;--waiting:#d46a3a;--navy:#21344b}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}}main,footer{{width:min(1080px,calc(100% - 2rem));margin:auto}}main{{padding:4rem 0 2rem}}.eyebrow{{margin:0;color:var(--active);font-size:.75rem;font-weight:850;letter-spacing:.13em;text-transform:uppercase}}h1{{margin:.5rem 0;font:700 clamp(3.4rem,9vw,7rem)/.84 Georgia,serif;letter-spacing:-.06em}}.lede{{max-width:65ch;color:var(--muted);font-size:1.1rem}}.metrics{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;margin:2rem 0;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden}}.metrics div{{padding:1.2rem;background:var(--card)}}.metrics strong,.metrics span{{display:block}}.metrics strong{{font-size:2rem}}.metrics span{{color:var(--muted)}}section{{margin-top:3rem}}.key{{display:flex;gap:1rem;color:var(--muted)}}.key i{{display:inline-block;width:.75rem;height:.75rem;margin-right:.3rem;border-radius:50%}}.key .a{{background:var(--active)}}.key .w{{background:var(--waiting)}}.atlas{{display:grid;gap:.65rem}}.lane{{display:grid;grid-template-columns:minmax(13rem,1.4fr) 3fr 5rem;gap:1rem;align-items:center;padding:1rem;background:var(--card);border:1px solid var(--line);border-radius:12px}}.lane strong,.lane span{{display:block}}.lane span{{color:var(--muted);font-size:.82rem}}.track{{height:1rem;background:#e1e5dc;border-radius:99px;overflow:hidden}}.track span{{display:block;height:100%;border-radius:99px}}.track .active{{background:var(--active)}}.track .waiting{{background:var(--waiting)}}.table-wrap{{overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:14px}}table{{border-collapse:collapse;width:100%;min-width:760px}}caption{{padding:1rem;text-align:left;font-weight:800}}th,td{{padding:.8rem;text-align:left;vertical-align:top;border-top:1px solid var(--line)}}thead th{{background:#dfe7db}}tbody th span{{display:block;font-weight:500}}aside{{margin-top:1rem;padding:1rem 1.2rem;border-left:5px solid var(--navy);background:#e1e8eb}}aside p{{margin:.25rem 0 0;color:var(--muted)}}footer{{padding:1rem 0 3rem;color:var(--muted)}}:focus-visible{{outline:3px solid var(--waiting);outline-offset:3px}}@media(max-width:720px){{.metrics{{grid-template-columns:1fr 1fr}}.lane{{grid-template-columns:1fr}}}}@media(max-width:420px){{.metrics{{grid-template-columns:1fr}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}</style></head>
<body><main><header><p class="eyebrow">Information visualization · operations UX</p><h1>Queue Delay<br>Atlas</h1><p class="lede">A transparent view of where fictional workflow items spent time actively moving and where they waited. Duration is shown directly—no hidden urgency or productivity score.</p></header>
<div class="metrics" aria-label="Queue summary"><div><strong>{fmt_minutes(summary['active'])}</strong><span>active work</span></div><div><strong>{fmt_minutes(summary['waiting'])}</strong><span>waiting</span></div><div><strong>{fmt_minutes(summary['total'])}</strong><span>observed time</span></div><div><strong>{summary['ongoing']}</strong><span>ongoing events</span></div></div>
<section aria-labelledby="atlas-title"><p class="eyebrow">Relative duration</p><h2 id="atlas-title">Event lanes</h2><p class="key"><span><i class="a"></i>Active</span><span><i class="w"></i>Waiting</span></p><div class="atlas">{''.join(lanes)}</div></section>
<section aria-labelledby="details-title"><p class="eyebrow">Exact values</p><h2 id="details-title">Accessible event register</h2><div class="table-wrap"><table><caption>Queue events measured as of <time datetime="{as_of.isoformat()}">{as_of.isoformat()}</time></caption><thead><tr><th scope="col">Item</th><th scope="col">Stage</th><th scope="col">Mode</th><th scope="col">Duration</th><th scope="col">Context note</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
<aside><strong>Prototype boundary</strong><p>All records are synthetic. This atlas describes elapsed time, not employee performance, root cause, urgency, or service quality. Ongoing events use the disclosed report time.</p></aside></main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--as-of", required=True, type=lambda value: parse_time(value, "--as-of"))
    args = parser.parse_args()
    try:
        spans = measure(load_events(args.input), args.as_of)
        args.output.write_text(render(spans, args.as_of), encoding="utf-8")
        print(f"Wrote {len(spans)} queue events to {args.output}")
        return 0
    except (OSError, ValueError) as error:
        print(f"Input error: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
