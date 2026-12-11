"""QA validator (f): prompt files and canon check agree with each episode's shots.json.

Read-only and deterministic. Exposes SUITE, TITLE and run(repo) -> list[Check].

Conventions learned from the current episode folders (Dec 2026; archive/ and preproduction/ skipped):

  frame_prompts.md   one "## <ID> (<dur> s)" heading per shot
  motion_prompts.md  one "## <ID>" heading per shot; the fenced prompt opens
                     "Image-to-video, <N> seconds" and times beats as "0-2s: ...". The file says
                     "Render each at 5 to 8 s and trim to the card length", so N may exceed dur but
                     not fall short; the beats should end at the card length (dur).
  shots.md           a table whose first column is "Shot" and whose "Dur" cells read "<n> s"
  canon_check.md     in the shot folder or an ancestor up to the episode folder. Two layouts:
                       per shot  - table "| Shot | ... | Ganguli lines | Verdict | ..."
                                   (the same lines and verdict are stored in shots.json canon)
                       per scene - table "| Sc | Title | ... | Ganguli lines | Verdict | ..."
                                   shots are matched to scenes by overlapping Ganguli line ranges
                     verdicts: canon, dramatised, added, changed (read from the files' own
                     definitions; "canon + added" is two verdicts)

A missing optional file is a SKIP with the reason, never a failure.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

try:
    from .qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel
except ImportError:  # pragma: no cover
    from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel

SUITE = "f_prompts"
TITLE = "frame/motion prompts, shots.md and canon check agree with shots.json"

EPISODES = "studio/episodes"
LEGACY = {"archive", "preproduction"}
DEFAULT_VERDICTS = {"canon", "dramatised", "added", "changed"}

FRAME_H = re.compile(r"^##\s+([A-Z]\d{2,3})\b(?:\s*\((\d+(?:\.\d+)?)\s*s\))?", re.M)
MOTION_H = re.compile(r"^##\s+([A-Z]\d{2,3})\b", re.M)
ANY_H2 = re.compile(r"^##\s+(.*)$", re.M)
SECONDS = re.compile(r"(\d+(?:\.\d+)?)\s*seconds?\b", re.I)
BEAT = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*s\b", re.M)
RANGE = re.compile(r"(\d{2,6})(?:\s*[-–]\s*(\d{2,6}))?")
SCENES_DECL = re.compile(r"Scenes?\s+(\d+)\s*[-–]\s*(\d+)")
DEF_VERDICT = re.compile(r"^\s*-\s*\*\*([a-z]+)\*\*\s*:", re.M)
SOURCE_TXT = re.compile(r"\b(B\d{2}-[a-z]+\.txt)\b")
SOURCE_LINES = re.compile(r"lines\s+(\d+)\s*[-–]\s*(\d+)")


def _cid(*parts: str) -> str:
    return "/".join([SUITE, *parts])


def _sample(items, n=8) -> str:
    items = list(items)
    return ", ".join(str(x) for x in items[:n]) + (f" ... (+{len(items) - n} more)" if len(items) > n else "")


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def find_shot_folders(repo: Path) -> list[Path]:
    root = repo / EPISODES
    out = []
    if not root.is_dir():
        return out
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in LEGACY and not d.startswith("."))
        if "shots.json" in files:
            out.append(Path(dirpath))
    return sorted(out, key=lambda p: rel(repo, p))


def _key(repo: Path, folder: Path) -> str:
    return rel(repo, folder)[len(EPISODES) + 1:]


def _sections(text: str, head: re.Pattern) -> dict[str, list[str]]:
    """id -> list of section bodies (a list so duplicates are visible)."""
    marks = [(m.start(), m) for m in ANY_H2.finditer(text)]
    out: dict[str, list[str]] = {}
    for i, (pos, m) in enumerate(marks):
        hm = head.match(text, pos)
        if not hm:
            continue
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        out.setdefault(hm.group(1), []).append(text[pos:end])
    return out


def md_tables(text: str) -> list[dict]:
    """Pipe tables -> [{header: [...], rows: [[...]]}]."""
    tables, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cur is None:
                cur = {"header": cells, "rows": []}
            elif all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            else:
                cur["rows"].append(cells)
        else:
            if cur is not None:
                tables.append(cur)
            cur = None
    if cur is not None:
        tables.append(cur)
    return tables


def _plain(s: str) -> str:
    return re.sub(r"[*`_]", "", s).strip()


def ranges(s: str) -> list[tuple[int, int]]:
    """'11604-11616, 11900-11904 (note)' -> [(11604, 11616), (11900, 11904)]; '-', '(none)' -> []."""
    s = re.sub(r"\(.*?\)", "", str(s or ""))
    s = re.sub(r"B\d{2}C\d{3}", "", s)
    out = []
    for a, b in RANGE.findall(s):
        a = int(a)
        b = int(b) if b else a
        out.append((min(a, b), max(a, b)))
    return out


def _overlap(r1, r2) -> bool:
    a1, b1 = r1
    a2, b2 = r2
    if a1 == b1 or a2 == b2:  # a single line: inside the other range
        return a2 <= a1 <= b2 if a1 == b1 else a1 <= a2 <= b1
    return min(b1, b2) - max(a1, a2) > 0


def _verdict_words(v: str) -> list[str]:
    return [w for w in re.split(r"[+,/]|\band\b", _plain(v).lower()) if w.strip()] if v else []


def load_shots(p: Path):
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, f"{type(e).__name__}: {e}"
    if not isinstance(data, dict) or not isinstance(data.get("shots"), list):
        return None, "no 'shots' list"
    shots = [s for s in data["shots"] if isinstance(s, dict) and isinstance(s.get("id"), str)]
    return {"data": data, "shots": shots, "ids": [s["id"] for s in shots],
            "dur": {s["id"]: s.get("dur") for s in shots}}, ""


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _coverage(checks, cid, target, what, ids, found: dict, folder_key):
    """found: id -> list of sections/rows. FAIL per missing, unknown or duplicated id."""
    iss = []
    for sid in ids:
        if sid not in found:
            iss.append((sid, f"no {what} entry for shot {sid}"))
    for sid in sorted(found):
        if sid not in ids:
            iss.append((sid, f"{what} has an entry for {sid}, which is not in shots.json"))
        elif len(found[sid]) > 1:
            iss.append((sid, f"{what} has {len(found[sid])} entries for {sid}"))
    if not iss:
        checks.append(Check(SUITE, cid, target, f"{what} covers exactly the shots of shots.json", PASS,
                            f"{len(ids)} shots, one entry each"))
    for sid, d in iss:
        checks.append(Check(SUITE, f"{cid}/{sid}", f"{target}#{sid}", f"{what} covers exactly the shots of shots.json", FAIL, d))


def _stray_refs(checks, cid, target, what, text, ids):
    """Shot-id-like tokens with the folder's own letter prefix that are not shots of this folder."""
    letters = {i[0] for i in ids}
    width = {len(i) for i in ids}
    if not letters:
        return
    pat = re.compile(r"\b([" + "".join(sorted(letters)) + r"])(\d{2,3})\b")
    stray = sorted({m.group(0) for m in pat.finditer(text)
                    if len(m.group(0)) in width and m.group(0) not in ids})
    if stray:
        checks.append(Check(SUITE, cid, target, f"{what} names only shots that exist", FAIL,
                            f"mentions {_sample(stray)}, not in shots.json ({ids[0]}..{ids[-1]})"))
    else:
        checks.append(Check(SUITE, cid, target, f"{what} names only shots that exist", PASS,
                            "every shot id mentioned is in shots.json"))


