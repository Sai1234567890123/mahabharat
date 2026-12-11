"""QA validator (a): shots.json schema + route compliance (Decision A, 9 Dec 2026).

Read-only and deterministic. Exposes SUITE, TITLE and run(repo) -> list[Check].

Schema inferred (Dec 2026) from the four current shot lists
(studio/episodes/ep01_arjuna_vs_karna/shots.json and studio/episodes/s1e01_the_scribe/sc0*/shots.json):

  top level, required : episode, title, runtime_s, aspect, source, acts, shots
  top level, optional : location, route_status
  per shot, required  : id, dur, chars, beat, panel, camera, action, sound, frame, motion, ref,
                        grade, canon, route   (route is required by Decision A)
  per shot, optional  : route_note (expected when route is "ai"), neg, drain

Legacy formats (archive/, preproduction/) use other keys (duration, cast, cut_s ...) and are
reported as SKIP with the reason, never failed.

Decision A (docs/NEXT_TASKS.md, "Decided on 9 December 2026"): open image-to-video only for
wides, crowds, sky and water, marked route "ai", always driven by our own render or locked key
frame. Every hero close-up and action shot stays route "3d". The classifier below is a text
heuristic over camera / frame / action; it only decides between "clearly fine", "clearly wrong"
and "worth a look" (warn).
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

try:  # imported as tools.studio_hub.qa_shots or with tools/studio_hub on sys.path
    from .qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel, counts
    from .qa_passports import load_passports, _display_names, named_on_screen
except ImportError:  # pragma: no cover
    from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel, counts
    from qa_passports import load_passports, _display_names, named_on_screen

SUITE = "a_shots"
TITLE = "shots.json schema + route compliance (Decision A)"

PRUNE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
LEGACY_PREFIXES = ("archive/", "preproduction/")

TOP_REQUIRED = ("episode", "title", "runtime_s", "aspect", "source", "acts", "shots")
TOP_OPTIONAL = ("location", "route_status", "layout_status", "scenes", "screen_direction")
SHOT_REQUIRED = ("id", "dur", "chars", "beat", "panel", "camera", "action", "sound", "frame",
                 "motion", "ref", "grade", "canon")
# layout keys added by the scene layout passes (S1E01 sc01, PR #58): scene, shot type, lens, move, dialogue, blockout
SHOT_LAYOUT = ("scene", "shot_type", "lens_mm", "camera_move", "dialogue", "blockout")
SHOT_OPTIONAL = ("route_note", "neg", "drain") + SHOT_LAYOUT
STR_KEYS = ("id", "beat", "panel", "camera", "action", "sound", "frame", "ref", "grade")

GRADES = ("S", "A", "B", "C")          # studio/pipeline.md "Shot grades (step 4)"
ROUTES = ("3d", "ai")
RUNTIME_TOL_S = 0.5
ROUTES_PATCH_REL = "tools/studio_hub/patches/shot_routes.json"

# ---- classifier vocab -------------------------------------------------------------------------
# Close / medium framings. Abbreviations are matched case-sensitively, words case-insensitively.
CLOSE_WORDS = re.compile(
    r"\b(extreme close[- ]?up|medium close[- ]?up|close[- ]?up|closeup|medium wide|medium|over[- ]the[- ]shoulder|two[- ]shot|"
    r"three[- ]shot|macro|insert|portrait|head and shoulders)\b", re.I)
CLOSE_ABBR = re.compile(r"\b(ECU|MCU|CU|OTS|MS)\b")
# Environment / establishing indicators (Decision A's allowed ai territory).
ENV_WORDS = re.compile(
    r"\b(extreme wide|wide|aerial|establishing|crane up|top[- ]down|high angle|overhead|"
    r"crowds?|armies|army|hosts?|sky|skies|clouds?|sun|water|river|sea|ocean|lake|waves?|"
    r"horizon|landscape|plate)\b", re.I)
WIDE_CAMERA = re.compile(r"\b(extreme wide|wide|aerial|establishing|crane up|top[- ]down|"
                         r"high angle|overhead)\b", re.I)
EXTREME_WIDE = re.compile(r"\bextreme wide\b", re.I)
CROWD = re.compile(r"\b(crowds?|armies|army|hosts?|ranks|troops|soldiers|cavalry)\b", re.I)
PAINTED = re.compile(r"\b(painted|painterly)\b.*\bpanels?\b|\bpanels?\b.*\bpainted\b", re.I)
SKY_WATER = re.compile(r"\b(sky|skies|clouds?|water|river|sea|ocean|lake|waves?)\b", re.I)
# Action beats: a hero doing something physical. "arrow" counts: arrows are hero props here.
ACTION_WORDS = re.compile(
    r"\b(shoots?|shot at|fires (an?|the|his|her|its|their)|draws?|drawn|looses?|releases?|strikes?|hits?|clash(es)?|"
    r"fights?|duel(s|ling)?|leaps?|jumps?|charges?|swings?|throws?|hurls?|blocks?|kills?|"
    r"slays?|dodges?|parr(y|ies)|attacks?|impact|wrestl\w*|rides?|tames?|snaps?|arrows?)\b", re.I)
HANDLE = re.compile(r"@([a-z][a-z0-9_]*)")
RENDER_DRIVEN = re.compile(r"\b(render|renders|rendered|key ?frame|layout|blender|unreal|"
                           r"depth|first frame|plate)\b", re.I)


def _cid(key: str, *parts: str) -> str:
    return "/".join([SUITE, key, *parts])


def find_shot_files(repo: Path) -> list[Path]:
    out = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in PRUNE_DIRS)
        if "shots.json" in files:
            out.append(Path(root) / "shots.json")
    return sorted(out, key=lambda p: rel(repo, p))


def file_key(relpath: str) -> str:
    """Short stable key for a shots.json: its folder, minus studio/episodes/."""
    folder = relpath.rsplit("/", 1)[0] if "/" in relpath else "."
    if folder.startswith("studio/episodes/"):
        folder = folder[len("studio/episodes/"):]
    return folder


def _texts(shot: dict) -> tuple[str, str, str]:
    def s(v):
        if isinstance(v, list):
            return " ".join(str(x) for x in v)
        return str(v) if v is not None else ""
    return s(shot.get("camera")), s(shot.get("frame")), s(shot.get("action"))


def heroes_on_screen(shot: dict) -> list[str]:
    chars = shot.get("chars") if isinstance(shot.get("chars"), list) else []
    names = {str(c).lstrip("@") for c in chars if str(c).strip()}
    _, frame, _ = _texts(shot)
    names.update(HANDLE.findall(frame))
    return sorted(names)


def classify(shot: dict) -> dict:
    """Return the heuristic reading of a shot for Decision A.

    keys: close (framing words seen), env (env words seen), action (action words seen),
          heroes (on-screen handles), proposed ("3d" | "ai"), reason.
    """
    camera, frame, action = _texts(shot)
    close = sorted({m.group(0).lower() for m in CLOSE_WORDS.finditer(camera)} |
                   {m.group(0) for m in CLOSE_ABBR.finditer(camera)})
    env = sorted({m.group(0).lower() for m in ENV_WORDS.finditer(camera + " " + frame)})
    act = sorted({m.group(0).lower() for m in ACTION_WORDS.finditer(action)})
    heroes = heroes_on_screen(shot)
    wide_cam = bool(WIDE_CAMERA.search(camera))
    # An extreme wide whose subject is a crowd or army is Decision A's "crowds" case even when the hero
    # rides in it: the teaser's A02 (two chariots between two armies) is route ai with the heroes kept 3D
    # and composited on top. Hero action verbs alone do not make it an action shot at 5 % of frame height.
    crowd_wide = bool(EXTREME_WIDE.search(camera) and not close and CROWD.search(frame + " " + action))
    painted = bool(PAINTED.search(camera + " " + frame))
    if close and heroes:
        proposed, reason = "3d", f"hero(es) {', '.join('@'+h for h in heroes)} in a close/medium framing ({', '.join(close)})"
    elif close:
        proposed, reason = "3d", f"close/medium framing ({', '.join(close)})"
    elif crowd_wide:
        who = ("hero(es) " + ", ".join("@" + h for h in heroes) + " small in the crowd: keep them 3D and composite on "
               "top, as the teaser's A02") if heroes else "no hero on screen"
        crowd = sorted({m.group(0).lower() for m in CROWD.finditer(frame + " " + action)})
        proposed, reason = "ai", f"extreme wide of a crowd ({', '.join(crowd)}), {who}"
    elif painted and not heroes:
        proposed, reason = "3d", ("painted 2D still panels, not image-to-video (decision A's ai route is only for "
                                  "wides/crowds/sky/water plates); made in our own 2D/3D pipeline")
    elif heroes and act:
        proposed, reason = "3d", f"action beat ({', '.join(act)}) with hero(es) {', '.join('@'+h for h in heroes)}"
    elif env and wide_cam and (not heroes or EXTREME_WIDE.search(camera)):
        who = "no hero on screen" if not heroes else ("hero(es) " + ", ".join("@" + h for h in heroes) + " only in an extreme wide: "
                                         "keep them 3D and composite on top, as the teaser's A02")
        proposed, reason = "ai", f"wide/establishing ({', '.join(env)}), {who}"
    elif heroes:
        proposed, reason = "3d", (f"hero(es) {', '.join('@'+h for h in heroes)} on screen and the shot is "
                                  "not an extreme wide/crowd/sky/water establishing shot")
    else:
        proposed, reason = "3d", "no hero, but not clearly a wide/crowd/sky/water establishing shot"
    return {"close": close, "env": env, "action": act, "heroes": heroes, "wide_cam": wide_cam,
            "crowd_wide": crowd_wide, "proposed": proposed, "reason": reason}


def route_note(route: str, reason: str) -> str:
    """route_note text in the teaser's style (studio/episodes/ep01_arjuna_vs_karna/shots.json)."""
    if route == "ai":
        return (f"Proposed by qa_shots, sai to confirm (decision A, 9 Dec 2026): {reason}. Drive from our own "
                "Blender/Unreal layout render (depth + first frame) or a locked key frame.")
    return f"Proposed by qa_shots, sai to confirm (decision A, 9 Dec 2026): {reason}; 3D rig."


