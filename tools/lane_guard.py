#!/usr/bin/env python3
"""Lane guard: does this branch stay inside its lane's folders, and does it clash with other open PRs?

Five Claude accounts work on the repo at once. Each owns a lane (a set of folders) defined in
.github/lanes.json. A branch may only change paths of its own lane, plus new files under the
append-only folders (studio/handoffs/). Guide: docs/TEAM_WORKFLOW.md.

    python3 tools/lane_guard.py --lane P1             # check this branch against origin/main (git, offline)
    python3 tools/lane_guard.py --lane P1 --base main # another base ref
    python3 tools/lane_guard.py --owner <path>...     # which lane owns these paths?
    python3 tools/lane_guard.py --list                # print the lanes table
    python3 tools/lane_guard.py --pr 52               # check a pull request through `gh api` (used by CI)

With --pr the lane is read from a `Lane: P1` line in the PR body. Exit 1 when a path is outside
the lane, or when the lane is missing or unknown. Paths that other open PRs also change are
reported as warnings (merge-conflict risk) and do not fail the check. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANES_FILE = ROOT / ".github" / "lanes.json"
LANE_RE = re.compile(r"^\s*\**Lane\**\s*:\s*\**\s*([A-Z]\d)\b", re.I | re.M)


def load_lanes(path: Path = LANES_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _match(path: str, entries: list[str]) -> bool:
    for e in entries:
        if (e.endswith("/") and path.startswith(e)) or path == e:
            return True
    return False


def owner_of(path: str, cfg: dict) -> str:
    """The lane that owns a path. Folder lanes first; anything unclaimed goes to the `rest` lane."""
    rest = None
    for lid, lane in cfg["lanes"].items():
        if lane.get("rest"):
            rest = lid
            continue
        if _match(path, lane.get("allowed", [])) and not _match(path, lane.get("exclude", [])):
            return lid
    return rest or "?"


def check(lane: str, files: list[tuple[str, str]], cfg: dict) -> list[str]:
    """files: (status, path) with status A/M/D/R. Returns the paths that break the lane."""
    bad = []
    for status, path in files:
        if status.startswith("A") and _match(path, cfg.get("append_only", [])):
            continue
        if owner_of(path, cfg) != lane:
            bad.append(path)
    return bad


# ---------------------------------------------------------------- inputs

def git_files(base: str) -> list[tuple[str, str]]:
    out = subprocess.run(["git", "diff", "--name-status", "-M", f"{base}...HEAD"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    files = []
    for line in out.splitlines():
        parts = line.split("\t")
        if parts[0].startswith("R"):  # rename: both the old and the new path count
            files += [("D", parts[1]), ("A", parts[2])]
        else:
            files.append((parts[0], parts[1]))
    return files


def gh_json(endpoint: str):
    out = subprocess.run(["gh", "api", "-X", "GET", endpoint], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def pr_files(repo: str, number: int) -> list[tuple[str, str]]:
    files, page = [], 1
    while True:
        batch = gh_json(f"repos/{repo}/pulls/{number}/files?per_page=100&page={page}")
        for f in batch:
            st = {"added": "A", "removed": "D", "renamed": "R"}.get(f["status"], "M")
            if st == "R":
                files += [("D", f["previous_filename"]), ("A", f["filename"])]
            else:
                files.append((st, f["filename"]))
        if len(batch) < 100:
            return files
        page += 1


def overlaps(repo: str, number: int | None, mine: set[str]) -> dict[str, list[int]]:
    """Paths of this change that other open PRs also touch."""
    hits: dict[str, list[int]] = {}
    page = 1
    while True:
        prs = gh_json(f"repos/{repo}/pulls?state=open&per_page=100&page={page}")
        for pr in prs:
            if pr["number"] == number:
                continue
            for _, p in pr_files(repo, pr["number"]):
                if p in mine:
                    hits.setdefault(p, []).append(pr["number"])
        if len(prs) < 100:
            return hits
        page += 1


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lane", help="lane id, e.g. P1")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--pr", type=int, help="check a pull request through gh api")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "Sai1234567890123/mahabharat"))
    ap.add_argument("--no-overlap", action="store_true", help="skip the open-PR overlap scan")
    ap.add_argument("--owner", nargs="+", metavar="PATH")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    cfg = load_lanes()

    if args.list:
        for lid, lane in cfg["lanes"].items():
            where = "everything no other lane owns" if lane.get("rest") else ", ".join(lane["allowed"])
            print(f"{lid}  {lane['name']:<26} {lane['account']:<28} {where}")
        return 0
    if args.owner:
        for p in args.owner:
            print(f"{owner_of(p, cfg)}  {p}")
        return 0

    lane = args.lane
    if args.pr:
        pr = gh_json(f"repos/{args.repo}/pulls/{args.pr}")
        m = LANE_RE.search(pr.get("body") or "")
        lane = lane or (m.group(1).upper() if m else None)
        files = pr_files(args.repo, args.pr)
    else:
        files = git_files(args.base)
    if lane not in cfg["lanes"]:
        print(f"FAIL: lane {lane!r} unknown. Put a line like `Lane: P1` in the PR body "
              f"(lanes: {', '.join(cfg['lanes'])}).")
        return 1

    bad = check(lane, files, cfg)
    print(f"Lane {lane} ({cfg['lanes'][lane]['name']}): {len(files)} changed path(s).")
    for p in bad:
        print(f"  OUTSIDE LANE  {p}  (owned by {owner_of(p, cfg)})")

    if not args.no_overlap:
        try:
            hits = overlaps(args.repo, args.pr, {p for _, p in files})
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"  (open-PR overlap scan skipped: {e.__class__.__name__})")
            hits = {}
        for p, nums in sorted(hits.items()):
            print(f"  WARNING overlap  {p}  also changed in PR " + ", ".join(f"#{n}" for n in nums))

    if bad:
        print(f"FAIL: {len(bad)} path(s) outside lane {lane}. Move the change to a handoff note in "
              "studio/handoffs/ for the owning lane, or ask the L0 lead.")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