def check_frame(repo, folder, key, sh, checks):
    p = folder / "frame_prompts.md"
    target = rel(repo, p) if p.exists() else rel(repo, folder) + "/frame_prompts.md"
    base = _cid(key, "frame_prompts")
    if not p.exists():
        checks.append(Check(SUITE, base, target, "frame_prompts.md present", SKIP, "no frame_prompts.md in this folder"))
        return
    text = _read(p)
    secs = _sections(text, FRAME_H)
    _coverage(checks, base + "/coverage", target, "frame_prompts.md", sh["ids"], secs, key)
    bad, nodur = [], []
    for sid, bodies in sorted(secs.items()):
        m = FRAME_H.match(bodies[0])
        stated = _num(m.group(2)) if m else None
        dur = _num(sh["dur"].get(sid))
        if sid not in sh["dur"]:
            continue
        if stated is None:
            nodur.append(sid)
        elif dur is not None and stated != dur:
            bad.append((sid, f"heading says {m.group(2)} s, shots.json dur is {sh['dur'][sid]}"))
    for sid, d in bad:
        checks.append(Check(SUITE, f"{base}/dur/{sid}", f"{target}#{sid}", "frame prompt heading duration equals dur", FAIL, d,
                            f"-## {sid} ({secs[sid][0].split('(')[1].split(')')[0] if '(' in secs[sid][0].splitlines()[0] else '?'})\n"
                            f"+## {sid} ({sh['dur'][sid]} s)"))
    if not bad:
        checks.append(Check(SUITE, base + "/dur", target, "frame prompt heading duration equals dur",
                            PASS if not nodur or len(nodur) < len(secs) else SKIP,
                            "headings agree with shots.json dur" + (f"; no duration in heading for {_sample(nodur)}" if nodur else "")))
    _stray_refs(checks, base + "/stray_ids", target, "frame_prompts.md", text, sh["ids"])