def _route_patch(relpath: str, shot: dict, route: str, reason: str) -> str:
    snippet = {"route": route, "route_note": route_note(route, reason)}
    return (f"# {relpath}: add these two keys to shot {shot.get('id')} (all proposals for this file: "
            f"{ROUTES_PATCH_REL})\n" + json.dumps(snippet, indent=1, ensure_ascii=False))


# ---- per-file checks --------------------------------------------------------------------------

def _check_top(key, relpath, data) -> list[Check]:
    out = []
    missing = [k for k in TOP_REQUIRED if k not in data]
    unknown = sorted(k for k in data if k not in TOP_REQUIRED + TOP_OPTIONAL)
    if missing:
        out.append(Check(SUITE, _cid(key, "_file", "schema"), relpath, "top-level keys present", FAIL,
                         f"missing: {', '.join(missing)}"))
    else:
        out.append(Check(SUITE, _cid(key, "_file", "schema"), relpath, "top-level keys present", PASS,
                         "unknown keys: " + ", ".join(unknown) if unknown else ""))
    if not isinstance(data.get("shots"), list):
        out.append(Check(SUITE, _cid(key, "_file", "shots_list"), relpath, "'shots' is a list", FAIL,
                         f"got {type(data.get('shots')).__name__}"))
    return out


