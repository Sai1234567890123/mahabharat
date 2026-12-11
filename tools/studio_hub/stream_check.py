#!/usr/bin/env python3
"""Parallel-stream guard: are today's four branches staying inside their own folders?

For each stream branch this lists the files it changed against `main` (three-dot diff, i.e. from
the merge base), flags every changed path outside that stream's allowed folders, flags every path
changed by two or more streams (merge-conflict risk), and lists the pull requests opened from it.

    python3 tools/studio_hub/stream_check.py             # offline: read data/streams_snapshot.json
    python3 tools/studio_hub/stream_check.py --refresh   # re-read GitHub with `gh api` (REST GET only)
    python3 tools/studio_hub/stream_check.py --md        # also write tools/studio_hub/STREAMS.md
    python3 tools/studio_hub/stream_check.py --strict    # exit 1 on any violation or overlap

The only network calls are in fetch_snapshot() and go through `gh api` with GET. Everything else
works on the snapshot dict, so the table and STREAMS.md regenerate byte-identically from the same
snapshot. The compare API returns at most 300 files; when a branch hits that cap the file list is
rebuilt from a recursive git-tree diff (merge base vs head), which has no cap.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

HUB = Path(__file__).resolve().parent
SNAPSHOT = HUB / "data" / "streams_snapshot.json"
STREAMS_MD = HUB / "STREAMS.md"
REPO_SLUG = "Sai1234567890123/mahabharat"
BASE = "main"
COMPARE_FILE_CAP = 300

# Allowed paths per stream. An entry ending in "/" is a folder (anything under it); any other entry
# is one exact file.
STREAMS: list[dict] = [
    {"id": "T1", "name": "concept rebuild w2", "branch": "claude/duet-t1-concept-rebuild-w2",
     "allowed": ["studio/tools/blender/concept_rebuild/"]},
    {"id": "T2", "name": "worlds and India assets", "branch": "claude/duet-t2-worlds-and-india-assets",
     "allowed": ["studio/assets/india_pack/", "studio/fx/dwaraka_water/", "world/unbuilt_worlds/"]},
    {"id": "T3", "name": "series episodes and cast", "branch": "claude/duet-t3-series-episodes-cast",
     "allowed": ["studio/episodes/", "studio/cast/"]},
    {"id": "T4", "name": "production hub and QA automation", "branch": "claude/duet-t4-prod-hub-qa-automation",
     "allowed": ["tools/studio_hub/", "studio/tools/moves_automation/", "docs/MASTER_PROGRESS_SHEET.md",
                 "docs/QA_AUDIT_REPORT.md", "docs/NAVEEN_5090_RUNBOOK.md"]},
]

# T1 was asked to start from the head of PR #37.
T1_BASE_PR = 37


# ----------------------------------------------------------------------------------------------
# Pure analysis (no network, no clock)
# ----------------------------------------------------------------------------------------------

def is_allowed(path: str, allowed: list[str]) -> bool:
    for a in allowed:
        if a.endswith("/"):
            if path.startswith(a):
                return True
        elif path == a:
            return True
    return False


def touched_paths(stream: dict) -> list[str]:
    """Every path a stream's diff touches: new and old names of renames included."""
    out = set()
    for f in stream.get("files") or []:
        out.add(f["path"])
        if f.get("previous_path"):
            out.add(f["previous_path"])
    return sorted(out)


def analyze(snapshot: dict) -> dict:
    """Violations per stream and pairwise overlaps. Deterministic: everything sorted."""
    streams = sorted(snapshot.get("streams", []), key=lambda s: s["id"])
    per: dict[str, dict] = {}
    paths_by_stream: dict[str, set[str]] = {}
    for s in streams:
        pushed = bool(s.get("pushed"))
        paths = touched_paths(s) if pushed else []
        paths_by_stream[s["id"]] = set(paths)
        violations = [p for p in paths if not is_allowed(p, s.get("allowed", []))]
        per[s["id"]] = {
            "branch": s["branch"],
            "pushed": pushed,
            "files_changed": len(s.get("files") or []) if pushed else 0,
            "violations": violations,
            "prs": sorted(s.get("prs") or [], key=lambda p: p["number"]),
        }
    pair_overlaps = []
    for a, b in combinations(sorted(paths_by_stream), 2):
        common = sorted(paths_by_stream[a] & paths_by_stream[b])
        if common:
            pair_overlaps.append({"streams": [a, b], "paths": common})
    by_path: dict[str, list[str]] = {}
    for sid, paths in paths_by_stream.items():
        for p in paths:
            by_path.setdefault(p, []).append(sid)
    overlap_paths = {p: sorted(ids) for p, ids in sorted(by_path.items()) if len(ids) > 1}
    for sid in per:
        per[sid]["overlaps"] = sorted(p for p, ids in overlap_paths.items() if sid in ids)
    ok = not overlap_paths and not any(v["violations"] for v in per.values())
    return {"streams": per, "pair_overlaps": pair_overlaps, "overlap_paths": overlap_paths, "ok": ok}


