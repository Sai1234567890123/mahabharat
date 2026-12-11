"""Check that the QA fix patches really fix what they claim, without touching the repo.

    python3 tools/studio_hub/verify_patches.py            # writes tools/studio_hub/patch_verification.json
    python3 tools/studio_hub/verify_patches.py --stdout   # print the JSON instead of writing it

The suites in run_qa.py attach a suggested fix (Check.patch) to failing checks, and write bulk
patches to tools/studio_hub/patches/. Those target files other work streams own, so they are never
applied to the real repo. This script copies the tracked tree into a scratch directory (text files
copied, large or binary files hard-linked; nothing is ever written through a link), runs every suite
there as a baseline, then applies each patch on its own, runs every suite again and records:

    fixed             the patch applied and its check no longer fails
    still_failing     the patch applied but its check still fails
    failed_to_apply   the patch could not be applied (context not found, bad JSON, ...)
    not_applicable    the patch is prose for a person (no machine-applicable part)

plus regressions: checks that did not fail before the patch and fail after it. A final run applies
every applicable per-check patch together, to catch patches that only work alone.

Patch kinds understood (exactly the shapes the qa_*.py suites emit):
    unified diff                       --- a/<f> / +++ b/<f> / @@ ... @@ (hunk header with or without
                                       line numbers; offsets tolerated; trailing "# ..." lines are notes)
    shot JSON snippet                  "# <shots.json>: add these two keys to shot <id> ..." + JSON object
    markdown table rows                "# <file.md>: add a '## <Section>' table (...) with:" + "| ... |" rows
    line replacement                   "<file>:<line>: replace <old> with <new>"
    tag-dictionary CSV rows            "<GROUP>,<tag>,<meaning>" rows, appended to the CSV the rule names
    bulk files                         patches/shot_routes.json, credits_missing.md, asset_id_fixes.csv

Output is deterministic: sorted, no timestamps, no scratch paths.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from qa_common import FAIL, REPO  # noqa: E402

OUT_REL = "tools/studio_hub/patch_verification.json"
PATCH_DIR_REL = "tools/studio_hub/patches"
TEXT_MAX = 4_000_000
BINARY_EXT = {"png", "jpg", "jpeg", "webp", "gif", "mp4", "mov", "wav", "mp3", "ogg", "blend", "blend1",
              "glb", "gltf", "fbx", "obj", "uasset", "umap", "zip", "7z", "exr", "hdr", "tif", "tiff",
              "psd", "pdf", "bin", "npz", "npy", "pt", "ckpt", "safetensors"}

FIXED, STILL, NOAPPLY, NA = "fixed", "still_failing", "failed_to_apply", "not_applicable"
OUTCOMES = (FIXED, STILL, NOAPPLY, NA)


class PatchError(Exception):
    pass


@dataclass
class Op:
    kind: str           # diff | shot_merge | md_rows | replace | csv_rows | register_ids
    path: str           # repo-relative target file
    data: object = None


@dataclass
class Parsed:
    ops: list = field(default_factory=list)
    manual: list = field(default_factory=list)   # instructions left for a person


# --------------------------------------------------------------------------- scratch copy

def tracked_files(repo: Path) -> list[str]:
    try:
        out = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True).stdout.decode("utf-8", "surrogateescape")
        files = sorted({f for f in out.split("\0") if f})
    except (OSError, subprocess.CalledProcessError):
        files = sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*")
                       if p.is_file() and ".git" not in p.relative_to(repo).parts)
    return files


def make_copy(repo: Path, dst: Path) -> int:
    n = 0
    for f in tracked_files(repo):
        src = repo / f
        if not src.is_file():
            continue
        out = dst / f
        out.parent.mkdir(parents=True, exist_ok=True)
        big = src.suffix.lower().lstrip(".") in BINARY_EXT or src.stat().st_size > TEXT_MAX
        if big:
            try:
                os.link(src, out)
            except OSError:
                shutil.copyfile(src, out)
        else:
            shutil.copyfile(src, out)
        n += 1
    return n


def _write(path: Path, data: bytes) -> None:
    """Replace a file's content without writing through a hard link into the real repo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        path.unlink()
    path.write_bytes(data)