def _check_ids(key, relpath, shots) -> list[Check]:
    ids = [s.get("id") for s in shots if isinstance(s, dict)]
    seen, dups = set(), set()
    for i in ids:
        if i in seen:
            dups.add(str(i))
        seen.add(i)
    if dups:
        return [Check(SUITE, _cid(key, "_file", "unique_ids"), relpath, "shot ids are unique", FAIL,
                      "duplicate ids: " + ", ".join(sorted(dups)))]
    return [Check(SUITE, _cid(key, "_file", "unique_ids"), relpath, "shot ids are unique", PASS,
                  f"{len(ids)} shots")]


def _shots_md_runtime(md: Path) -> str:
    """What the sibling shots.md (the human-readable shot cards) says about the runtime, if anything."""
    if not md.is_file():
        return ""
    text = md.read_text(encoding="utf-8")
    bits = []
    h1 = re.search(r"^#\s.*\((\d+(?:\.\d+)?)\s*s\b", text, re.M)
    tot = re.search(r"^Total:\s*(\d+(?:\.\d+)?)\s*s", text, re.M)
    if h1:
        bits.append(f"its heading says {h1.group(1)} s")
    if tot:
        ln = text[:tot.start()].count("\n") + 1
        bits.append(f"its 'Total:' line {ln} says {tot.group(1)} s")
    return (" shots.md: " + ", ".join(bits) + ".") if bits else ""


