"""Validate episode production specs (shots.json) for the series pipeline.

Usage (from repo root):
    python3 studio/episodes/_series_spec/validate_specs.py studio/episodes/s2e06_house_of_lac [more folders...]
    python3 studio/episodes/_series_spec/validate_specs.py --all

Checks: schema, Decision A route lock (route "ai" only for establishing_wide/crowd/sky/water), asset ids against the
master register, Ganguli line ranges inside the source file, scene and episode duration sums, required files.
Exit code 1 if any ERROR.
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP_DIR = ROOT / "studio" / "episodes"
CAST = ROOT / "studio" / "cast"
REG = ROOT / "studio" / "refs" / "asset-catalogue" / "master_register" / "master_register.csv"
SRC = ROOT / "mahabharat-research" / "source"

AI_OK = {"establishing_wide", "crowd", "sky", "water"}
SHOT_TYPES = AI_OK | {"wide_action", "medium", "two_shot", "over_shoulder", "hero_closeup", "insert", "action",
                      "sacred", "wide"}
BEATS = {"hook", "setup", "reaction", "twist", "accident", "action", "resolution", "transition", "climax", "reveal"}
VERDICTS = {"canon", "dramatised", "added", "changed"}
GRADES = {"S", "A", "B", "C"}
ASSET_KEYS = {"megascans", "sketchfab", "freesound", "polyhaven", "ambientcg", "mixamo", "built", "india_pack",
              "planned"}
REQ_FILES = ["episode.md", "shots.json", "canon_check.md", "sound_cues.md"]


def load_register():
    ids = set()
    with open(REG, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            ids.add(row["id"].strip())
    return ids


def source_lengths():
    out = {}
    for p in SRC.glob("B*.txt"):
        with open(p, encoding="utf-8", errors="replace") as f:
            out[p.name[:3]] = sum(1 for _ in f)
    return out


def check(folder, reg, src_len):
    errs, warns = [], []
    folder = pathlib.Path(folder).resolve()
    for fn in REQ_FILES:
        if not (folder / fn).exists():
            errs.append(f"missing {fn}")
    p = folder / "shots.json"
    if not p.exists():
        return errs, warns, {}
    try:
        d = json.loads(p.read_text())
    except Exception as e:  # noqa: BLE001
        return errs + [f"shots.json does not parse: {e}"], warns, {}
    for k in ["episode", "season", "ep", "title", "runtime_s", "aspect", "source", "scenes", "shots"]:
        if k not in d:
            errs.append(f"top-level key missing: {k}")
    m = re.search(r"source/(B\d\d)-", d.get("source", ""))
    book = m.group(1) if m else None
    maxline = src_len.get(book, 10 ** 9)
    if not book:
        warns.append("source does not name a source/Bxx file; line ranges not bounds-checked")

    def check_lines(txt, where):
        for a, b in re.findall(r"(\d{2,6})\s*-\s*(\d{2,6})", txt or ""):
            a, b = int(a), int(b)
            if a > b:
                errs.append(f"{where}: line range {a}-{b} reversed")
            if b > maxline and not re.search(r"B\d\d", txt):
                warns.append(f"{where}: line {b} beyond {book} length {maxline} (cite other books as 'B05 1234-1250')")

    scenes = {s.get("id"): s for s in d.get("scenes", [])}
    if not 13 <= len(scenes) <= 16:
        warns.append(f"{len(scenes)} scenes (target 13-15)")
    for sid, s in scenes.items():
        for k in ["title", "dur_s", "lines", "verdict", "matched_ue5_world"]:
            if k not in s:
                errs.append(f"scene {sid}: missing {k}")
        if s.get("verdict") and not set(re.split(r"[ +/,]+", s["verdict"])) & VERDICTS:
            errs.append(f"scene {sid}: verdict '{s['verdict']}'")
        check_lines(s.get("lines", ""), f"scene {sid}")
    shots = d.get("shots", [])
    ids = set()
    per_scene = {}
    stats = {"shots": len(shots), "ai": 0, "3d": 0, "dur": 0, "chars": set(), "scenes": len(scenes), "words": 0}
    for s in shots:
        sid = s.get("id", "?")
        if sid in ids:
            errs.append(f"duplicate shot id {sid}")
        ids.add(sid)
        for k in ["scene", "dur", "chars", "beat", "shot_type", "camera", "lens_mm", "camera_move", "action", "frame",
                  "motion", "sound", "grade", "route", "matched_ue5_world", "assets", "canon"]:
            if k not in s:
                errs.append(f"{sid}: missing {k}")
        if s.get("scene") not in scenes:
            errs.append(f"{sid}: scene '{s.get('scene')}' not in scenes")
        per_scene[s.get("scene")] = per_scene.get(s.get("scene"), 0) + (s.get("dur") or 0)
        stats["dur"] += s.get("dur") or 0
        st = s.get("shot_type")
        if st not in SHOT_TYPES:
            errs.append(f"{sid}: shot_type '{st}'")
        r = s.get("route")
        if r not in ("3d", "ai"):
            errs.append(f"{sid}: route '{r}'")
        else:
            stats[r] += 1
        if r == "ai" and st not in AI_OK:
            errs.append(f"{sid}: Decision A breach: route ai on shot_type '{st}'")
        if r == "ai" and not s.get("route_note"):
            errs.append(f"{sid}: ai shot without route_note")
        if r == "ai" and s.get("grade") == "S":
            warns.append(f"{sid}: S-grade shot routed ai")
        if s.get("beat") not in BEATS:
            warns.append(f"{sid}: beat '{s.get('beat')}'")
        if s.get("grade") not in GRADES:
            errs.append(f"{sid}: grade '{s.get('grade')}'")
        for c in s.get("chars", []):
            if not c.startswith("@"):
                errs.append(f"{sid}: char tag '{c}' must start with @")
            stats["chars"].add(c)
        for dl in s.get("dialogue", []) or []:
            stats["words"] += len(str(dl.get("line", "")).split())
        a = s.get("assets", {})
        if not isinstance(a, dict):
            errs.append(f"{sid}: assets must be an object")
            a = {}
        for k, v in a.items():
            if k not in ASSET_KEYS:
                warns.append(f"{sid}: unknown asset key {k}")
            if k in ("india_pack",):
                continue
            for aid in v:
                if aid not in reg:
                    errs.append(f"{sid}: asset id {aid} not in master_register")
        cn = s.get("canon", {})
        if cn.get("verdict") not in VERDICTS:
            errs.append(f"{sid}: canon verdict '{cn.get('verdict')}'")
        check_lines(cn.get("lines", ""), sid)
    for sc, s in scenes.items():
        got = per_scene.get(sc, 0)
        if not got:
            errs.append(f"scene {sc}: no shots")
        elif abs(got - s.get("dur_s", 0)) > max(2, 0.1 * s.get("dur_s", 0)):
            warns.append(f"scene {sc}: shots sum {got}s vs dur_s {s.get('dur_s')}")
    rt = d.get("runtime_s", 0)
    if rt and abs(stats["dur"] - rt) > 0.1 * rt:
        errs.append(f"shot durations sum {stats['dur']}s, runtime_s {rt}s (over 10% apart)")
    missing = sorted(c for c in stats["chars"] if not (CAST / c.lstrip("@") / "passport.md").exists())
    if missing:
        warns.append("no passport yet: " + ", ".join(missing))
    stats["missing_passports"] = missing
    return errs, warns, stats


def main(argv):
    reg = load_register()
    src_len = source_lengths()
    if argv and argv[0] == "--all":
        folders = sorted(p for p in EP_DIR.glob("s[1-7]e[0-9][0-9]_*") if (p / "shots.json").exists())
    else:
        folders = [pathlib.Path(a) for a in argv]
    bad = 0
    for f in folders:
        errs, warns, st = check(f, reg, src_len)
        name = pathlib.Path(f).name
        print(f"== {name}: {len(errs)} errors, {len(warns)} warnings; "
              f"shots {st.get('shots')}, 3d {st.get('3d')}, ai {st.get('ai')}, {st.get('dur')} s")
        for e in errs:
            print("  ERROR", e)
        for w in warns[:40]:
            print("  warn ", w)
        bad += bool(errs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