def _read_text(path: Path) -> tuple[str, str, bool]:
    """(text without BOM, newline style, had BOM)."""
    if not path.is_file():
        raise PatchError(f"{path.name}: file not found")
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    nl = "\r\n" if "\r\n" in text else "\n"
    return text.replace("\r\n", "\n"), nl, bom


def _write_text(path: Path, text: str, nl: str = "\n", bom: bool = False) -> None:
    if nl != "\n":
        text = text.replace("\n", nl)
    _write(path, (b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))


# --------------------------------------------------------------------------- parsing

SHOT_HEAD = re.compile(r"^#\s*(\S+?):\s*add these two keys to shot (\S+)")
MD_HEAD = re.compile(r"^#\s*(\S+?\.md):\s*add a '##\s*(.+?)' table")
REPLACE = re.compile(r"^(\S+?):(\d+):\s*replace (.+?) with (.+)$")
CSV_ROW = re.compile(r"^[A-Z][A-Z0-9_]*,[^,\s]+,")
CSV_NAMED = re.compile(r"([\w.-]+\.csv)")


def parse_patch(text: str, check: dict | None = None) -> Parsed:
    check = check or {}
    lines = text.splitlines()
    out = Parsed()
    if not lines:
        return out
    if any(l.startswith("--- ") for l in lines) and any(l.startswith("+++ ") for l in lines):
        return _parse_diff(lines)
    m = SHOT_HEAD.match(lines[0])
    if m:
        try:
            obj = json.loads("\n".join(lines[1:]))
        except json.JSONDecodeError as e:
            out.ops.append(Op("bad", m.group(1), f"shot snippet is not JSON: {e}"))
            return out
        out.ops.append(Op("shot_merge", m.group(1), {m.group(2): obj}))
        return out
    m = MD_HEAD.match(lines[0])
    if m:
        rows = [l for l in lines[1:] if l.startswith("|")]
        out.manual += [l.lstrip("# ").strip() for l in lines[1:] if l.startswith("#")]
        out.ops.append(Op("md_rows", m.group(1), {"section": m.group(2).strip(), "rows": rows}))
        return out
    reps = [REPLACE.match(l) for l in lines]
    if all(reps):
        for r in reps:
            out.ops.append(Op("replace", r.group(1), (int(r.group(2)), r.group(3), r.group(4))))
        return out
    if all(CSV_ROW.match(l) for l in lines):
        named = CSV_NAMED.findall(check.get("name", "")) or CSV_NAMED.findall(check.get("detail", ""))
        target = check.get("target", "")
        if named and target:
            path = (Path(target).parent / named[-1]).as_posix()
            out.ops.append(Op("csv_rows", path, lines))
            return out
    out.manual.append(" ".join(text.split()))
    return out


def _parse_diff(lines: list[str]) -> Parsed:
    out = Parsed()
    i, cur, hunk = 0, None, None
    while i < len(lines):
        l = lines[i]
        if l.startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
            path = lines[i + 1][4:].strip()
            path = path[2:] if path.startswith("b/") else path
            cur = Op("diff", path, [])
            out.ops.append(cur)
            hunk = None
            i += 2
            continue
        if l.startswith("@@") and cur is not None:
            m = re.match(r"^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@", l)
            hunk = {"start": int(m.group(1)) if m else None, "old": [], "new": []}
            cur.data.append(hunk)
        elif hunk is not None and l[:1] in (" ", "-", "+") or (hunk is not None and l == ""):
            body = l[1:]
            if l[:1] in (" ", ""):
                hunk["old"].append(body)
                hunk["new"].append(body)
            elif l[0] == "-":
                hunk["old"].append(body)
            else:
                hunk["new"].append(body)
        elif l.startswith("\\"):
            pass
        else:
            hunk = None
            if l.strip():
                out.manual.append(l.lstrip("# ").strip())
        i += 1
    return out


# --------------------------------------------------------------------------- appliers