def _check_runtime(key, relpath, data, shots, md: Path | None = None) -> list[Check]:
    durs = [s.get("dur") for s in shots if isinstance(s, dict)]
    if not all(isinstance(d, (int, float)) and not isinstance(d, bool) for d in durs):
        return [Check(SUITE, _cid(key, "_file", "runtime"), relpath, "runtime_s matches sum of dur", SKIP,
                      "some dur values are not numbers (see per-shot dur checks)")]
    total = round(sum(durs), 3)
    rt = data.get("runtime_s")
    if not isinstance(rt, (int, float)) or isinstance(rt, bool):
        return [Check(SUITE, _cid(key, "_file", "runtime"), relpath, "runtime_s matches sum of dur", WARN,
                      f"runtime_s missing or not a number; sum of dur = {total:g} s",
                      f'"runtime_s": {total:g}')]
    if abs(rt - total) <= RUNTIME_TOL_S:
        return [Check(SUITE, _cid(key, "_file", "runtime"), relpath, "runtime_s matches sum of dur", PASS,
                      f"runtime_s {rt:g} s, sum of dur {total:g} s")]
    md_note = _shots_md_runtime(md) if md is not None else ""
    patch = f'# {relpath}\n-  "runtime_s": {rt:g},\n+  "runtime_s": {total:g},'
    if md_note and f"heading says {rt:g} s" in md_note:
        patch += (f"\n# {relpath.rsplit('/', 1)[0]}/shots.md: change '({rt:g} s,' in the H1 heading to "
                  f"'({total:g} s,'")
    return [Check(SUITE, _cid(key, "_file", "runtime"), relpath, "runtime_s matches sum of dur", WARN,
                  f"runtime_s {rt:g} s but the {len(shots)} shots' dur values sum to {total:g} s "
                  f"(diff {total - rt:+g} s, tolerance {RUNTIME_TOL_S} s).{md_note}"
                  + (" The shot cards' own total agrees with the dur sum, so runtime_s (and the shots.md heading) "
                     "is the stale number." if f"says {total:g} s" in md_note.split("'Total:'", 1)[-1] and "'Total:'" in md_note else ""),
                  patch)]


def _check_acts(key, relpath, data, shots) -> list[Check]:
    acts = data.get("acts")
    order = [s.get("id") for s in shots if isinstance(s, dict)]
    pos = {i: n for n, i in enumerate(order)}
    out = []
    if not isinstance(acts, list):
        return [Check(SUITE, _cid(key, "_file", "acts"), relpath, "acts reference existing shot ids", FAIL,
                      f"acts is {type(acts).__name__}, expected a list of {{name, from, to}}")]
    covered = []
    for n, act in enumerate(acts):
        cid = _cid(key, "_acts", f"{n + 1:02d}")
        name = act.get("name", f"act {n + 1}") if isinstance(act, dict) else f"act {n + 1}"
        if not isinstance(act, dict) or "from" not in act or "to" not in act:
            out.append(Check(SUITE, cid, relpath, "act has from/to", FAIL, f"{name}: missing from/to"))
            continue
        bad = [x for x in (act["from"], act["to"]) if x not in pos]
        if bad:
            out.append(Check(SUITE, cid, relpath, "act range references existing ids", FAIL,
                             f"{name}: unknown id(s) {', '.join(map(str, bad))}"))
        elif pos[act["from"]] > pos[act["to"]]:
            out.append(Check(SUITE, cid, relpath, "act range references existing ids", FAIL,
                             f"{name}: from {act['from']} comes after to {act['to']}"))
        else:
            covered.append((pos[act["from"]], pos[act["to"]]))
            out.append(Check(SUITE, cid, relpath, "act range references existing ids", PASS,
                             f"{name}: {act['from']}..{act['to']}"))
    # coverage: every shot in exactly one act
    hits = [0] * len(order)
    for a, b in covered:
        for i in range(a, b + 1):
            hits[i] += 1
    gaps = [str(order[i]) for i, h in enumerate(hits) if h == 0]
    overlaps = [str(order[i]) for i, h in enumerate(hits) if h > 1]
    if len(covered) == len(acts) and (gaps or overlaps):
        msg = []
        if gaps:
            msg.append("not in any act: " + ", ".join(gaps))
        if overlaps:
            msg.append("in more than one act: " + ", ".join(overlaps))
        out.append(Check(SUITE, _cid(key, "_file", "act_coverage"), relpath, "acts cover every shot once", WARN,
                         "; ".join(msg)))
    elif len(covered) == len(acts):
        out.append(Check(SUITE, _cid(key, "_file", "act_coverage"), relpath, "acts cover every shot once", PASS,
                         f"{len(acts)} acts"))
    return out


