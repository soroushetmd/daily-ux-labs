#!/usr/bin/env python3
"""Build an inspectable ledger of fictional AI suggestions and human decisions."""

from __future__ import annotations

import argparse
import html
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path


DECISIONS = {"accepted", "edited", "rejected"}


@dataclass(frozen=True)
class Suggestion:
    suggestion_id: str
    task: str
    proposal: str


@dataclass(frozen=True)
class Review:
    suggestion_id: str
    decision: str
    final_text: str
    reason: str
    reviewer: str


SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE suggestions (
    suggestion_id TEXT PRIMARY KEY,
    task TEXT NOT NULL CHECK(length(trim(task)) > 0),
    proposal TEXT NOT NULL CHECK(length(trim(proposal)) > 0)
);
CREATE TABLE reviews (
    suggestion_id TEXT PRIMARY KEY REFERENCES suggestions(suggestion_id) ON DELETE CASCADE,
    decision TEXT NOT NULL CHECK(decision IN ('accepted', 'edited', 'rejected')),
    final_text TEXT NOT NULL,
    reason TEXT NOT NULL CHECK(length(trim(reason)) > 0),
    reviewer TEXT NOT NULL CHECK(length(trim(reviewer)) > 0)
);
"""


def read_json(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list) or not payload:
        raise ValueError(f"{path.name} must contain a non-empty JSON array")
    if not all(isinstance(item, dict) for item in payload):
        raise ValueError(f"Every item in {path.name} must be an object")
    return payload


def parse_suggestions(payload: list[dict]) -> list[Suggestion]:
    suggestions: list[Suggestion] = []
    seen: set[str] = set()
    for index, item in enumerate(payload, start=1):
        values = [item.get("id"), item.get("task"), item.get("proposal")]
        if not all(isinstance(value, str) and value.strip() for value in values):
            raise ValueError(f"Suggestion {index} requires non-empty id, task, and proposal")
        if values[0] in seen:
            raise ValueError(f"Duplicate suggestion id: {values[0]}")
        seen.add(values[0])
        suggestions.append(Suggestion(*(value.strip() for value in values)))
    return suggestions


def parse_reviews(payload: list[dict]) -> list[Review]:
    reviews: list[Review] = []
    seen: set[str] = set()
    for index, item in enumerate(payload, start=1):
        suggestion_id = item.get("suggestion_id")
        decision = item.get("decision")
        final_text = item.get("final_text", "")
        reason = item.get("reason")
        reviewer = item.get("reviewer")
        if not all(isinstance(value, str) for value in (suggestion_id, decision, final_text, reason, reviewer)):
            raise ValueError(f"Review {index} fields must be strings")
        if not suggestion_id.strip() or not reason.strip() or not reviewer.strip():
            raise ValueError(f"Review {index} requires suggestion_id, reason, and reviewer")
        if decision not in DECISIONS:
            raise ValueError(f"Review {index} decision must be accepted, edited, or rejected")
        if suggestion_id in seen:
            raise ValueError(f"Duplicate review: {suggestion_id}")
        seen.add(suggestion_id)
        reviews.append(Review(suggestion_id.strip(), decision, final_text.strip(), reason.strip(), reviewer.strip()))
    return reviews


def validate_review(suggestion: Suggestion, review: Review) -> None:
    if review.decision == "accepted" and review.final_text != suggestion.proposal:
        raise ValueError(f"Accepted review {review.suggestion_id} must preserve the proposal")
    if review.decision == "edited" and (not review.final_text or review.final_text == suggestion.proposal):
        raise ValueError(f"Edited review {review.suggestion_id} requires a changed final_text")
    if review.decision == "rejected" and review.final_text:
        raise ValueError(f"Rejected review {review.suggestion_id} must leave final_text empty")


def build_database(path: Path, suggestions: list[Suggestion], reviews: list[Review]) -> sqlite3.Connection:
    if path.exists():
        raise ValueError(f"Database already exists: {path}")
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        connection.executemany(
            "INSERT INTO suggestions VALUES (?, ?, ?)",
            [(item.suggestion_id, item.task, item.proposal) for item in suggestions],
        )
        by_id = {item.suggestion_id: item for item in suggestions}
        for review in reviews:
            suggestion = by_id.get(review.suggestion_id)
            if suggestion is None:
                raise ValueError(f"Review references unknown suggestion: {review.suggestion_id}")
            validate_review(suggestion, review)
            connection.execute(
                "INSERT INTO reviews VALUES (?, ?, ?, ?, ?)",
                (review.suggestion_id, review.decision, review.final_text, review.reason, review.reviewer),
            )
        connection.commit()
        return connection
    except Exception:
        connection.close()
        path.unlink(missing_ok=True)
        raise


def fetch_ledger(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    connection.row_factory = sqlite3.Row
    return connection.execute("""
        SELECT s.suggestion_id, s.task, s.proposal,
               COALESCE(r.decision, 'pending') AS decision,
               COALESCE(r.final_text, '') AS final_text,
               COALESCE(r.reason, 'Awaiting human review') AS reason,
               COALESCE(r.reviewer, 'Unassigned') AS reviewer
        FROM suggestions s LEFT JOIN reviews r USING (suggestion_id)
        ORDER BY s.suggestion_id
    """).fetchall()


def render_report(rows: list[sqlite3.Row]) -> str:
    counts = {decision: sum(row["decision"] == decision for row in rows) for decision in (*DECISIONS, "pending")}
    cards = []
    for row in rows:
        final = row["final_text"] or "Not used"
        cards.append(f'''<article class="card {row['decision']}">
<header><span>{html.escape(row['suggestion_id'])}</span><strong>{html.escape(row['decision'].title())}</strong></header>
<h2>{html.escape(row['task'])}</h2>
<dl><div><dt>AI proposal</dt><dd>{html.escape(row['proposal'])}</dd></div><div><dt>Human outcome</dt><dd>{html.escape(final)}</dd></div><div><dt>Reason</dt><dd>{html.escape(row['reason'])}</dd></div><div><dt>Reviewer</dt><dd>{html.escape(row['reviewer'])}</dd></div></dl>
</article>''')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Human Override Ledger</title><style>
:root{{--ink:#202125;--muted:#62656e;--paper:#f1efe8;--card:#fff;--line:#c7c3b9;--accept:#22745c;--edit:#9a6100;--reject:#a53b50;--pending:#596477;--blue:#315db8}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}}main,footer{{width:min(1080px,calc(100% - 2rem));margin:auto}}main{{padding:4rem 0 2rem}}.eyebrow{{color:var(--blue);font-size:.76rem;font-weight:850;letter-spacing:.13em;text-transform:uppercase}}h1{{max-width:10ch;margin:.4rem 0;font:700 clamp(3.5rem,9vw,7rem)/.85 Georgia,serif;letter-spacing:-.06em}}.lede{{max-width:67ch;color:var(--muted);font-size:1.08rem}}.metrics{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;margin:2rem 0;background:var(--line);border:1px solid var(--line);border-radius:15px;overflow:hidden}}.metrics div{{padding:1rem;background:var(--card)}}.metrics strong,.metrics span{{display:block}}.metrics strong{{font-size:2rem}}.metrics span{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}}.card{{padding:1.25rem;border:1px solid var(--line);border-top:7px solid var(--pending);border-radius:15px;background:var(--card)}}.card.accepted{{border-top-color:var(--accept)}}.card.edited{{border-top-color:var(--edit)}}.card.rejected{{border-top-color:var(--reject)}}.card header{{display:flex;justify-content:space-between;gap:1rem;font-size:.77rem;letter-spacing:.08em;text-transform:uppercase}}.card header span{{color:var(--muted)}}.card h2{{font-size:1.4rem}}dl{{margin:0}}dl div{{padding:.65rem 0;border-top:1px solid var(--line)}}dt{{font-weight:800}}dd{{margin:.2rem 0 0;color:var(--muted)}}aside{{margin-top:1rem;padding:1rem 1.2rem;border-left:5px solid var(--blue);background:#dfe6f5}}aside p{{margin:.25rem 0;color:var(--muted)}}footer{{padding:1rem 0 3rem;color:var(--muted)}}:focus-visible{{outline:3px solid var(--edit);outline-offset:3px}}@media(max-width:720px){{.grid{{grid-template-columns:1fr}}}}@media(max-width:560px){{.metrics{{grid-template-columns:repeat(2,1fr)}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}
</style></head><body><main><p class="eyebrow">Human–AI interaction · accountable review</p><h1>Human Override Ledger</h1><p class="lede">A fictional, inspectable record of what an AI proposed, what a human decided, and why the final outcome changed.</p>
<section class="metrics" aria-label="Decision summary"><div><strong>{counts['accepted']}</strong><span>Accepted</span></div><div><strong>{counts['edited']}</strong><span>Edited</span></div><div><strong>{counts['rejected']}</strong><span>Rejected</span></div><div><strong>{counts['pending']}</strong><span>Pending</span></div></section>
<section class="grid" aria-label="Review receipts">{''.join(cards)}</section>
<aside><strong>Prototype boundary</strong><p>This ledger demonstrates review structure, not model quality, regulatory compliance, or real organizational governance. All suggestions and decisions are fictional.</p></aside>
</main><footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suggestions", type=Path)
    parser.add_argument("reviews", type=Path)
    parser.add_argument("database", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        suggestions = parse_suggestions(read_json(args.suggestions))
        reviews = parse_reviews(read_json(args.reviews))
        connection = build_database(args.database, suggestions, reviews)
        rows = fetch_ledger(connection)
        args.report.write_text(render_report(rows), encoding="utf-8")
        connection.close()
    except (OSError, ValueError, json.JSONDecodeError, sqlite3.Error) as error:
        parser.error(str(error))
    print(f"Wrote {len(rows)} review receipts to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
