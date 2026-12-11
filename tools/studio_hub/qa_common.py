"""Shared contract for the studio_hub QA validators (Task 4, Dec 2026).

Every qa_*.py module exposes:

    SUITE = "a_shots"            # short id: a_shots, b_passports, c_credits, d_assets
    TITLE = "shots.json schema + route compliance (Decision A)"
    def run(repo: Path) -> list[Check]

run() must be read-only on the repo and deterministic (sorted output, no timestamps), so the
report and the dashboard regenerate byte-identically from the same commit. Fix patches are
returned as text inside Check.patch (unified diff or CSV rows) and are never applied to files
owned by other streams (concept_rebuild/, studio/episodes/, studio/cast/).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

PASS, FAIL, WARN, SKIP = "pass", "fail", "warn", "skip"

REPO = Path(__file__).resolve().parents[2]


@dataclass
class Check:
    suite: str          # e.g. "a_shots"
    id: str             # stable id, e.g. "a_shots/ep01_arjuna_vs_karna/A02/route"
    target: str         # repo-relative file (and item) the check is about
    name: str           # short human description of the rule
    status: str         # pass | fail | warn | skip
    detail: str = ""    # why it failed / what was seen
    patch: str = ""     # optional suggested fix (diff or replacement text)

    def to_dict(self) -> dict:
        return asdict(self)


def rel(repo: Path, p: Path) -> str:
    return p.resolve().relative_to(repo.resolve()).as_posix()


def counts(checks: list[Check]) -> dict:
    out = {PASS: 0, FAIL: 0, WARN: 0, SKIP: 0}
    for c in checks:
        out[c.status] = out.get(c.status, 0) + 1
    out["total"] = len(checks)
    return out


def dump(checks: list[Check], path: Path) -> None:
    path.write_text(json.dumps([c.to_dict() for c in sorted(checks, key=lambda c: (c.suite, c.id))],
                               indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