def _check_shot_schema(key, relpath, shot, n) -> list[Check]:
    sid = str(shot.get("id") or f"#{n + 1}")
    cid = _cid(key, sid, "schema")
    problems = []
    missing = [k for k in SHOT_REQUIRED if k not in shot]
    if missing:
        problems.append("missing: " + ", ".join(missing))
    for k in STR_KEYS:
        if k in shot and not isinstance(shot[k], str):
            problems.append(f"{k} should be a string")
    for k in ("id", "camera", "action", "frame"):
        if isinstance(shot.get(k), str) and not shot[k].strip():
            problems.append(f"{k} is empty")
    if "chars" in shot:
        ch = shot["chars"]
        if not isinstance(ch, list) or not all(isinstance(c, str) and re.fullmatch(r"@[a-z][a-z0-9_]*", c) for c in ch):
            problems.append("chars should be a list of @handles")
        elif len(set(ch)) != len(ch):
            problems.append("chars has duplicates")
    if "motion" in shot and not (isinstance(shot["motion"], list) and all(isinstance(m, str) for m in shot["motion"])):
        problems.append("motion should be a list of strings")
    if "canon" in shot:
        c = shot["canon"]
        if not (isinstance(c, dict) and "lines" in c and "verdict" in c):
            problems.append("canon should be {lines, verdict}")
    for k in ("scene", "shot_type", "camera_move"):
        if k in shot and not isinstance(shot[k], str):
            problems.append(f"{k} should be a string")
    if "lens_mm" in shot and not (isinstance(shot["lens_mm"], (int, float)) and not isinstance(shot["lens_mm"], bool)
                                  and shot["lens_mm"] > 0):
        problems.append("lens_mm should be a number > 0")
    if "dialogue" in shot and shot["dialogue"] is not None and not isinstance(shot["dialogue"], (str, list, dict)):
        problems.append("dialogue should be null, text, a list or an object")
    if "blockout" in shot and not isinstance(shot["blockout"], dict):
        problems.append("blockout should be an object")
    unknown = sorted(k for k in shot if k not in SHOT_REQUIRED + SHOT_OPTIONAL + ("route",))
    if problems:
        return [Check(SUITE, cid, f"{relpath}#{sid}", "shot has required keys and types", FAIL, "; ".join(problems))]
    if unknown:
        return [Check(SUITE, cid, f"{relpath}#{sid}", "shot has required keys and types", WARN,
                      "unknown keys (not in the inferred schema): " + ", ".join(unknown))]
    return [Check(SUITE, cid, f"{relpath}#{sid}", "shot has required keys and types", PASS)]


def _check_dur(key, relpath, shot, n) -> Check:
    sid = str(shot.get("id") or f"#{n + 1}")
    d = shot.get("dur")
    if isinstance(d, (int, float)) and not isinstance(d, bool) and d > 0:
        return Check(SUITE, _cid(key, sid, "dur"), f"{relpath}#{sid}", "dur is a number > 0", PASS, f"{d:g} s")
    return Check(SUITE, _cid(key, sid, "dur"), f"{relpath}#{sid}", "dur is a number > 0", FAIL, f"dur = {d!r}")


