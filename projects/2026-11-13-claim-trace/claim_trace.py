#!/usr/bin/env python3
"""Audit claim-to-evidence traceability and render an accessible HTML report."""

from __future__ import annotations

import argparse
import html
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Evidence:
    id: str
    title: str
    observed_at: date
    stance: str
    note: str


@dataclass(frozen=True)
class Claim:
    id: str
    text: str
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class Finding:
    claim: Claim
    status: str
    reason: str
    evidence: tuple[Evidence, ...]


def _required_string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} must be a non-empty string")
    return value.strip()


def _parse_date(value: Any, path: str) -> date:
    text = _required_string(value, path)
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise ValueError(f"{path} must use YYYY-MM-DD") from error


def load_model(payload: Any) -> tuple[str, int, tuple[Evidence, ...], tuple[Claim, ...]]:
    if not isinstance(payload, dict):
        raise ValueError("root must be an object")
    title = _required_string(payload.get("title"), "title")
    max_age = payload.get("max_evidence_age_days", 90)
    if not isinstance(max_age, int) or isinstance(max_age, bool) or not 1 <= max_age <= 3650:
        raise ValueError("max_evidence_age_days must be an integer from 1 to 3650")
    raw_evidence = payload.get("evidence")
    raw_claims = payload.get("claims")
    if not isinstance(raw_evidence, list) or not isinstance(raw_claims, list):
        raise ValueError("evidence and claims must be arrays")

    evidence: list[Evidence] = []
    evidence_ids: set[str] = set()
    for index, item in enumerate(raw_evidence):
        if not isinstance(item, dict):
            raise ValueError(f"evidence[{index}] must be an object")
        evidence_id = _required_string(item.get("id"), f"evidence[{index}].id")
        if evidence_id in evidence_ids:
            raise ValueError(f"duplicate evidence id: {evidence_id}")
        evidence_ids.add(evidence_id)
        stance = _required_string(item.get("stance"), f"evidence[{index}].stance")
        if stance not in {"supports", "contradicts"}:
            raise ValueError(f"evidence[{index}].stance must be supports or contradicts")
        evidence.append(Evidence(
            evidence_id,
            _required_string(item.get("title"), f"evidence[{index}].title"),
            _parse_date(item.get("observed_at"), f"evidence[{index}].observed_at"),
            stance,
            _required_string(item.get("note"), f"evidence[{index}].note"),
        ))

    claims: list[Claim] = []
    claim_ids: set[str] = set()
    for index, item in enumerate(raw_claims):
        if not isinstance(item, dict):
            raise ValueError(f"claims[{index}] must be an object")
        claim_id = _required_string(item.get("id"), f"claims[{index}].id")
        if claim_id in claim_ids:
            raise ValueError(f"duplicate claim id: {claim_id}")
        claim_ids.add(claim_id)
        refs = item.get("evidence_ids", [])
        if not isinstance(refs, list) or any(not isinstance(ref, str) or not ref for ref in refs):
            raise ValueError(f"claims[{index}].evidence_ids must be an array of ids")
        unknown = sorted(set(refs) - evidence_ids)
        if unknown:
            raise ValueError(f"claim {claim_id} references unknown evidence: {', '.join(unknown)}")
        claims.append(Claim(claim_id, _required_string(item.get("text"), f"claims[{index}].text"), tuple(refs)))
    return title, max_age, tuple(evidence), tuple(claims)


def audit_claims(evidence: tuple[Evidence, ...], claims: tuple[Claim, ...], as_of: date, max_age: int) -> tuple[Finding, ...]:
    by_id = {item.id: item for item in evidence}
    findings: list[Finding] = []
    for claim in claims:
        linked = tuple(by_id[item] for item in claim.evidence_ids)
        supports = tuple(item for item in linked if item.stance == "supports")
        contradicts = tuple(item for item in linked if item.stance == "contradicts")
        future = tuple(item for item in linked if item.observed_at > as_of)
        current_supports = tuple(item for item in supports if 0 <= (as_of - item.observed_at).days <= max_age)
        if not linked:
            status, reason = "unsupported", "No evidence is linked to this claim."
        elif future:
            status, reason = "needs review", "At least one evidence date is later than the report date."
        elif supports and contradicts:
            status, reason = "conflicting", "Linked evidence both supports and contradicts the claim."
        elif contradicts:
            status, reason = "contradicted", "Linked evidence contradicts the claim and no supporting evidence is present."
        elif not current_supports:
            status, reason = "stale", f"Supporting evidence is older than the disclosed {max_age}-day review window."
        else:
            status, reason = "supported", "At least one current supporting item is linked and no contradiction is present."
        findings.append(Finding(claim, status, reason, linked))
    return tuple(findings)