def check_motion(repo, folder, key, sh, checks):
    p = folder / "motion_prompts.md"
    target = rel(repo, p) if p.exists() else rel(repo, folder) + "/motion_prompts.md"
    base = _cid(key, "motion_prompts")
    if not p.exists():
        checks.append(Check(SUITE, base, target, "motion_prompts.md present", SKIP, "no motion_prompts.md in this folder"))
        return
    text = _read(p)
    secs = _sections(text, MOTION_H)
    _coverage(checks, base + "/coverage", target, "motion_prompts.md", sh["ids"], secs, key)
    short, beats_off, json_off, n_stated = [], [], [], 0
    for sid, bodies in sorted(secs.items()):
        if sid not in sh["dur"]:
            continue
        body = bodies[0]
        dur = _num(sh["dur"][sid])
        m = SECONDS.search(body)
        if m:
            n_stated += 1
            if dur is not None and float(m.group(1)) < dur:
                short.append((sid, f"prompt renders {m.group(1)} s, shorter than the {sh['dur'][sid]} s card"))
        ends = [float(b) for _, b in BEAT.findall(body)]
        if ends and dur is not None and max(ends) != dur:
            beats_off.append((sid, f"beats end at {max(ends):g} s, card dur is {sh['dur'][sid]}"))
        shot = next((s for s in sh["shots"] if s["id"] == sid), {})
        mj = shot.get("motion")
        if isinstance(mj, list) and ends:
            je = [float(b) for x in mj for _, b in BEAT.findall(str(x))]
            if je and je != ends:
                json_off.append((sid, f"beat ends {[f'{x:g}' for x in ends]} vs shots.json motion {[f'{x:g}' for x in je]}"))
    for lst, rule, st, sub in ((short, "stated render length is at least the card dur", FAIL, "render_len"),
                               (beats_off, "motion beats end at the card dur", WARN, "beats"),
                               (json_off, "motion beat timings match shots.json motion", WARN, "beats_vs_json")):
        if not n_stated and sub == "render_len":
            checks.append(Check(SUITE, f"{base}/{sub}", target, rule, SKIP, "no prompt states a length in seconds"))
            continue
        if not lst:
            checks.append(Check(SUITE, f"{base}/{sub}", target, rule, PASS, f"{len(secs)} prompts checked"))
        for sid, d in lst:
            checks.append(Check(SUITE, f"{base}/{sub}/{sid}", f"{target}#{sid}", rule, st, d))
    _stray_refs(checks, base + "/stray_ids", target, "motion_prompts.md", text, sh["ids"])


def check_shots_md(repo, folder, key, sh, checks):
    p = folder / "shots.md"
    target = rel(repo, p) if p.exists() else rel(repo, folder) + "/shots.md"
    base = _cid(key, "shots_md")
    if not p.exists():
        checks.append(Check(SUITE, base, target, "shots.md present", FAIL, "shots.json has no shots.md beside it",
                            ""))
        return
    tabs = [t for t in md_tables(_read(p)) if t["header"] and _plain(t["header"][0]).lower() == "shot"]
    if not tabs:
        checks.append(Check(SUITE, base, target, "shots.md has a shot table", SKIP,
                            "no table whose first column is 'Shot'; format not recognised"))
        return
    found: dict[str, list] = {}
    for t in tabs:
        for r in t["rows"]:
            if r and r[0]:
                found.setdefault(_plain(r[0]), []).append((t["header"], r))
    _coverage(checks, base + "/coverage", target, "shots.md", sh["ids"], found, key)
    bad = []
    for sid, entries in sorted(found.items()):
        hdr, r = entries[0]
        hl = [_plain(h).lower() for h in hdr]
        if "dur" not in hl or sid not in sh["dur"]:
            continue
        cell = r[hl.index("dur")] if hl.index("dur") < len(r) else ""
        m = re.match(r"\s*(\d+(?:\.\d+)?)", cell)
        if m and _num(sh["dur"][sid]) is not None and float(m.group(1)) != float(sh["dur"][sid]):
            bad.append((sid, f"shots.md Dur {cell!r}, shots.json dur {sh['dur'][sid]}"))
    if not bad:
        checks.append(Check(SUITE, base + "/dur", target, "shots.md Dur equals shots.json dur", PASS, "durations agree"))
    for sid, d in bad:
        checks.append(Check(SUITE, f"{base}/dur/{sid}", f"{target}#{sid}", "shots.md Dur equals shots.json dur", FAIL, d))