def _check_grade(key, relpath, shot, n) -> Check:
    sid = str(shot.get("id") or f"#{n + 1}")
    g = shot.get("grade")
    if g in GRADES:
        return Check(SUITE, _cid(key, sid, "grade"), f"{relpath}#{sid}", "grade in S/A/B/C", PASS, g)
    return Check(SUITE, _cid(key, sid, "grade"), f"{relpath}#{sid}", "grade in S/A/B/C", FAIL,
                 f"grade = {g!r}; allowed {', '.join(GRADES)} (studio/pipeline.md step 4)")


def _check_route(key, relpath, shot, n) -> Check:
    sid = str(shot.get("id") or f"#{n + 1}")
    target = f"{relpath}#{sid}"
    name = "route follows decision A"
    cid = _cid(key, sid, "route")
    k = classify(shot)
    if "route" not in shot:
        return Check(SUITE, cid, target, name, FAIL,
                     f"route missing; classifier proposes '{k['proposed']}' ({k['reason']})",
                     _route_patch(relpath, shot, k["proposed"], k["reason"]))
    route = shot.get("route")
    if route not in ROUTES:
        return Check(SUITE, cid, target, name, FAIL, f"route = {route!r}; allowed 3d, ai",
                     _route_patch(relpath, shot, k["proposed"], k["reason"]))
    if route == "ai":
        heroes = ", ".join("@" + h for h in k["heroes"])
        if k["close"] and k["heroes"]:
            return Check(SUITE, cid, target, name, FAIL,
                         f"route ai but hero(es) {heroes} on screen in a close/medium framing ({', '.join(k['close'])}); decision A keeps hero close-ups on 3d",
                         _route_patch(relpath, shot, "3d", k["reason"]))
        if k["heroes"] and k["action"] and not k["crowd_wide"]:
            return Check(SUITE, cid, target, name, FAIL,
                         f"route ai but action beat ({', '.join(k['action'])}) with hero(es) {heroes}; decision A keeps action shots on 3d",
                         _route_patch(relpath, shot, "3d", k["reason"]))
        if k["close"]:
            return Check(SUITE, cid, target, name, WARN,
                         f"route ai on a close/medium framing ({', '.join(k['close'])}) with no hero; decision A allows ai only for wides/crowds/sky/water")
        if not (k["env"] and k["wide_cam"]):
            return Check(SUITE, cid, target, name, WARN,
                         "route ai but camera/frame text does not read as a wide/crowd/sky/water establishing shot")
        note = str(shot.get("route_note") or "")
        if not RENDER_DRIVEN.search(note):
            return Check(SUITE, cid, target, name, WARN,
                         "route ai ok by framing, but route_note does not say it is driven by our own render or locked key frame (decision A)")
        extra = f"; heroes {heroes} kept tiny in an extreme wide" if k["heroes"] else ""
        return Check(SUITE, cid, target, name, PASS, f"ai: {', '.join(k['env'])}{extra}")
    # route == "3d"
    camera, frame, _ = _texts(shot)
    if (not k["heroes"] and not k["close"] and not k["action"] and k["wide_cam"]
            and SKY_WATER.search(camera + " " + frame)):
        return Check(SUITE, cid, target, name, WARN,
                     f"3d on what reads as a pure sky/water wide with no hero ({', '.join(k['env'])}); allowed, could be ai")
    return Check(SUITE, cid, target, name, PASS, "3d")