def folder_summary(stream: dict, depth: int = 3, max_subfolders: int = 12) -> list[tuple[str, int]]:
    """File counts grouped by allowed folder plus one level below it (other paths: first `depth` parts)."""
    counts: dict[str, int] = {}
    allowed = sorted((a for a in stream.get("allowed", []) if a.endswith("/")), key=len, reverse=True)
    for f in stream.get("files") or []:
        path = f["path"]
        root = next((a for a in allowed if path.startswith(a)), None)
        if root is not None:
            rest = path[len(root):].split("/")
            key = root + (rest[0] + "/" if len(rest) > 1 else "")
        elif is_allowed(path, stream.get("allowed", [])):
            key = path
        else:
            parts = path.split("/")
            key = "/".join(parts[:depth]) + ("/" if len(parts) > depth else "")
        counts[key] = counts.get(key, 0) + 1
    # Collapse a root with many subfolders (e.g. one folder per cast member) into one row.
    for root in allowed:
        subs = [k for k in counts if k.startswith(root) and k != root and k.endswith("/")]
        if len(subs) > max_subfolders:
            n = sum(counts.pop(k) for k in subs)
            label = f"{root}* ({len(subs)} subfolders)"
            counts[label] = counts.get(label, 0) + n
    return sorted(counts.items())


def pr_label(p: dict) -> str:
    state = "merged" if p.get("merged") else p.get("state", "?")
    if p.get("draft") and state == "open":
        state = "draft"
    return f"#{p['number']} {state}"