def render_report(title: str, max_age: int, evidence: tuple[Evidence, ...], findings: tuple[Finding, ...], as_of: date) -> str:
    statuses = ("supported", "stale", "conflicting", "contradicted", "unsupported", "needs review")
    counts = {status: sum(item.status == status for item in findings) for status in statuses}
    summary = "".join(f'<div class="metric"><strong>{counts[status]}</strong><span>{html.escape(status.title())}</span></div>' for status in statuses)
    claim_rows = []
    for item in findings:
        refs = ", ".join(f'<code>{html.escape(ref.id)}</code>' for ref in item.evidence) or "None"
        claim_rows.append(
            f'<tr><th scope="row"><code>{html.escape(item.claim.id)}</code><span>{html.escape(item.claim.text)}</span></th>'
            f'<td><span class="pill {item.status.replace(" ", "-")}">{html.escape(item.status)}</span></td>'
            f'<td>{html.escape(item.reason)}</td><td>{refs}</td></tr>'
        )
    evidence_rows = "".join(
        f'<tr><th scope="row"><code>{html.escape(item.id)}</code></th><td>{html.escape(item.title)}</td>'
        f'<td><time datetime="{item.observed_at.isoformat()}">{item.observed_at.isoformat()}</time></td>'
        f'<td>{html.escape(item.stance)}</td><td>{html.escape(item.note)}</td></tr>' for item in evidence
    ) or '<tr><td colspan="5">No evidence items supplied.</td></tr>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Claim Trace · {html.escape(title)}</title><style>
:root{{--ink:#17202a;--muted:#56616d;--paper:#f4f6f8;--card:#fff;--line:#cbd5e1;--blue:#164e63;--green:#176b45;--amber:#775500;--red:#922c3a}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,sans-serif}}main{{width:min(1120px,calc(100% - 2rem));margin:auto;padding:3rem 0 5rem}}h1{{font-size:clamp(2.7rem,8vw,5.8rem);line-height:.92;letter-spacing:-.05em;margin:.4rem 0}}.lede{{max-width:72ch;color:var(--muted)}}.summary{{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:.7rem;margin:2rem 0}}.metric{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1rem}}.metric strong,.metric span{{display:block}}.metric strong{{font-size:2rem}}.table-wrap{{overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:12px;margin-bottom:2rem}}table{{border-collapse:collapse;width:100%;min-width:800px}}caption{{text-align:left;font-weight:800;padding:1rem}}th,td{{text-align:left;vertical-align:top;border-top:1px solid var(--line);padding:.8rem}}thead th{{background:#dff3f7}}tbody th span{{display:block;max-width:35ch;margin-top:.3rem;font-weight:500}}.pill{{display:inline-block;border-radius:99px;padding:.2rem .5rem;font-size:.72rem;font-weight:850;text-transform:uppercase}}.supported{{background:#d9f0e2;color:var(--green)}}.stale,.needs-review{{background:#faebbd;color:var(--amber)}}.conflicting,.contradicted,.unsupported{{background:#f6dce0;color:var(--red)}}aside{{background:white;border-left:5px solid var(--blue);padding:1rem 1.2rem}}footer{{color:var(--muted);margin-top:2rem}}:focus-visible{{outline:3px solid #f59e0b;outline-offset:3px}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}</style></head>
<body><main><header><p>Human–AI interaction · evidence traceability</p><h1>Claim Trace</h1><p class="lede">An inspectable audit of claims in <strong>{html.escape(title)}</strong>. Status comes from explicit evidence links, stance, dates, and a disclosed review window—not a hidden confidence score.</p></header>
<section aria-labelledby="summary"><h2 id="summary">Snapshot as of {as_of.isoformat()}</h2><div class="summary">{summary}</div></section>
<section aria-labelledby="claims"><h2 id="claims">Claim audit</h2><div class="table-wrap"><table><caption>Claims and traceability outcomes</caption><thead><tr><th scope="col">Claim</th><th scope="col">Status</th><th scope="col">Reason</th><th scope="col">Evidence</th></tr></thead><tbody>{''.join(claim_rows)}</tbody></table></div></section>
<section aria-labelledby="evidence"><h2 id="evidence">Evidence register</h2><div class="table-wrap"><table><caption>Evidence supplied to this prototype</caption><thead><tr><th scope="col">ID</th><th scope="col">Title</th><th scope="col">Observed</th><th scope="col">Stance</th><th scope="col">Note</th></tr></thead><tbody>{evidence_rows}</tbody></table></div></section>
<aside><strong>Prototype boundary</strong><p>This tool checks declared traceability, not whether a source is true, representative, or sufficient. The {max_age}-day window is a configurable review rule, not a universal research standard.</p></aside>
<footer>Designed and engineered by <strong>Soroush Etemadfar</strong>.</footer></main></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        title, max_age, evidence, claims = load_model(payload)
        findings = audit_claims(evidence, claims, args.as_of, max_age)
        args.output.write_text(render_report(title, max_age, evidence, findings, args.as_of), encoding="utf-8")
        print(f"Wrote {len(findings)} claim outcomes to {args.output}")
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Input error: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
