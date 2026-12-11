"""Run every studio_hub QA suite and write the results.

    python3 tools/studio_hub/run_qa.py            # writes qa_results.json + docs/QA_AUDIT_REPORT.md
    python3 tools/studio_hub/run_qa.py --check    # exit 1 if either output would change
    python3 tools/studio_hub/run_qa.py --strict   # also exit 1 when any check fails

Read-only on the repo apart from those two files. Deterministic: same commit, same bytes.
If tools/studio_hub/patch_verification.json exists (python3 tools/studio_hub/verify_patches.py), the
report gains a "Patch verification" section; run verify_patches.py first so the two agree.
Then regenerate the dashboard and the progress sheet, which read qa_results.json:
    python3 tools/studio_hub/build_hub.py && python3 tools/studio_hub/build_progress_sheet.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import qa_assets  # noqa: E402
import qa_credits  # noqa: E402
import qa_passports  # noqa: E402
import qa_shots  # noqa: E402
import qa_library, qa_prompts, qa_concept_rebuild  # noqa: E402,E401
from qa_common import FAIL, PASS, REPO, SKIP, WARN, counts  # noqa: E402

SUITES = [qa_shots, qa_passports, qa_credits, qa_assets, qa_library, qa_prompts, qa_concept_rebuild]
RESULTS = HERE / "qa_results.json"
REPORT_REL = "docs/QA_AUDIT_REPORT.md"
VERIFY_REL = "tools/studio_hub/patch_verification.json"   # written by verify_patches.py


def run_all(repo: Path) -> list:
    checks = []
    for mod in SUITES:
        checks.extend(mod.run(repo))
    return sorted(checks, key=lambda c: (c.suite, c.id))


def _cell(s: str, n: int = 160) -> str:
    s = " ".join(str(s).split()).replace("|", "\\|")
    return s if len(s) <= n else s[: n - 1] + "…"


def load_verification(repo: Path) -> dict | None:
    p = repo / VERIFY_REL
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("patches"), list) else None


def render_verification(checks: list, v: dict) -> list:
    """Short "Patch verification" section from verify_patches.py's output, for the failures of this run."""
    current = sorted(c.id for c in checks if c.status == FAIL and c.patch)
    by_id = {e.get("id"): e for e in v.get("patches", []) if isinstance(e, dict)}
    rows = [by_id[i] for i in current if i in by_id]
    unverified = [i for i in current if i not in by_id]
    n = lambda k: sum(1 for e in rows if e.get("outcome") == k)  # noqa: E731
    regs = sorted({r for e in rows for r in e.get("regressions", [])})
    L = ["## Patch verification", "",
         "`python3 tools/studio_hub/verify_patches.py` applies each fix patch alone in a scratch copy of the repo "
         "and re-runs every suite (`tools/studio_hub/patch_verification.json`). Nothing is applied to the repo.", "",
         "| Outcome | Patches |", "|---|---:|",
         f"| Fixes its check | {n('fixed')} |",
         f"| Applies, check still fails | {n('still_failing')} |",
         f"| Does not apply | {n('failed_to_apply')} |",
         f"| Not applicable (instructions for a person) | {n('not_applicable')} |"]
    if unverified:
        L.append(f"| Not verified yet (newer than the verification file) | {len(unverified)} |")
    L += ["", f"Checks that newly fail when a patch is applied (regressions): {len(regs)}"
          + (": " + ", ".join(f"`{_cell(r, 90)}`" for r in regs) if regs else "") + ".", ""]
    bad = [e for e in rows if e.get("outcome") in ("still_failing", "failed_to_apply") or e.get("regressions")]
    if bad:
        L += ["| Patch for | Outcome | Why |", "|---|---|---|"]
        for e in bad:
            why = [e.get("error", "")]
            if e.get("regressions"):
                why.append("breaks " + ", ".join(f"`{r}`" for r in e["regressions"]))
            if e.get("manual"):
                why.append("needs a manual step: " + " / ".join(e["manual"]))
            why.append(e.get("detail_after", "") if e.get("outcome") == "still_failing" else "")
            L.append(f"| `{_cell(e['id'], 90)}` | {e.get('outcome', '').replace('_', ' ')} "
                     f"| {_cell('; '.join(w for w in why if w), 400)} |")
        L.append("")
    bulk = [b for b in v.get("bulk", []) if isinstance(b, dict)]
    if bulk:
        L += ["| Bulk patch file | Outcome | Fixes | Still failing | Regressions |", "|---|---|---:|---:|---:|"]
        for b in sorted(bulk, key=lambda b: str(b.get("file"))):
            out = str(b.get("outcome", "")).replace("_", " ") + (f" ({_cell(b['error'], 100)})" if b.get("error") else "")
            L.append(f"| `{b.get('file')}` | {out} | {len(b.get('fixed', []))} | {len(b.get('still_failing', []))} "
                     f"| {len(b.get('regressions', []))} |")
        L.append("")
    return L


