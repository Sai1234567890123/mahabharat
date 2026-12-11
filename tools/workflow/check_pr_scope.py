#!/usr/bin/env python3
"""PR scope check for the multi-account workflow (see CLAUDE.md).

Run by .github/workflows/ci.yml on every pull request. It fails when a PR:

  1. edits a generated file (the Regenerate Action rebuilds those on main after each merge);
  2. does not link a task issue with "Closes #N" (unless the PR has the `no-issue` label);
  3. changes a file outside the folders its issue claims (docs/changes/ is always allowed);
  4. adds no change note in docs/changes/.

It warns (never fails) when another open claimed issue claims an overlapping folder.

Local use, from the repo root, before opening a PR:

  python3 tools/workflow/check_pr_scope.py --issue 50            # compares with origin/main
  python3 tools/workflow/check_pr_scope.py --folders studio/cast/ docs/NEXT_TASKS.md

Only the Python standard library; GitHub is read with REST GET calls.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

GENERATED = (
    "docs/MASTER_PROGRESS_SHEET.md",
    "docs/QA_AUDIT_REPORT.md",
    "tools/studio_hub/dashboard.html",
    "tools/studio_hub/qa_results.json",
)
ALWAYS_ALLOWED = ("docs/changes/",)
NOTES_DIR = "docs/changes/"
CLAIM_PREFIX = "acct:"
FOLDERS_HEADING = re.compile(r"^#{2,4}\s*folders\b", re.I)
CLOSES_RE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)\b", re.I)


# ---------------------------------------------------------------- pure helpers (tested)

def parse_folders(issue_body: str) -> list[str]:
    """Paths listed under the issue's "Folders ..." heading: one per line, bullets and
    backticks allowed. A path ending in "/" is a folder; anything else is one exact file."""
    out, inside = [], False
    for raw in (issue_body or "").splitlines():
        line = raw.strip()
        if FOLDERS_HEADING.match(line):
            inside = True
            continue
        if inside and line.startswith("#"):
            break
        if not inside or not line or line.lower() in ("_no response_",):
            continue
        ticks = re.findall(r"`([^`]+)`", line)
        cands = ticks or [re.sub(r"^[-*+]\s*(\[[ xX]\]\s*)?", "", line).split()[0]]
        for c in cands:
            c = c.strip().lstrip("./")
            if c and c not in out:
                out.append(c)
    return out


def is_allowed(path: str, folders: list[str]) -> bool:
    for f in list(folders) + list(ALWAYS_ALLOWED):
        if f.endswith("/"):
            if path.startswith(f):
                return True
        elif path == f or path.startswith(f + "/"):
            return True
    return False


def overlaps(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    def norm(p):
        return p if p.endswith("/") else p + "/"
    hits = []
    for x in a:
        for y in b:
            nx, ny = norm(x), norm(y)
            if nx.startswith(ny) or ny.startswith(nx):
                hits.append((x, y))
    return hits


def linked_issue(pr_body: str) -> int | None:
    m = CLOSES_RE.search(pr_body or "")
    return int(m.group(1)) if m else None


def evaluate(changed: list[str], added: list[str], folders: list[str] | None,
             no_issue: bool) -> tuple[list[str], list[str]]:
    """Return (errors, notes)."""
    errors, notes = [], []
    gen = sorted(p for p in changed if p in GENERATED)
    if gen:
        errors.append("Generated files are rebuilt on main after merge; drop them from this PR "
                      "(git checkout origin/main -- <file>): " + ", ".join(gen))
    if folders is None and not no_issue:
        errors.append('No task issue linked. Put "Closes #N" in the PR description, or ask sai '
                      "to add the `no-issue` label for a one-off PR.")
    if folders is not None:
        if not folders:
            errors.append("The linked issue lists no folders under its Folders heading.")
        else:
            outside = sorted(p for p in changed if p not in GENERATED and not is_allowed(p, folders))
            if outside:
                shown = outside[:30] + ([f"... and {len(outside) - 30} more"] if len(outside) > 30 else [])
                errors.append("Files outside the folders the issue claims (claim them in the issue, "
                              "or move the work to another task):\n    " + "\n    ".join(shown))
    if not any(p.startswith(NOTES_DIR) and p.endswith(".md") and not p.endswith("README.md") for p in added):
        errors.append("No change note added. Add docs/changes/YYYY-MM-DD-<slug>.md "
                      "(see docs/changes/README.md).")
    return errors, notes


# ---------------------------------------------------------------- git and GitHub

def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout


def diff_files(base: str) -> tuple[list[str], list[str]]:
    changed = [l for l in git("diff", "--name-only", "--no-renames", f"{base}...HEAD").splitlines() if l]
    added = [l for l in git("diff", "--name-only", "--no-renames", "--diff-filter=A", f"{base}...HEAD").splitlines() if l]
    return changed, added


def gh_get(path: str):
    repo = os.environ.get("GITHUB_REPOSITORY", "sai1234567890123/mahabharat")
    url = f"https://api.github.com/repos/{repo}/{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "mahabharat-scope-check"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check a PR stays inside its claimed task.")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--issue", type=int, help="task issue number (default: from the PR event)")
    ap.add_argument("--folders", nargs="*", help="check against these folders instead of an issue")
    a = ap.parse_args(argv)

    pr_body, labels = "", []
    ev = os.environ.get("GITHUB_EVENT_PATH")
    if ev and Path(ev).is_file():
        pr = json.loads(Path(ev).read_text()).get("pull_request") or {}
        pr_body = pr.get("body") or ""
        labels = [l["name"] for l in pr.get("labels", [])]
    no_issue = "no-issue" in labels

    issue_no = a.issue or linked_issue(pr_body)
    folders = None
    warnings = []
    if a.folders is not None:
        folders = a.folders
    elif issue_no:
        issue = gh_get(f"issues/{issue_no}")
        folders = parse_folders(issue.get("body") or "")
        claims = [l["name"] for l in issue.get("labels", []) if l["name"].startswith(CLAIM_PREFIX)]
        if not claims:
            warnings.append(f"Issue #{issue_no} has no {CLAIM_PREFIX}* claim label.")
        try:
            others = gh_get("issues?state=open&per_page=100")
        except Exception as e:  # warnings only
            others, _ = [], warnings.append(f"could not list open issues: {e}")
        for o in others:
            if o.get("number") == issue_no or "pull_request" in o:
                continue
            if not any(l["name"].startswith(CLAIM_PREFIX) for l in o.get("labels", [])):
                continue
            hit = overlaps(folders, parse_folders(o.get("body") or ""))
            if hit:
                warnings.append(f"Issue #{o['number']} ({o.get('title','')}) also claims "
                                + ", ".join(f"{x} ~ {y}" for x, y in hit[:5]))

    changed, added = diff_files(a.base)
    errors, _ = evaluate(changed, added, folders, no_issue)

    print(f"Changed files: {len(changed)}; issue: {'#' + str(issue_no) if issue_no else 'none'}; "
          f"claimed folders: {', '.join(folders) if folders else '-'}")
    for w in warnings:
        print(f"::warning::{w}" if os.environ.get("GITHUB_ACTIONS") else f"WARNING: {w}")
    if errors:
        for e in errors:
            if os.environ.get("GITHUB_ACTIONS"):
                print(f"::error::{e.splitlines()[0]}")
            print("FAIL: " + e)
        return 1
    print("PASS: this PR stays inside its task.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