def _apply_diff(root: Path, op: Op) -> None:
    text, nl, bom = _read_text(root / op.path)
    trail = text.endswith("\n")
    lines = text.split("\n")
    if trail:
        lines = lines[:-1]
    shift = 0
    for h in op.data:
        old, new = h["old"], h["new"]
        if not old and not new:
            continue
        pos = _find_block(lines, old, None if h["start"] is None else h["start"] - 1 + shift)
        if pos is None:
            raise PatchError(f"{op.path}: hunk context not found" + (f" near line {h['start']}" if h["start"] else ""))
        lines[pos:pos + len(old)] = new
        shift += len(new) - len(old)
    _write_text(root / op.path, "\n".join(lines) + ("\n" if trail else ""), nl, bom)


def _find_block(lines: list[str], block: list[str], near: int | None) -> int | None:
    if not block:
        return max(0, min(near or 0, len(lines)))
    for norm in (lambda s: s, lambda s: s.rstrip()):
        b = [norm(x) for x in block]
        hits = [i for i in range(len(lines) - len(b) + 1) if [norm(x) for x in lines[i:i + len(b)]] == b]
        if hits:
            return min(hits, key=lambda i: (abs(i - near), i)) if near is not None else hits[0]
    return None


def _apply_shot_merge(root: Path, op: Op, route_status: str | None = None) -> None:
    text, nl, bom = _read_text(root / op.path)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise PatchError(f"{op.path}: not JSON ({e})")
    shots = data.get("shots") if isinstance(data, dict) else None
    if not isinstance(shots, list):
        raise PatchError(f"{op.path}: no shots list")
    by_id = {str(s.get("id")): s for s in shots if isinstance(s, dict)}
    for sid, keys in op.data.items():
        if sid not in by_id:
            raise PatchError(f"{op.path}: no shot {sid}")
        if not isinstance(keys, dict):
            raise PatchError(f"{op.path}: snippet for {sid} is not an object")
        by_id[sid].update(keys)
    if route_status and "route_status" not in data:
        data = {"route_status": route_status, **data}
    indent = _json_indent(text)
    _write_text(root / op.path, json.dumps(data, indent=indent, ensure_ascii=False) + "\n", nl, bom)


def _json_indent(text: str) -> int:
    m = re.search(r"\n( +)\"", text)
    return len(m.group(1)) if m else 2


