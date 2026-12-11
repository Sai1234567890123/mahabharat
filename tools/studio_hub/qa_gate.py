"""Ratchet gate for the studio_hub QA suites: fail only on NEW failures.

    python3 tools/studio_hub/qa_gate.py                    # whole repo vs qa_baseline.json
    python3 tools/studio_hub/qa_gate.py --changed-only     # only checks whose target this branch touched
    python3 tools/studio_hub/qa_gate.py --json             # machine-readable result on stdout
    python3 tools/studio_hub/qa_gate.py --update-baseline  # accept the current results as the new baseline

It runs every suite in run_qa.SUITES in-process (read-only, nothing written except the
baseline on --update-baseline) and compares each check's status with qa_baseline.json,
which maps check id -> status. Exit 1 when:
  * a check is `fail` now but was pass / warn / skip / absent in the baseline, or
  * a suite raised an exception (its traceback summary is printed).
Known failures already in the baseline do not block. Fixed checks, new checks, removed checks
and other status moves (pass -> warn, ...) are reported but never block; run
--update-baseline to ratchet them in. See QA_GATE.md.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_qa  # noqa: E402
from qa_common import FAIL, PASS, REPO, SKIP, WARN  # noqa: E402

BASELINE = HERE / "qa_baseline.json"
BASELINE_VERSION = 1
_RANK = {PASS: 0, SKIP: 1, WARN: 2, FAIL: 3}   # worst status wins when an id repeats
# Changing these files can move any check, so --changed-only falls back to the full gate.
GLOBAL_FILES = {"tools/studio_hub/run_qa.py", "tools/studio_hub/qa_common.py", "tools/studio_hub/qa_gate.py"}


# ---------------------------------------------------------------- running the suites

def _suite_name(mod) -> str:
    return getattr(mod, "SUITE", getattr(mod, "__name__", repr(mod)))


def _error_entry(suite: str, exc: BaseException) -> dict:
    tb = traceback.extract_tb(exc.__traceback__)
    where = ""
    if tb:
        f = tb[-1]
        where = f"{Path(f.filename).name}:{f.lineno} in {f.name}"
    return {
        "suite": suite,
        "error": "".join(traceback.format_exception_only(type(exc), exc)).strip(),
        "where": where,
        "traceback": [f"{Path(f.filename).name}:{f.lineno} in {f.name}: {(f.line or '').strip()}" for f in tb[-4:]],
    }


def collect(repo: Path) -> tuple[list, list[dict]]:
    """Return (checks, suite_errors). Uses run_qa.run_all; if it raises, re-runs suite by suite
    so the healthy suites still report and the broken one is named."""
    try:
        return list(run_qa.run_all(repo)), []
    except Exception as first:  # noqa: BLE001 - any suite crash is a gate failure, not a gate crash
        checks, errors = [], []
        for mod in run_qa.SUITES:
            try:
                checks.extend(mod.run(repo))
            except Exception as exc:  # noqa: BLE001
                errors.append(_error_entry(_suite_name(mod), exc))
        if not errors:  # run_all itself failed (e.g. sorting a bad Check); report that
            errors.append(_error_entry("run_all", first))
        return sorted(checks, key=lambda c: (c.suite, c.id)), errors


def status_map(checks) -> tuple[dict, dict, list[str]]:
    """id -> status (worst wins on duplicates), id -> check, duplicate ids."""
    statuses, by_id, dupes = {}, {}, set()
    for c in checks:
        if c.id in statuses:
            dupes.add(c.id)
            if _RANK.get(c.status, 3) <= _RANK.get(statuses[c.id], 3):
                continue
        statuses[c.id] = c.status
        by_id[c.id] = c
    return statuses, by_id, sorted(dupes)


# ---------------------------------------------------------------- baseline

def load_baseline(path: Path) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return dict(data.get("checks", data))  # tolerate a bare {id: status} file


def render_baseline(checks) -> str:
    statuses, _, _ = status_map(checks)
    counts = {s: 0 for s in (PASS, FAIL, WARN, SKIP)}
    for s in statuses.values():
        counts[s] = counts.get(s, 0) + 1
    counts["total"] = len(statuses)
    doc = {
        "about": "Ratchet baseline for tools/studio_hub/qa_gate.py: check id -> status. "
                 "Regenerate with `python3 tools/studio_hub/qa_gate.py --update-baseline`; do not edit by hand.",
        "version": BASELINE_VERSION,
        "counts": counts,
        "checks": dict(sorted(statuses.items())),
    }
    return json.dumps(doc, indent=1, ensure_ascii=False, sort_keys=False) + "\n"


# ---------------------------------------------------------------- --changed-only

def _git(repo: Path, *args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)
    return p.returncode, p.stdout if p.returncode == 0 else p.stderr


def default_base(repo: Path) -> str | None:
    for ref in ("origin/main", "main"):
        if _git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")[0] == 0:
            return ref
    return None


def changed_files(repo: Path, base: str | None) -> tuple[set[str] | None, list[str]]:
    """Files changed on this branch vs base (merge-base diff), plus uncommitted and untracked
    files. Returns (None, notes) when it cannot tell, so the caller runs the full gate."""
    notes = []
    if base is None:
        return None, ["no base ref (origin/main or main) found; running the full gate"]
    rc, out = _git(repo, "diff", "--name-only", "--no-renames", f"{base}...HEAD")
    if rc != 0:
        # Shallow clone or unrelated histories: no merge base. A two-dot diff is a superset
        # (it also lists files that changed on the base side), which is safe for a gate.
        rc, out = _git(repo, "diff", "--name-only", "--no-renames", base, "HEAD")
        if rc != 0:
            return None, [f"git diff against {base} failed ({out.strip().splitlines()[-1:] or ['?']}); running the full gate"]
        notes.append(f"no merge base with {base} (shallow clone?); used a two-dot diff, which may include extra files")
    files = {l.strip() for l in out.splitlines() if l.strip()}
    for args in (("diff", "--name-only", "--no-renames", "HEAD"), ("ls-files", "--others", "--exclude-standard")):
        rc, extra = _git(repo, *args)
        if rc == 0:
            files |= {l.strip() for l in extra.splitlines() if l.strip()}
    return files, notes


def target_paths(target: str) -> list[str]:
    """Pull repo paths out of a Check.target such as 'a/shots.json#A01', 'CREDITS.md:15',
    'x.csv, y.csv', 'a.csv vs b.md', 'studio/refs/library (10 rows)', 'REF-*_analysis.md'."""
    out = []
    for tok in re.split(r"\s*,\s*|\s+vs\s+|\s+", target.strip()):
        tok = tok.split("#", 1)[0]
        tok = re.sub(r":\d+(-\d+)?$", "", tok).rstrip("/")
        if tok and not tok.startswith("(") and ("/" in tok or "." in tok):
            out.append(tok)
    return out


def touches(target: str, files: set[str]) -> bool:
    for p in target_paths(target):
        for f in files:
            if f == p or f.startswith(p + "/") or fnmatch.fnmatchcase(f, p):
                return True
    return False


def suites_with_changed_code(repo: Path, files: set[str]) -> set[str]:
    out = set()
    for mod in run_qa.SUITES:
        src = getattr(mod, "__file__", None)
        if not src:
            continue
        try:
            rel = Path(src).resolve().relative_to(repo.resolve()).as_posix()
        except ValueError:
            continue
        if rel in files:
            out.add(_suite_name(mod))
    return out


# ---------------------------------------------------------------- comparing

def compare(current: dict, current_checks: dict, baseline: dict, *, keep=None, errored_suites=()) -> dict:
    """keep(id) -> bool limits which ids are compared (for --changed-only)."""
    keep = keep or (lambda _id: True)
    newly_failing, newly_fixed, new_checks, moved, removed = [], [], [], [], []
    for cid in sorted(current):
        if not keep(cid):
            continue
        now, before = current[cid], baseline.get(cid)
        c = current_checks[cid]
        row = {"id": cid, "suite": c.suite, "target": c.target, "before": before, "now": now, "detail": c.detail}
        if now == FAIL and before != FAIL:
            newly_failing.append(row)
        elif before == FAIL and now != FAIL:
            newly_fixed.append(row)
        elif before is None:
            new_checks.append(row)
        elif before != now:
            moved.append(row)
        if before is None and now == FAIL:
            new_checks.append(row)  # a brand-new failing check is both "new" and "newly failing"
    errored = tuple(f"{s}/" for s in errored_suites)
    for cid in sorted(set(baseline) - set(current)):
        if not keep(cid) or cid.startswith(errored):
            continue
        removed.append({"id": cid, "before": baseline[cid]})
    return {"newly_failing": newly_failing, "newly_fixed": newly_fixed, "new_checks": new_checks,
            "status_changes": moved, "removed_checks": removed}


def gate(repo: Path, baseline_path: Path, *, changed_only: bool = False, base: str | None = None) -> dict:
    checks, errors = collect(repo)
    current, by_id, dupes = status_map(checks)
    baseline = load_baseline(baseline_path)
    notes = []
    if baseline is None:
        notes.append(f"no baseline at {baseline_path.name}; every current failure counts as new "
                     "(run with --update-baseline to create it)")
        baseline = {}
    if dupes:
        notes.append(f"{len(dupes)} duplicate check id(s); the worst status was used: " + ", ".join(dupes[:5]))

    keep, files, scope = None, None, "full"
    if changed_only:
        base = base or default_base(repo)
        files, more = changed_files(repo, base)
        notes += more
        if files is not None and files & GLOBAL_FILES:
            notes.append("shared QA code changed (run_qa.py / qa_common.py / qa_gate.py); running the full gate")
            files = None
        if files is not None:
            scope = f"changed-only vs {base}"
            code_suites = suites_with_changed_code(repo, files)
            if code_suites:
                notes.append("suite code changed, all its checks compared: " + ", ".join(sorted(code_suites)))
            # Removed checks have no target in the baseline, so in changed-only mode they are
            # kept only when their suite's own code changed.
            keep = (lambda cid: (cid in by_id and (by_id[cid].suite in code_suites or touches(by_id[cid].target, files)))
                    or (cid not in by_id and cid.split("/", 1)[0] in code_suites))

    diff = compare(current, by_id, baseline, keep=keep, errored_suites=[e["suite"] for e in errors])
    counts = {s: 0 for s in (PASS, FAIL, WARN, SKIP)}
    for s in current.values():
        counts[s] = counts.get(s, 0) + 1
    counts["total"] = len(current)
    ok = not diff["newly_failing"] and not errors
    return {"ok": ok, "scope": scope, "baseline": baseline_path.name, "counts": counts,
            "compared": sum(1 for cid in current if keep is None or keep(cid)),
            "changed_files": sorted(files) if files is not None else None,
            "suite_errors": errors, "notes": notes, **diff}


# ---------------------------------------------------------------- output

def _short(s: str, n: int = 140) -> str:
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def render_text(r: dict) -> str:
    c = r["counts"]
    L = [f"QA gate ({r['scope']}): {c['total']} checks now, {c[FAIL]} fail, {c[WARN]} warn, {c[SKIP]} skip; "
         f"{r['compared']} compared with {r['baseline']}"]
    L += [f"  note: {n}" for n in r["notes"]]
    if r["changed_files"] is not None:
        L.append(f"  changed files: {len(r['changed_files'])}")
    for e in r["suite_errors"]:
        L += ["", f"SUITE ERROR {e['suite']}: {e['error']}" + (f"  ({e['where']})" if e["where"] else "")]
        L += [f"    {t}" for t in e["traceback"]]
    sections = (("NEWLY FAILING (blocks)", "newly_failing", True), ("Newly fixed", "newly_fixed", True),
                ("New checks", "new_checks", True), ("Other status changes", "status_changes", True),
                ("Removed checks", "removed_checks", False))
    for head, key, full in sections:
        rows = r[key]
        if not rows:
            continue
        L += ["", f"{head} ({len(rows)}):"]
        for row in rows[:200]:
            if full:
                L.append(f"  {row['before'] or 'absent'} -> {row['now']}  {row['id']}")
                if key == "newly_failing":
                    L.append(f"      {row['target']}: {_short(row['detail'])}")
            else:
                L.append(f"  {row['before']} -> gone  {row['id']}")
        if len(rows) > 200:
            L.append(f"  ... {len(rows) - 200} more (use --json)")
    L.append("")
    if r["ok"]:
        L.append("PASS: no new failures.")
        if r["newly_fixed"] or r["removed_checks"] or r["new_checks"] or r["status_changes"]:
            L.append("Results moved; to ratchet them in: python3 tools/studio_hub/qa_gate.py --update-baseline")
    else:
        why = []
        if r["newly_failing"]:
            why.append(f"{len(r['newly_failing'])} new failure(s)")
        if r["suite_errors"]:
            why.append(f"{len(r['suite_errors'])} suite error(s)")
        L.append("FAIL: " + ", ".join(why) + ". Fix them, or if a failure is expected and accepted, "
                 "run --update-baseline and commit qa_baseline.json with a reason in the PR.")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=REPO)
    ap.add_argument("--baseline", type=Path, default=BASELINE)
    ap.add_argument("--changed-only", action="store_true", help="compare only checks whose target changed vs --base")
    ap.add_argument("--base", default=None, help="git ref to diff against (default origin/main, else main)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--update-baseline", action="store_true", help="rewrite the baseline from the current results")
    a = ap.parse_args(argv)

    if a.update_baseline:
        checks, errors = collect(a.repo)
        if errors:
            for e in errors:
                print(f"SUITE ERROR {e['suite']}: {e['error']} ({e['where']})", file=sys.stderr)
            print("refusing to update the baseline while a suite errors (its checks would vanish)", file=sys.stderr)
            return 1
        old = load_baseline(a.baseline) or {}
        text = render_baseline(checks)
        a.baseline.write_text(text, encoding="utf-8")
        new = json.loads(text)["checks"]
        moved = sum(1 for k in set(old) | set(new) if old.get(k) != new.get(k))
        msg = {"updated": a.baseline.name, "checks": len(new), "changed_entries": moved}
        print(json.dumps(msg) if a.json else f"wrote {a.baseline}: {len(new)} checks, {moved} baseline entries changed")
        return 0

    r = gate(a.repo, a.baseline, changed_only=a.changed_only, base=a.base)
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        sys.stdout.write(render_text(r))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