def _check_chars(key, relpath, shot, n, names: dict | None = None) -> Check:
    """Every character the frame text puts on screen should be in chars (the cast list drives the
    verbatim passport descriptors in frame_prompts.md). Two readings: an @handle (certain), or a
    passport's display name such as 'Shalya' or 'Bharata' (not "Karna's chariot", which is a
    possession; "Shalya's shape" does count). This is the one place a chars gap is reported; suite b
    refers to this check instead of counting it again."""
    sid = str(shot.get("id") or f"#{n + 1}")
    chars = shot.get("chars") if isinstance(shot.get("chars"), list) else []
    have = {str(c).lstrip("@") for c in chars}
    _, frame, _ = _texts(shot)
    by_handle = sorted(set(HANDLE.findall(frame)) - have)
    by_name = [(nm, hs) for nm, hs in named_on_screen(frame, names or {}, have | set(by_handle))]
    name = "frame characters are listed in chars"
    if not by_handle and not by_name:
        return Check(SUITE, _cid(key, sid, "chars"), f"{relpath}#{sid}", name, PASS,
                     ", ".join(sorted("@" + h for h in have)) or "no characters")
    add = list(by_handle) + [hs[0] for _, hs in by_name if len(hs) == 1]
    parts = []
    if by_handle:
        parts.append("frame text @-mentions " + ", ".join("@" + h for h in by_handle))
    if by_name:
        parts.append("frame text names " + ", ".join(f"{nm} (@{'/@'.join(hs)})" for nm, hs in by_name))
    detail = ("; ".join(parts) + " on screen, but chars is " + json.dumps(chars, ensure_ascii=False)
              + "; add them so frame_prompts.md carries their passport descriptor (suite b checks the paste)")
    patch = ""
    if add:
        new_chars = list(chars) + ["@" + h for h in add]
        patch = (f"# {relpath}: shot {sid}\n-  \"chars\": {json.dumps(chars, ensure_ascii=False)},\n"
                 f"+  \"chars\": {json.dumps(new_chars, ensure_ascii=False)},")
    return Check(SUITE, _cid(key, sid, "chars"), f"{relpath}#{sid}", name, WARN, detail, patch)


def _check_teaser_set(repo, key, relpath, data, shots) -> list[Check]:
    """NEXT_TASKS task 5 proposes the teaser's ai set; report what the file actually holds."""
    cid = _cid(key, "_file", "teaser_ai_set")
    doc = repo / "docs" / "NEXT_TASKS.md"
    if not doc.is_file():
        return [Check(SUITE, cid, relpath, "teaser ai set matches NEXT_TASKS task 5", SKIP, "docs/NEXT_TASKS.md not found")]
    proposed = None
    for line in doc.read_text(encoding="utf-8").splitlines():
        if re.match(r"\|\s*5\s*\|", line) and "route" in line:
            seg = line.split("`ai`", 1)[1] if "`ai`" in line else line
            seg = re.split(r"the other", seg, maxsplit=1)[0]
            proposed = sorted(set(re.findall(r"\b[A-Z]\d{2}\b", seg)))
            break
    if not proposed:
        return [Check(SUITE, cid, relpath, "teaser ai set matches NEXT_TASKS task 5", SKIP,
                      "could not find task 5's proposed ai shots in docs/NEXT_TASKS.md")]
    actual = sorted(str(s.get("id")) for s in shots if isinstance(s, dict) and s.get("route") == "ai")
    n3d = sum(1 for s in shots if isinstance(s, dict) and s.get("route") == "3d")
    detail = (f"proposed ai: {', '.join(proposed)}; file holds ai: {', '.join(actual) or 'none'}; "
              f"3d: {n3d} of {len(shots)}")
    status = str(data.get("route_status", ""))
    if status:
        detail += f"; route_status: {status}"
    if actual == proposed:
        st = WARN if "propos" in status.lower() else PASS
        if st == WARN:
            detail += " (still marked proposed: awaiting sai's approval, task 5)"
        return [Check(SUITE, cid, relpath, "teaser ai set matches NEXT_TASKS task 5", st, detail)]
    return [Check(SUITE, cid, relpath, "teaser ai set matches NEXT_TASKS task 5", FAIL,
                  detail + f"; only in file: {', '.join(sorted(set(actual) - set(proposed))) or '-'}; "
                           f"missing from file: {', '.join(sorted(set(proposed) - set(actual))) or '-'}")]