def _apply_md_rows(root: Path, op: Op) -> None:
    text, nl, bom = _read_text(root / op.path)
    section, rows = op.data["section"], op.data["rows"]
    if not rows:
        raise PatchError(f"{op.path}: no table rows in the patch")
    lines = text.split("\n")
    heads = [i for i, l in enumerate(lines) if l.startswith("## ") and
             re.sub(r",\s*\d+\s*$", "", l[3:]).strip().lower() == section.lower()]
    if heads:
        h = heads[0]
        end = next((i for i in range(h + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
        tab = [i for i in range(h + 1, end) if lines[i].startswith("|")]
        if not tab:
            raise PatchError(f"{op.path}: section '{section}' has no table")
        ins = tab[-1] + 1
        lines[ins:ins] = rows
        m = re.match(r"^(## .*?,\s*)(\d+)\s*$", lines[h])
        if m:
            lines[h] = f"{m.group(1)}{int(m.group(2)) + len(rows)}"
    else:
        block = [f"## {section}, {len(rows)}", "", "| Title | Author | Source | Licence |", "|---|---|---|---|", *rows, ""]
        nxt = [i for i, l in enumerate(lines) if l.startswith("## ")]
        # before a trailing "No credit required"-style section if there is one, else at the end
        tail = [i for i in nxt if "no credit" in lines[i].lower()]
        ins = tail[0] if tail else len(lines)
        if ins == len(lines) and lines and lines[-1] == "":
            ins -= 1
            block = [""] + block[:-1]
        lines[ins:ins] = block
    _write_text(root / op.path, "\n".join(lines), nl, bom)


def _apply_replace(root: Path, op: Op) -> None:
    line_no, old, new = op.data
    text, nl, bom = _read_text(root / op.path)
    lines = text.split("\n")
    if not 1 <= line_no <= len(lines) or old not in lines[line_no - 1]:
        raise PatchError(f"{op.path}:{line_no}: '{old}' not on that line")
    lines[line_no - 1] = lines[line_no - 1].replace(old, new)
    _write_text(root / op.path, "\n".join(lines), nl, bom)


def _apply_csv_rows(root: Path, op: Op) -> None:
    text, nl, bom = _read_text(root / op.path)
    if text and not text.endswith("\n"):
        text += "\n"
    _write_text(root / op.path, text + "\n".join(op.data) + "\n", nl, bom)


def _apply_register_ids(root: Path, op: Op) -> None:
    """op.data: [(key column, current, suggested)] -> rename the 2nd, 3rd, ... row holding `current`."""
    text, nl, bom = _read_text(root / op.path)
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        raise PatchError(f"{op.path}: empty csv")
    head = rows[0]
    seen: dict[tuple, int] = {}
    held: dict[tuple, list] = {}
    for col, cur, sug in op.data:
        if col not in head:
            raise PatchError(f"{op.path}: no column {col}")
        ci = head.index(col)
        holders = held.setdefault((col, cur), [r for r in rows[1:] if len(r) > ci and r[ci] == cur])
        k = seen.get((col, cur), 0) + 1
        seen[(col, cur)] = k
        if len(holders) <= k:
            raise PatchError(f"{op.path}: {col}={cur} is held by {len(holders)} row(s), fix #{k} has no duplicate to rename")
        holders[k][ci] = sug
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    _write_text(root / op.path, buf.getvalue(), nl, bom)


def apply_ops(root: Path, ops: list) -> None:
    for op in ops:
        if op.kind == "bad":
            raise PatchError(str(op.data))
        if ".." in Path(op.path).parts or Path(op.path).is_absolute():
            raise PatchError(f"{op.path}: path leaves the repo")
        fn = {"diff": _apply_diff, "shot_merge": _apply_shot_merge, "md_rows": _apply_md_rows,
              "replace": _apply_replace, "csv_rows": _apply_csv_rows, "register_ids": _apply_register_ids}[op.kind]
        fn(root, op)


# --------------------------------------------------------------------------- bulk patch files

def parse_bulk(root: Path) -> dict[str, Parsed]:
    """{patch file rel path: Parsed} for the bulk files that exist in the copy."""
    out: dict[str, Parsed] = {}
    d = root / PATCH_DIR_REL
    p = d / "shot_routes.json"
    if p.is_file():
        pr = Parsed()
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
            for f, shots in sorted((doc.get("files") or {}).items()):
                pr.ops.append(Op("shot_merge", f, dict(sorted(shots.items()))))
        except (json.JSONDecodeError, AttributeError) as e:
            pr.ops.append(Op("bad", p.name, f"shot_routes.json unreadable: {e}"))
        pr.manual.append("route_status is not added at the top of each file (its wording is sai's call)")
        out[f"{PATCH_DIR_REL}/shot_routes.json"] = pr
    p = d / "credits_missing.md"
    if p.is_file():
        pr = Parsed()
        lines = p.read_text(encoding="utf-8").splitlines()
        target = "studio/refs/asset-catalogue/CREDITS.md"
        m = re.search(r"\b(studio/\S+?CREDITS\.md)\b", "\n".join(lines))
        if m:
            target = m.group(1)
        sec, rows = None, []
        for l in lines + ["## "]:
            if l.startswith("## "):
                if sec and rows:
                    pr.ops.append(Op("md_rows", target, {"section": sec, "rows": rows}))
                sec, rows = l[3:].strip(), []
            elif sec and l.startswith("|") and not re.match(r"^\|\s*-", l) and not l.startswith("| Title"):
                rows.append(l)
        out[f"{PATCH_DIR_REL}/credits_missing.md"] = pr
    p = d / "asset_id_fixes.csv"
    if p.is_file():
        pr = Parsed()
        groups: dict[str, list] = {}
        for r in csv.DictReader(io.StringIO(p.read_text(encoding="utf-8-sig"))):
            f, sug = r.get("file", ""), r.get("suggested", "")
            if f.endswith(".csv") and sug and not re.search(r"\s", sug) and r.get("current"):
                groups.setdefault(f, []).append((r.get("field", ""), r["current"], sug))
            else:
                pr.manual.append(f"{f}: {sug}")
        for f in sorted(groups):
            pr.ops.append(Op("register_ids", f, groups[f]))
        out[f"{PATCH_DIR_REL}/asset_id_fixes.csv"] = pr
    return out


BULK_TARGETS = {"shot_routes.json": "a_shots", "credits_missing.md": "c_credits", "asset_id_fixes.csv": "d_assets"}


# --------------------------------------------------------------------------- running

def default_suites() -> list:
    import run_qa
    return list(run_qa.SUITES)


def run_suites(root: Path, suites: list) -> dict[str, dict]:
    res: dict[str, dict] = {}
    for mod in suites:
        try:
            checks = mod.run(root)
        except Exception as e:  # a patch that crashes a suite is a regression, not a crash here
            suite = getattr(mod, "SUITE", None) or getattr(mod, "__name__", "suite")
            res[f"{suite}/_crash"] = {"status": FAIL, "patch": "", "detail": f"{type(e).__name__}: {e}",
                                      "name": "suite runs", "target": "", "suite": suite}
            continue
        for c in checks:
            res[c.id] = {"status": c.status, "patch": c.patch, "detail": c.detail, "name": c.name,
                         "target": c.target, "suite": c.suite}
    return res


def _snapshot(root: Path, paths) -> dict:
    return {p: ((root / p).read_bytes() if (root / p).is_file() else None) for p in sorted(set(paths))}


def _restore(root: Path, snap: dict) -> None:
    for p, data in snap.items():
        if data is None:
            if (root / p).exists():
                (root / p).unlink()
        else:
            cur = root / p
            if not cur.is_file() or cur.read_bytes() != data:
                _write(cur, data)


def _try(root: Path, ops: list, suites: list, base: dict) -> tuple[str | None, dict | None]:
    """Apply ops, run the suites, restore. (error, results)."""
    snap = _snapshot(root, [o.path for o in ops if o.kind != "bad"])
    try:
        apply_ops(root, ops)
        return None, run_suites(root, suites)
    except PatchError as e:
        return str(e), None
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return f"{type(e).__name__}: {e}", None
    finally:
        _restore(root, snap)


def _regressions(base: dict, after: dict) -> list[str]:
    return sorted(i for i, r in after.items() if r["status"] == FAIL and base.get(i, {}).get("status") != FAIL)


def _side_fixes(base: dict, after: dict, exclude=()) -> list[str]:
    return sorted(i for i, r in base.items() if r["status"] == FAIL and i not in exclude
                  and after.get(i, {}).get("status", "absent") != FAIL)


def _status_after(after: dict, cid: str) -> str:
    return after.get(cid, {}).get("status", "absent")


def verify(root: Path, suites: list | None = None) -> dict:
    """Verify every patch in the scratch tree `root` (which this function modifies and restores)."""
    suites = default_suites() if suites is None else suites
    base = run_suites(root, suites)
    entries = []
    combined_ops = []
    for cid in sorted(i for i, r in base.items() if r["status"] == FAIL and r["patch"]):
        chk = base[cid]
        pr = parse_patch(chk["patch"], chk)
        e = {"id": cid, "suite": chk["suite"], "kinds": sorted({o.kind for o in pr.ops}),
             "files": sorted({o.path for o in pr.ops}), "manual": pr.manual, "applied": False,
             "status_after": "not_run", "regressions": [], "regression_details": {}, "also_fixes": [], "error": ""}
        if not pr.ops:
            e["outcome"] = NA
        else:
            err, after = _try(root, pr.ops, suites, base)
            if err:
                e.update(outcome=NOAPPLY, error=err)
            else:
                st = _status_after(after, cid)
                reg = _regressions(base, after)
                e.update(applied=True, status_after=st, outcome=STILL if st == FAIL else FIXED,
                         regressions=reg, also_fixes=_side_fixes(base, after, {cid}),
                         regression_details={r: after[r].get("detail", "") for r in reg})
                combined_ops += [o for o in pr.ops]
        if e["outcome"] == STILL:
            e["detail_after"] = after.get(cid, {}).get("detail", "")
        entries.append(e)

    bulk = []
    for rel_path, pr in sorted(parse_bulk(root).items()):
        suite = BULK_TARGETS.get(Path(rel_path).name, "")
        targets = sorted(i for i, r in base.items() if r["status"] == FAIL and r["suite"] == suite)
        b = {"file": rel_path, "suite": suite, "kinds": sorted({o.kind for o in pr.ops}),
             "files": sorted({o.path for o in pr.ops if o.kind != "bad"}), "manual": sorted(set(pr.manual)),
             "applied": False, "fixed": [], "still_failing": targets, "regressions": [],
             "regression_details": {}, "error": ""}
        if not pr.ops:
            b["outcome"] = NA
        else:
            err, after = _try(root, pr.ops, suites, base)
            if err:
                b.update(outcome=NOAPPLY, error=err)
            else:
                fixed = [t for t in targets if _status_after(after, t) != FAIL]
                still = [t for t in targets if t not in fixed]
                reg = _regressions(base, after)
                b.update(applied=True, fixed=fixed, still_failing=still, regressions=reg,
                         regression_details={r: after[r].get("detail", "") for r in reg},
                         outcome=FIXED if not still and fixed else STILL)
        bulk.append(b)

    combined = {"applied": False, "error": "", "fixed": [], "regressions": []}
    if combined_ops:
        err, after = _try(root, combined_ops, suites, base)
        if err:
            combined["error"] = err
        else:
            reg = _regressions(base, after)
            combined.update(applied=True, fixed=_side_fixes(base, after), regressions=reg,
                            regression_details={r: after[r].get("detail", "") for r in reg},
                            still_failing=sorted(e["id"] for e in entries if e["applied"]
                                                 and _status_after(after, e["id"]) == FAIL))
    counts = {k: sum(1 for e in entries if e["outcome"] == k) for k in OUTCOMES}
    counts["regressions"] = len({r for e in entries for r in e["regressions"]})
    counts["patches"] = len(entries)
    return {
        "_how": "Generated by python3 tools/studio_hub/verify_patches.py: each fix patch applied alone in a "
                "scratch copy of the repo, then every QA suite re-run. Nothing is applied to the repo.",
        "baseline": {"checks": len(base), "fail": sum(1 for r in base.values() if r["status"] == FAIL),
                     "fail_with_patch": len(entries),
                     "fail_without_patch": sorted(i for i, r in base.items() if r["status"] == FAIL and not r["patch"])},
        "counts": counts,
        "patches": entries,
        "bulk": bulk,
        "combined": combined,
    }


def verify_repo(repo: Path, suites: list | None = None) -> dict:
    with tempfile.TemporaryDirectory(prefix="verify_patches_") as tmp:
        root = Path(tmp) / "repo"
        root.mkdir()
        make_copy(repo, root)
        return verify(root, suites)


def render(result: dict) -> str:
    return json.dumps(result, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def summary(result: dict) -> str:
    c = result["counts"]
    L = [f"{c['patches']} fix patches: {c[FIXED]} fixed, {c[STILL]} still failing, {c[NOAPPLY]} failed to apply, "
         f"{c[NA]} not applicable (prose); {c['regressions']} regression(s)"]
    for e in result["patches"]:
        if e["outcome"] in (STILL, NOAPPLY) or e["regressions"]:
            why = e["error"] or e.get("detail_after", "")
            L.append(f"  {e['outcome']:<15} {e['id']}" + (f"  -- {why[:140]}" if why else "")
                     + (f"  regressions: {', '.join(e['regressions'])}" if e["regressions"] else ""))
    for b in result["bulk"]:
        L.append(f"  bulk {Path(b['file']).name}: {b['outcome']}, fixes {len(b['fixed'])}, still failing "
                 f"{len(b['still_failing'])}, regressions {len(b['regressions'])}" + (f" -- {b['error']}" if b["error"] else ""))
    cb = result["combined"]
    if cb["applied"]:
        L.append(f"  all applicable patches together: {len(cb['fixed'])} checks fixed, {len(cb['regressions'])} regression(s)")
    elif cb["error"]:
        L.append(f"  all applicable patches together: failed to apply -- {cb['error']}")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=REPO)
    ap.add_argument("--out", type=Path, default=None, help=f"default: <repo>/{OUT_REL}")
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args(argv)
    result = verify_repo(a.repo.resolve())
    text = render(result)
    if a.stdout:
        sys.stdout.write(text)
    else:
        out = a.out or (a.repo / OUT_REL)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    print(summary(result), file=sys.stderr if a.stdout else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