def find_canon(repo: Path, folder: Path) -> Path | None:
    root = (repo / EPISODES).resolve()
    cur = folder.resolve()
    while True:
        if (cur / "canon_check.md").exists():
            return cur / "canon_check.md"
        if cur == root or root not in cur.parents:
            return None
        cur = cur.parent


def verdict_vocab(repo: Path) -> set[str]:
    words = set()
    for p in sorted((repo / EPISODES).rglob("canon_check.md")) if (repo / EPISODES).is_dir() else []:
        if LEGACY & set(p.relative_to(repo / EPISODES).parts):
            continue
        words.update(DEF_VERDICT.findall(_read(p)))
    return words or set(DEFAULT_VERDICTS)


def _canon_table(text: str):
    for t in md_tables(text):
        hl = [_plain(h).lower() for h in t["header"]]
        if "verdict" in hl and hl and hl[0] in ("shot", "sc", "scene"):
            return ("shot" if hl[0] == "shot" else "scene"), hl, t["rows"]
    return None, None, None


def check_canon(repo, folder, key, sh, vocab, checks, scene_use):
    p = find_canon(repo, folder)
    base = _cid(key, "canon_check")
    target = rel(repo, p) if p else rel(repo, folder) + "/canon_check.md"
    if p is None:
        checks.append(Check(SUITE, base, target, "canon_check.md exists for these shots", FAIL,
                            "no canon_check.md in this folder or its episode folder (pipeline step 1)"))
        return
    mode, hl, rows = _canon_table(_read(p))
    if mode is None:
        checks.append(Check(SUITE, base, target, "canon_check.md has a shot or scene table", SKIP,
                            "no table with a Shot/Sc first column and a Verdict column; format not recognised"))
        return
    vi = hl.index("verdict")
    li = next((i for i, h in enumerate(hl) if "lines" in h), None)
    bad_v = []
    for r in rows:
        v = r[vi] if vi < len(r) else ""
        ws = _verdict_words(v)
        if not ws or any(w.strip() not in vocab for w in ws):
            bad_v.append((_plain(r[0]) if r else "?", f"verdict {_plain(v)!r} not one of {', '.join(sorted(vocab))}"))
    if mode == "shot":
        found = {}
        for r in rows:
            if r and r[0]:
                found.setdefault(_plain(r[0]), []).append(r)
        # only rows that belong to this folder's id family are this folder's business
        _coverage(checks, base + "/coverage", target, "canon_check.md", sh["ids"],
                  {k: v for k, v in found.items() if k in sh["ids"] or (k[:1] in {i[0] for i in sh["ids"]})}, key)
        mism, lines_off = [], []
        for s in sh["shots"]:
            row = found.get(s["id"], [None])[0]
            canon = s.get("canon") if isinstance(s.get("canon"), dict) else {}
            if row is None or not canon:
                continue
            cv = sorted(w.strip() for w in _verdict_words(row[vi] if vi < len(row) else ""))
            jv = sorted(w.strip() for w in _verdict_words(str(canon.get("verdict", ""))))
            if jv and cv != jv:
                mism.append((s["id"], f"canon_check verdict {' + '.join(cv)}, shots.json canon.verdict {' + '.join(jv)}"))
            if li is not None and li < len(row) and "lines" in canon and ranges(row[li]) != ranges(canon["lines"]):
                lines_off.append((s["id"], f"canon_check lines {_plain(row[li])!r}, shots.json canon.lines {canon['lines']!r}"))
        for lst, rule, st, sub in ((mism, "canon_check verdict equals shots.json canon.verdict", FAIL, "verdict_vs_json"),
                                   (lines_off, "canon_check Ganguli lines equal shots.json canon.lines", WARN, "lines_vs_json")):
            if not lst:
                checks.append(Check(SUITE, f"{base}/{sub}", target, rule, PASS, f"{len(sh['ids'])} shots agree"))
            for sid, d in lst:
                checks.append(Check(SUITE, f"{base}/{sub}/{sid}", f"{target}#{sid}", rule, st, d))
    else:
        scenes = []
        for r in rows:
            num = re.sub(r"\D", "", _plain(r[0])) if r else ""
            rg = ranges(r[li]) if li is not None and li < len(r) else []
            if num:
                scenes.append((int(num), rg))
        decl = None
        title = str(sh["data"].get("title", "")) + " " + _read(folder / "shots.md")[:300]
        m = SCENES_DECL.search(title)
        if m:
            decl = (int(m.group(1)), int(m.group(2)))
        uncovered, outside = [], []
        for s in sh["shots"]:
            canon = s.get("canon") if isinstance(s.get("canon"), dict) else {}
            rg = ranges(canon.get("lines", ""))
            if not rg:
                continue  # an added shot with no lines: covered by its scene's verdict
            hit = sorted({n for n, srg in scenes for a in rg for b in srg if _overlap(a, b)})
            scene_use.setdefault(str(p), set()).update(hit)
            if not hit:
                uncovered.append((s["id"], f"lines {canon.get('lines')!r} fall in no scene of canon_check.md"))
            elif decl and any(not (decl[0] <= n <= decl[1]) for n in hit):
                outside.append((s["id"], f"lines {canon.get('lines')!r} are in scene(s) {hit}, outside the declared "
                                         f"Scenes {decl[0]:02d}-{decl[1]:02d}"))
        if not scenes or li is None:
            checks.append(Check(SUITE, base + "/scene_cover", target, "every shot falls in a canon-checked scene", SKIP,
                                "scene table has no Ganguli lines column to match shots by"))
        else:
            if not uncovered:
                checks.append(Check(SUITE, base + "/scene_cover", target, "every shot falls in a canon-checked scene",
                                    PASS, f"{len(sh['ids'])} shots map to scenes of {p.name}"))
            for sid, d in uncovered:
                checks.append(Check(SUITE, f"{base}/scene_cover/{sid}", f"{target}#{sid}",
                                    "every shot falls in a canon-checked scene", FAIL, d))
            if decl:
                if not outside:
                    checks.append(Check(SUITE, base + "/declared_scenes", rel(repo, folder / "shots.md"),
                                        "shots stay inside the folder's declared scene range", PASS,
                                        f"all shots in Scenes {decl[0]:02d}-{decl[1]:02d}"))
                for sid, d in outside:
                    checks.append(Check(SUITE, f"{base}/declared_scenes/{sid}", rel(repo, folder / "shots.md") + f"#{sid}",
                                        "shots stay inside the folder's declared scene range", WARN, d))
    # verdict vocabulary: reported once per canon_check file (dedup by id)
    vid = _cid("canon_check", rel(repo, p), "verdicts")
    if not any(c.id == vid for c in checks):
        if bad_v:
            checks.append(Check(SUITE, vid, target, "verdicts use the defined words", FAIL,
                                "; ".join(f"{k}: {d}" for k, d in bad_v[:8])))
        else:
            checks.append(Check(SUITE, vid, target, "verdicts use the defined words", PASS,
                                f"{len(rows)} {mode} rows, verdicts in {', '.join(sorted(vocab))}"))