def render_table(snapshot: dict, result: dict) -> str:
    rows = [("Stream", "Branch", "Pushed", "Ahead/behind", "Files", "Violations", "Overlaps", "PRs")]
    for s in sorted(snapshot.get("streams", []), key=lambda s: s["id"]):
        r = result["streams"][s["id"]]
        ab = f"{s.get('ahead_by', '-')}/{s.get('behind_by', '-')}" if r["pushed"] else "-"
        rows.append((s["id"], s["branch"], "yes" if r["pushed"] else "not pushed yet", ab,
                     str(r["files_changed"]), str(len(r["violations"])), str(len(r["overlaps"])),
                     ", ".join(pr_label(p) for p in r["prs"]) or "none"))
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    lines = ["  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip() for row in rows]
    lines.insert(1, "  ".join("-" * w for w in widths))
    out = [f"Streams vs {snapshot.get('base', BASE)} (snapshot fetched {snapshot.get('fetched_at', '?')})", ""]
    out += lines
    for sid, r in sorted(result["streams"].items()):
        for p in r["violations"]:
            out.append(f"VIOLATION {sid}: {p}")
    for p, ids in result["overlap_paths"].items():
        out.append(f"OVERLAP {'+'.join(ids)}: {p}")
    t1 = snapshot.get("t1_base_check")
    if t1:
        out.append("")
        out.append(t1_sentence(t1))
    out.append("")
    out.append("OK: folders disjoint, no overlaps" if result["ok"] else "NOT OK: see violations/overlaps above")
    return "\n".join(out) + "\n"


def t1_sentence(t1: dict) -> str:
    if not t1.get("available"):
        return f"T1 base check (PR #{t1.get('pr')}): not available ({t1.get('note', 'no data')})."
    if t1.get("pr_head_is_merge_base"):
        verdict = "yes: the merge base of T1 with main is exactly the PR head"
    elif t1.get("pr_head_ancestor_of_branch"):
        verdict = "yes: the PR head is an ancestor of the T1 head (not the merge base with main)"
    else:
        verdict = "no: the PR head is not an ancestor of the T1 head"
    return (f"T1 based on PR #{t1['pr']} head ({t1['pr_head_ref']} @ {t1['pr_head_sha'][:12]}, PR {t1['pr_state']}): "
            f"{verdict}. T1 merge base with main: {t1['branch_merge_base'][:12]}; "
            f"compare PR-head...T1 = {t1['pr_head_vs_branch_status']} "
            f"(T1 ahead {t1.get('pr_head_vs_branch_ahead_by')}, behind {t1.get('pr_head_vs_branch_behind_by')}).")


def render_md(snapshot: dict, result: dict) -> str:
    L = ["# Parallel streams: folder guard", "",
         f"Generated by `python3 tools/studio_hub/stream_check.py --md` from `tools/studio_hub/data/streams_snapshot.json` "
         f"(fetched {snapshot.get('fetched_at', '?')} with `gh api`, REST GET only). Diffs are three-dot against "
         f"`{snapshot.get('base', BASE)}` (merge base to branch head). Refresh with `--refresh`.", "",
         "**Overall: " + ("OK, every stream stays in its folders and no path is changed by two streams."
                           if result["ok"] else "NOT OK, see violations and overlaps below.") + "**", "",
         "| Stream | Branch | Pushed | Ahead / behind main | Files changed | Violations | Overlaps | PRs |",
         "|---|---|---|---|---|---|---|---|"]
    streams = sorted(snapshot.get("streams", []), key=lambda s: s["id"])
    for s in streams:
        r = result["streams"][s["id"]]
        ab = f"{s.get('ahead_by')} / {s.get('behind_by')}" if r["pushed"] else "-"
        L.append(f"| {s['id']} {s.get('name', '')} | `{s['branch']}` | {'yes' if r['pushed'] else 'not pushed yet'} | {ab} | "
                 f"{r['files_changed']} | {len(r['violations'])} | {len(r['overlaps'])} | "
                 f"{', '.join(pr_label(p) for p in r['prs']) or 'none'} |")
    L += ["", "## Allowed folders", ""]
    for s in streams:
        L.append(f"- **{s['id']}**: " + ", ".join(f"`{a}`" for a in s.get("allowed", [])))
    L += ["", "## Violations (changed outside the stream's folders)", ""]
    any_v = False
    for sid, r in sorted(result["streams"].items()):
        for p in r["violations"]:
            any_v = True
            L.append(f"- {sid}: `{p}`")
    if not any_v:
        L.append("None.")
    L += ["", "## Overlaps (same path changed in two or more branches)", ""]
    if result["overlap_paths"]:
        for p, ids in result["overlap_paths"].items():
            L.append(f"- {' + '.join(ids)}: `{p}`")
    else:
        L.append("None.")
    t1 = snapshot.get("t1_base_check")
    if t1:
        L += ["", f"## T1 base (asked to start from PR #{t1.get('pr')} head)", "", t1_sentence(t1)]
    L += ["", "## Per stream", ""]
    for s in streams:
        r = result["streams"][s["id"]]
        L.append(f"### {s['id']} `{s['branch']}`")
        L.append("")
        if not r["pushed"]:
            L += ["Not pushed yet (compare returned 404).", ""]
            continue
        L.append(f"Head `{(s.get('head_sha') or '')[:12]}`, merge base `{(s.get('merge_base') or '')[:12]}`, "
                 f"{s.get('commits', '?')} commit(s), file list from {s.get('files_source', '?')}.")
        L.append("")
        if r["prs"]:
            for p in r["prs"]:
                L.append(f"- PR {pr_label(p)}: {p.get('title', '')}")
            L.append("")
        L += ["| Folder | Files |", "|---|---|"]
        for folder, n in folder_summary(s):
            L.append(f"| `{folder}` | {n} |")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


# ----------------------------------------------------------------------------------------------
# Network (gh api, GET only)
# ----------------------------------------------------------------------------------------------

class NotFound(Exception):
    pass


def gh_get(path: str):
    proc = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, text=True)
    if proc.returncode != 0:
        if "HTTP 404" in proc.stderr or '"status":"404"' in proc.stdout:
            raise NotFound(path)
        raise RuntimeError(f"gh api {path} failed: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _tree(repo: str, commit_sha: str) -> dict[str, str]:
    tree_sha = gh_get(f"repos/{repo}/commits/{commit_sha}")["commit"]["tree"]["sha"]
    t = gh_get(f"repos/{repo}/git/trees/{tree_sha}?recursive=1")
    if t.get("truncated"):
        raise RuntimeError(f"tree of {commit_sha} is truncated; cannot list files completely")
    return {e["path"]: e["sha"] for e in t["tree"] if e["type"] == "blob"}


def tree_diff(repo: str, base_sha: str, head_sha: str) -> list[dict]:
    a, b = _tree(repo, base_sha), _tree(repo, head_sha)
    out = []
    for p in sorted(set(a) | set(b)):
        if p not in a:
            out.append({"path": p, "status": "added"})
        elif p not in b:
            out.append({"path": p, "status": "removed"})
        elif a[p] != b[p]:
            out.append({"path": p, "status": "modified"})
    return out


def fetch_stream(repo: str, base: str, s: dict) -> dict:
    rec = {k: s[k] for k in ("id", "name", "branch", "allowed")}
    try:
        cmp = gh_get(f"repos/{repo}/compare/{base}...{s['branch']}?per_page=100")
    except NotFound:
        rec.update(pushed=False, files=[], prs=fetch_prs(repo, s["branch"]))
        return rec
    raw = list(cmp.get("files") or [])  # not paginated: page>1 only pages commits; capped at 300 files
    head_sha = gh_get(f"repos/{repo}/commits/{s['branch']}")["sha"]
    mb = cmp["merge_base_commit"]["sha"]
    if len(raw) >= COMPARE_FILE_CAP:
        files = tree_diff(repo, mb, head_sha)
        source = f"git tree diff (compare API capped at {COMPARE_FILE_CAP} files)"
    else:
        seen = {}
        for f in raw:
            d = {"path": f["filename"], "status": f["status"]}
            if f.get("previous_filename"):
                d["previous_path"] = f["previous_filename"]
            seen[d["path"]] = d
        files = [seen[k] for k in sorted(seen)]
        source = "compare API"
    rec.update(pushed=True, status=cmp.get("status"), ahead_by=cmp.get("ahead_by"), behind_by=cmp.get("behind_by"),
               commits=cmp.get("total_commits"), merge_base=mb, head_sha=head_sha, files_source=source,
               files=files, prs=fetch_prs(repo, s["branch"]))
    return rec


def fetch_prs(repo: str, branch: str) -> list[dict]:
    owner = repo.split("/")[0]
    prs = gh_get(f"repos/{repo}/pulls?state=all&per_page=100&head={owner}:{branch}")
    return sorted(({"number": p["number"], "state": p["state"], "merged": bool(p.get("merged_at")),
                    "draft": bool(p.get("draft")), "title": p.get("title", ""), "base": p["base"]["ref"]}
                   for p in prs), key=lambda p: p["number"])


def fetch_t1_base(repo: str, streams: list[dict]) -> dict:
    t1 = next((s for s in streams if s["id"] == "T1"), None)
    out = {"pr": T1_BASE_PR, "available": False}
    try:
        pr = gh_get(f"repos/{repo}/pulls/{T1_BASE_PR}")
    except (NotFound, RuntimeError) as e:
        out["note"] = f"PR lookup failed: {e}"
        return out
    out.update(pr_head_ref=pr["head"]["ref"], pr_head_sha=pr["head"]["sha"],
               pr_state="merged" if pr.get("merged_at") else pr["state"])
    if not t1 or not t1.get("pushed"):
        out["note"] = "T1 not pushed yet"
        return out
    cmp = gh_get(f"repos/{repo}/compare/{pr['head']['sha']}...{t1['branch']}?per_page=1")
    out.update(available=True, branch_merge_base=t1["merge_base"],
               pr_head_is_merge_base=t1["merge_base"] == pr["head"]["sha"],
               pr_head_vs_branch_status=cmp["status"], pr_head_vs_branch_ahead_by=cmp["ahead_by"],
               pr_head_vs_branch_behind_by=cmp["behind_by"],
               pr_head_ancestor_of_branch=cmp["status"] in ("ahead", "identical"))
    return out


def fetch_snapshot(repo: str = REPO_SLUG, base: str = BASE) -> dict:
    streams = [fetch_stream(repo, base, s) for s in STREAMS]
    return {
        "_about": "Changed files per parallel stream branch vs main, read with `gh api` (REST GET only) by "
                  "tools/studio_hub/stream_check.py --refresh. Offline runs read this file.",
        "repo": repo, "base": base,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "streams": sorted(streams, key=lambda s: s["id"]),
        "t1_base_check": fetch_t1_base(repo, streams),
    }


def write_snapshot(snap: dict, path: Path = SNAPSHOT) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snap, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def load_snapshot(path: Path = SNAPSHOT) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--refresh", action="store_true", help="re-read GitHub with gh api (GET only) and rewrite the snapshot")
    ap.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    ap.add_argument("--md", nargs="?", const=STREAMS_MD, type=Path, default=None, help="write STREAMS.md (or the given path)")
    ap.add_argument("--json", action="store_true", help="print the analysis as JSON instead of the table")
    ap.add_argument("--strict", action="store_true", help="exit 1 on any violation or overlap")
    args = ap.parse_args(argv)
    if args.refresh:
        snap = fetch_snapshot()
        write_snapshot(snap, args.snapshot)
    else:
        snap = load_snapshot(args.snapshot)
    result = analyze(snap)
    if args.json:
        print(json.dumps(result, indent=1, sort_keys=True))
    else:
        sys.stdout.write(render_table(snap, result))
    if args.md:
        Path(args.md).write_text(render_md(snap, result), encoding="utf-8")
    return 1 if (args.strict and not result["ok"]) else 0


if __name__ == "__main__":
    sys.exit(main())