def check_file(repo: Path, path: Path, names: dict | None = None) -> list[Check]:
    relpath = rel(repo, path)
    key = file_key(relpath)
    if relpath.startswith(LEGACY_PREFIXES):
        return [Check(SUITE, _cid(key, "_file", "legacy"), relpath, "legacy shot list", SKIP,
                      "legacy format under " + relpath.split("/", 1)[0] + "/ (pre-Decision-A schema); not validated")]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        return [Check(SUITE, _cid(key, "_file", "json"), relpath, "valid JSON", FAIL, f"{type(e).__name__}: {e}")]
    out = [Check(SUITE, _cid(key, "_file", "json"), relpath, "valid JSON", PASS)]
    if not isinstance(data, dict):
        out.append(Check(SUITE, _cid(key, "_file", "schema"), relpath, "top-level keys present", FAIL,
                         f"top level is {type(data).__name__}, expected an object"))
        return out
    shots = data.get("shots")
    if isinstance(shots, list) and shots and isinstance(shots[0], dict) and "dur" not in shots[0] \
            and ("duration" in shots[0] or "cut_s" in shots[0]):
        out.append(Check(SUITE, _cid(key, "_file", "legacy"), relpath, "legacy shot list", SKIP,
                         "shots use duration/cut_s, the pre-Decision-A schema; not validated"))
        return out
    out += _check_top(key, relpath, data)
    if not isinstance(shots, list):
        return out
    shots_d = [s for s in shots if isinstance(s, dict)]
    if len(shots_d) != len(shots):
        out.append(Check(SUITE, _cid(key, "_file", "shots_list"), relpath, "every shot is an object", FAIL,
                         f"{len(shots) - len(shots_d)} non-object entries"))
    out += _check_ids(key, relpath, shots_d)
    out += _check_runtime(key, relpath, data, shots_d, path.parent / "shots.md")
    out += _check_acts(key, relpath, data, shots_d)
    for n, shot in enumerate(shots_d):
        out += _check_shot_schema(key, relpath, shot, n)
        out.append(_check_dur(key, relpath, shot, n))
        out.append(_check_grade(key, relpath, shot, n))
        out.append(_check_route(key, relpath, shot, n))
        out.append(_check_chars(key, relpath, shot, n, names))
    if "ep01_arjuna_vs_karna" in relpath:
        out += _check_teaser_set(repo, key, relpath, data, shots_d)
    return out


def run(repo: Path = REPO) -> list[Check]:
    repo = Path(repo)
    files = find_shot_files(repo)
    out: list[Check] = []
    if not files:
        return [Check(SUITE, _cid("_repo", "found"), ".", "shots.json files exist", SKIP, "no shots.json found")]
    names = _display_names(load_passports(repo))
    for p in files:
        out += check_file(repo, p, names)
    # de-duplicate ids deterministically (e.g. two shots both missing an id)
    seen: dict[str, int] = {}
    for c in out:
        if c.id in seen:
            seen[c.id] += 1
            c.id = f"{c.id}~{seen[c.id]}"
        else:
            seen[c.id] = 0
    return sorted(out, key=lambda c: c.id)


def routes_patch(repo: Path = REPO) -> dict:
    """{shots.json path: {shot id: {route, route_note}}} for every current shot with no route: the
    classifier's proposal, to merge into each shot after sai confirms (NEXT_TASKS task 5 style)."""
    repo = Path(repo)
    out: dict = {}
    for p in find_shot_files(repo):
        relpath = rel(repo, p)
        if relpath.startswith(LEGACY_PREFIXES):
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        shots = data.get("shots") if isinstance(data, dict) else None
        if not isinstance(shots, list):
            continue
        for sh in shots:
            if isinstance(sh, dict) and "route" not in sh and "dur" in sh:
                k = classify(sh)
                out.setdefault(relpath, {})[str(sh.get("id"))] = {"route": k["proposed"],
                                                                  "route_note": route_note(k["proposed"], k["reason"])}
    return out


def write_routes_patch(repo: Path = REPO) -> Path:
    data = routes_patch(repo)
    summary = {f: {"ai": sorted(i for i, v in d.items() if v["route"] == "ai"),
                   "3d": len([1 for v in d.values() if v["route"] == "3d"])} for f, d in data.items()}
    doc = {"_how": ("Proposed route / route_note per shot (qa_shots classifier, decision A of 9 Dec 2026). "
                    "Nothing here is applied: after sai confirms, merge each entry into the shot with that id "
                    "in the named shots.json and add \"route_status\" at the top, as the teaser does."),
           "_summary": summary, "files": data}
    path = repo / ROUTES_PATCH_REL
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":  # pragma: no cover
    import sys
    if "--write-patches" in sys.argv:
        print("wrote", write_routes_patch(REPO))
    res = run(REPO)
    print(counts(res))
    for c in res:
        if c.status in (FAIL, WARN):
            print(f"{c.status.upper():4} {c.id}: {c.detail}")