def check_source(repo, folder, key, sh, checks):
    """The Ganguli source file named in this folder agrees with the canon check's, and shot lines stay
    inside the range that shots.json 'source' declares."""
    base = _cid(key, "source")
    canon = find_canon(repo, folder)
    want = sorted(set(SOURCE_TXT.findall(_read(canon)))) if canon else []
    src = str(sh["data"].get("source", ""))
    if len(want) != 1:
        want = sorted(set(SOURCE_TXT.findall(src)))
    if len(want) != 1:
        checks.append(Check(SUITE, base + "/file", rel(repo, folder), "prompt files name the same Ganguli source file", SKIP,
                            "canon_check.md / shots.json source do not name exactly one source .txt"))
    else:
        bad = []
        for name in ("shots.json", "shots.md", "frame_prompts.md", "motion_prompts.md"):
            p = folder / name
            if not p.exists():
                continue
            for ln, line in enumerate(_read(p).splitlines(), 1):
                for f in SOURCE_TXT.findall(line):
                    if f != want[0]:
                        bad.append((f"{rel(repo, p)}:{ln}", f))
        if bad:
            checks.append(Check(SUITE, base + "/file", rel(repo, folder),
                                "prompt files name the same Ganguli source file as the canon check", FAIL,
                                f"canon check uses {want[0]}; " + "; ".join(f"{w} says {f}" for w, f in bad),
                                "\n".join(f"{w}: replace {f} with {want[0]}" for w, f in bad)))
        else:
            checks.append(Check(SUITE, base + "/file", rel(repo, folder),
                                "prompt files name the same Ganguli source file as the canon check", PASS,
                                f"all mentions are {want[0]}"))
    m = SOURCE_LINES.search(src)
    if not m:
        checks.append(Check(SUITE, base + "/range", rel(repo, folder / "shots.json"),
                            "shot Ganguli lines inside the declared source range", SKIP, "shots.json source states no line range"))
        return
    lo, hi = int(m.group(1)), int(m.group(2))
    out = []
    for s in sh["shots"]:
        c = s.get("canon") if isinstance(s.get("canon"), dict) else {}
        for a, b in ranges(c.get("lines", "")):
            if a < lo or b > hi:
                out.append((s["id"], f"lines {c.get('lines')!r} outside source range {lo}-{hi}"))
                break
    if not out:
        checks.append(Check(SUITE, base + "/range", rel(repo, folder / "shots.json"),
                            "shot Ganguli lines inside the declared source range", PASS, f"all inside {lo}-{hi}"))
    for sid, d in out:
        checks.append(Check(SUITE, f"{base}/range/{sid}", rel(repo, folder / "shots.json") + f"#{sid}",
                            "shot Ganguli lines inside the declared source range", WARN, d))