def render_report(checks: list, verification: dict | None = None) -> str:
    total = counts(checks)
    L = ["# QA audit report", "",
         "Generated by `python3 tools/studio_hub/run_qa.py` from the files in this commit. "
         "Do not edit by hand: fix the source files, then run it again.", "",
         f"**{total['total']} checks: {total[PASS]} pass, {total[FAIL]} fail, {total[WARN]} warn, {total[SKIP]} skip.**", "",
         "| Suite | What it checks | Pass | Fail | Warn | Skip | Total |",
         "|---|---|---:|---:|---:|---:|---:|"]
    for mod in SUITES:
        c = counts([x for x in checks if x.suite == mod.SUITE])
        L.append(f"| `{mod.SUITE}` | {mod.TITLE} | {c[PASS]} | {c[FAIL]} | {c[WARN]} | {c[SKIP]} | {c['total']} |")
    L += ["", "Skips are legacy formats (`archive/`, `preproduction/`) or checks whose convention the files do not show; "
          "each skip says why in `tools/studio_hub/qa_results.json`.", ""]
    for status, head in ((FAIL, "Failures"), (WARN, "Warnings")):
        rows = [c for c in checks if c.status == status]
        L += [f"## {head} ({len(rows)})", ""]
        if not rows:
            L += ["None.", ""]
            continue
        for mod in SUITES:
            sub = [c for c in rows if c.suite == mod.SUITE]
            if not sub:
                continue
            L += [f"### `{mod.SUITE}` ({len(sub)})", "", "| Check | File | Rule | Detail |", "|---|---|---|---|"]
            for c in sub:
                L.append(f"| `{_cell(c.id, 90)}` | `{_cell(c.target, 80)}` | {_cell(c.name, 80)} | {_cell(c.detail)} |")
            L.append("")
    if verification:
        L += render_verification(checks, verification)
    fixes = [c for c in checks if c.status == FAIL and c.patch]
    L += [f"## Fix patches ({len(fixes)})", "",
          "Suggested fixes for the failures above, not applied. Files under `studio/episodes/`, `studio/cast/` "
          "and `studio/tools/blender/concept_rebuild/` belong to other work streams today, so their owners apply these. "
          "Bulk patches also live in `tools/studio_hub/patches/` (`credits_missing.md`, `asset_id_fixes.csv`).", ""]
    for c in fixes:
        lang = "diff" if c.patch.lstrip().startswith(("---", "@@", "-", "+")) else "json" if c.patch.lstrip()[:1] in "{[" else "text"
        L += [f"<details><summary><code>{c.id}</code></summary>", "", f"```{lang}", c.patch.rstrip("\n"), "```", "", "</details>", ""]
    return "\n".join(L).rstrip("\n") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=REPO)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    checks = run_all(a.repo)
    results = json.dumps([c.to_dict() for c in checks], indent=1, ensure_ascii=False) + "\n"
    report = render_report(checks, load_verification(a.repo))
    out = {RESULTS: results, a.repo / REPORT_REL: report}
    if a.check:
        stale = [str(p) for p, text in out.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        for p in stale:
            print(f"stale: {p}")
        return 1 if stale else 0
    for p, text in out.items():
        p.write_text(text, encoding="utf-8")
    c = counts(checks)
    print(f"{c['total']} checks: {c[PASS]} pass, {c[FAIL]} fail, {c[WARN]} warn, {c[SKIP]} skip")
    return 1 if (a.strict and c[FAIL]) else 0


if __name__ == "__main__":
    sys.exit(main())
