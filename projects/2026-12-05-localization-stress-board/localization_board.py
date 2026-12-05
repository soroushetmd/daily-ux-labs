#!/usr/bin/env python3
"""Generate a dependency-free localization stress review from component copy."""

from __future__ import annotations

import argparse
import html
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


RTL_MAP = str.maketrans({
    "a": "\u0250", "b": "q", "c": "\u0254", "d": "p", "e": "\u01dd", "f": "\u025f", "g": "\u0183",
    "h": "\u0265", "i": "\u0131", "j": "\u027e", "k": "\u029e", "m": "\u026f", "n": "u", "r": "\u0279",
    "t": "\u0287", "v": "\u028c", "w": "\u028d", "y": "\u028e",
    "A": "\u2200", "B": "\u15fa", "C": "\u0186", "D": "\u15e1", "E": "\u018e", "F": "\u2132",
    "G": "\u2141", "J": "\u017f", "K": "\ua4d8", "L": "\u02e5", "M": "W", "P": "\ua4d2", "R": "\u1d1a", "T": "\u22a5", "U": "\u2229", "V": "\u039b", "Y": "\u2144",
})


@dataclass(frozen=True)
class Entry:
    component: str
    text: str
    max_chars: int


@dataclass(frozen=True)
class Review:
    entry: Entry
    expanded: str
    rtl: str
    ratio: float
    status: str


def expand_text(text: str, factor: float = 1.4) -> str:
    """Expand words predictably without pretending to translate them."""
    target = max(len(text), round(len(text) * factor))
    if not text or len(text) >= target:
        return text
    padding = " \u00b7local" * ((target - len(text) + 6) // 7)
    return (text + padding)[:target]


def pseudo_rtl(text: str) -> str:
    """Create a visibly mirrored, RTL-isolated review string."""
    return "\u2067" + text.translate(RTL_MAP)[::-1] + "\u2069"


def classify(length: int, max_chars: int) -> tuple[float, str]:
    ratio = length / max_chars
    if ratio <= 1:
        return ratio, "Within contract"
    if ratio <= 1.35:
        return ratio, "Review wrapping"
    return ratio, "High pressure"


def review_entry(entry: Entry) -> Review:
    expanded = expand_text(entry.text)
    ratio, status = classify(len(expanded), entry.max_chars)
    return Review(entry, expanded, pseudo_rtl(entry.text), ratio, status)


def load_entries(path: Path) -> list[Entry]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not payload:
        raise ValueError("Input must be a non-empty JSON array")
    entries: list[Entry] = []
    seen: set[str] = set()
    for index, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Entry {index} must be an object")
        component = item.get("component")
        text = item.get("text")
        max_chars = item.get("max_chars")
        if not isinstance(component, str) or not component.strip():
            raise ValueError(f"Entry {index} requires a component name")
        if component in seen:
            raise ValueError(f"Duplicate component: {component}")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Entry {index} requires non-empty text")
        if not isinstance(max_chars, int) or isinstance(max_chars, bool) or max_chars < 1:
            raise ValueError(f"Entry {index} requires max_chars greater than zero")
        seen.add(component)
        entries.append(Entry(component.strip(), text, max_chars))
    return entries


def render(reviews: Iterable[Review]) -> str:
    items = list(reviews)
    counts = {label: sum(item.status == label for item in items) for label in ("Within contract", "Review wrapping", "High pressure")}
    cards = []
    for item in items:
        slug = item.status.lower().replace(" ", "-")
        cards.append(f'''<article class="card {slug}">
<header><p>{html.escape(item.entry.component)}</p><strong>{html.escape(item.status)}</strong></header>
<h2>{html.escape(item.entry.text)}</h2>
<dl><div><dt>Contract</dt><dd>{item.entry.max_chars} characters</dd></div><div><dt>Stress load</dt><dd>{len(item.expanded)} characters · {item.ratio:.2f}×</dd></div></dl>
<section><h3>Expanded copy</h3><p>{html.escape(item.expanded)}</p></section>
<section dir="rtl" lang="ar"><h3>RTL pseudo-copy</h3><p>{html.escape(item.rtl)}</p></section>
</article>''')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Localization Stress Board</title><style>
:root{{--ink:#17201d;--muted:#58635f;--paper:#edf0ea;--card:#fff;--line:#bdc7c0;--safe:#1d6b50;--review:#9a6100;--high:#a53e4f;--accent:#315bb4}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}}main,footer{{width:min(1120px,calc(100% - 2rem));margin:auto}}main{{padding:4rem 0 2rem}}.eyebrow{{color:var(--accent);font-weight:800;letter-spacing:.12em;text-transform:uppercase}}h1{{max-width:10ch;margin:.3rem 0;font:700 clamp(3.5rem,10vw,7.5rem)/.82 Georgia,serif;letter-spacing:-.06em}}.lede{{max-width:64ch;color:var(--muted);font-size:1.08rem}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;margin:2rem 0;background:var(--line);border:1px solid var(--line);border-radius:16px;overflow:hidden}}.metrics div{{padding:1.2rem;background:var(--card)}}.metrics strong,.metrics span{{display:block}}.metrics strong{{font-size:2rem}}.metrics span{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}}.card{{padding:1.3rem;border:1px solid var(--line);border-top:7px solid var(--safe);border-radius:16px;background:var(--card);overflow-wrap:anywhere}}.card.review-wrapping{{border-top-color:var(--review)}}.card.high-pressure{{border-top-color:var(--high)}}.card header{{display:flex;justify-content:space-between;gap:1rem}}.card header p,.card header strong{{margin:0;font-size:.78rem;letter-spacing:.07em;text-transform:uppercase}}.card header p{{color:var(--muted)}}.card h2{{font-size:1.45rem}}dl div{{display:flex;justify-content:space-between;gap:1rem;padding:.4rem 0;border-top:1px solid var(--line)}}dt{{font-weight:700}}dd{{margin:0;color:var(--muted)}}section{{padding:.2rem 0}}section h3{{font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}}section p{{min-height:3rem;padding:.75rem;background:#f5f6f2;border-radius:8px}}aside{{margin:1rem 0;padding:1rem 1.2rem;border-left:5px solid var(--accent);background:#dfe6f5}}aside p{{margin:.25rem 0;color:var(--muted)}}footer{{padding:1rem 0 3rem;color:var(--muted)}}:focus-visible{{outline:3px solid var(--review);outline-offset:3px}}@media(max-width:760px){{.grid{{grid-template-columns:1fr}}}}@media(max-width:520px){{.metrics{{grid-template-columns:1fr}}.card header,dl div{{display:block}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}
</style></head><body><main><p class="eyebrow">Design systems · global UX</p><h1>Localization Stress Board</h1><p class="lede">A structural review of how fictional interface copy behaves when it expands or changes direction. It exposes pressure without pretending to provide a real translation.</p>
<div class="metrics"><div><strong>{counts['Within contract']}</strong><span>within contract</span></div><div><strong>{counts['Review wrapping']}</strong><span>review wrapping</span></div><div><strong>{counts['High pressure']}</strong><span>high pressure</span></div></div>
<section class="grid" aria-label="Localization stress reviews">{''.join(cards)}</section>
<aside><strong>Prototype boundary</strong><p>Character budgets are design-review inputs, not proof of visual fit. Real localization still requires translators, representative content, font checks, and testing in the product.</p></aside>
</main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        reviews = [review_entry(entry) for entry in load_entries(args.input)]
        args.output.write_text(render(reviews), encoding="utf-8")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        parser.error(str(error))
    print(f"Wrote {len(reviews)} component reviews to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