def run(repo: Path = REPO) -> list[Check]:
    repo = Path(repo)
    checks: list[Check] = []
    folders = find_shot_folders(repo)
    if not folders:
        return [Check(SUITE, _cid("episodes"), EPISODES, "current episode folders with shots.json", SKIP,
                      "no shots.json under studio/episodes/ outside archive/ and preproduction/")]
    vocab = verdict_vocab(repo)
    scene_use: dict[str, set] = {}
    for folder in folders:
        key = _key(repo, folder)
        sh, err = load_shots(folder / "shots.json")
        if sh is None:
            checks.append(Check(SUITE, _cid(key, "shots_json"), rel(repo, folder / "shots.json"),
                                "shots.json readable", SKIP, f"cannot read shot ids ({err}); a_shots reports the schema"))
            continue
        check_frame(repo, folder, key, sh, checks)
        check_motion(repo, folder, key, sh, checks)
        check_shots_md(repo, folder, key, sh, checks)
        check_canon(repo, folder, key, sh, vocab, checks, scene_use)
        check_source(repo, folder, key, sh, checks)
    # scene-level canon checks: every scene should have at least one shot (only once all folders are read)
    for path in sorted(scene_use):
        p = Path(path)
        mode, hl, rows = _canon_table(_read(p))
        if mode != "scene":
            continue
        nums = [int(re.sub(r"\D", "", _plain(r[0]))) for r in rows if r and re.sub(r"\D", "", _plain(r[0]))]
        unshot = [n for n in nums if n not in scene_use[path]]
        target = rel(repo, p)
        st = WARN if unshot else PASS
        checks.append(Check(SUITE, _cid("canon_check", target, "scenes_with_shots"), target,
                            "every canon-checked scene has at least one shot (by Ganguli lines)", st,
                            (f"{len(unshot)} of {len(nums)} scene(s) have no shot yet: "
                             + ", ".join(f"{n:02d}" for n in unshot)) if unshot else f"all {len(nums)} scenes have shots"))
    return sorted(checks, key=lambda c: c.id)


if __name__ == "__main__":  # pragma: no cover
    from qa_common import counts
    cs = run(REPO)
    print(counts(cs))
    for c in cs:
        if c.status != PASS:
            print(c.status.upper(), c.id, "|", c.detail[:300])
