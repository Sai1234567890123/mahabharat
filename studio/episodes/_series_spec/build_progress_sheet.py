"""Build the series progress sheet (studio/episodes/SERIES_PROGRESS_SHEET.md) from the episode specs.

Usage (from repo root):
    python3 studio/episodes/_series_spec/build_progress_sheet.py

Reads (read-only, python3 stdlib only):
    studio/episodes/s[1-7]e[0-9][0-9]_*/shots.json        episode specs (schema: _series_spec/AGENT_BRIEF.md)
    studio/episodes/s1e01_the_scribe/sc0*/shots.json      S1E01 is split into per-scene files
    studio/episodes/ep01_arjuna_vs_karna/shots.json       the teaser (reported separately, reused in S6E21)
    studio/episodes/*/canon_check.md, */sound_cues.md     sign-off boxes, cue-sheet VO tables
    studio/series_plan.md                                 planned episode list and titles
    studio/cast/*/passport.md                             passport existence and status line
Writes only studio/episodes/SERIES_PROGRESS_SHEET.md. Output is sorted and deterministic for a given set of inputs and
date (set SOURCE_DATE_EPOCH to pin the date).
"""
import datetime
import difflib
import json
import os
import pathlib
import re
import sys

sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP_DIR = ROOT / "studio" / "episodes"
CAST = ROOT / "studio" / "cast"
PLAN = ROOT / "studio" / "series_plan.md"
BRIEF = EP_DIR / "_series_spec" / "AGENT_BRIEF.md"
OUT = EP_DIR / "SERIES_PROGRESS_SHEET.md"
TEASER = EP_DIR / "ep01_arjuna_vs_karna"

WORDS_PER_S = 2.3
AI_OK = ["establishing_wide", "crowd", "sky", "water"]
VERDICTS = ["canon", "dramatised", "added", "changed"]
UNROUTED = "unrouted"
UNSET = "(unset)"
NO_WORLD = "(none)"


# ---------------------------------------------------------------- helpers

def read_text(p):
    try:
        return pathlib.Path(p).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def load_json(p):
    try:
        return json.loads(read_text(p))
    except ValueError as e:
        print(f"WARNING: {p} does not parse: {e}", file=sys.stderr)
        return None


def ep_code(folder_name):
    m = re.match(r"s(\d)e(\d\d)_", folder_name)
    return f"S{m.group(1)}E{m.group(2)}" if m else folder_name


def short_world(w):
    return w.rsplit("/", 1)[-1] if w and w != NO_WORLD else w


def pct(a, b):
    return f"{100.0 * a / b:.1f}%" if b else "-"


def md_cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


def table(headers, rows, align=None):
    out = ["| " + " | ".join(headers) + " |"]
    align = align or ["---"] * len(headers)
    out.append("|" + "|".join(align) + "|")
    for r in rows:
        out.append("| " + " | ".join(md_cell(c) for c in r) + " |")
    return out


def dialogue_items(dl):
    """Return (who, line) pairs from a shot's dialogue field, whatever its shape."""
    if dl is None:
        return []
    if isinstance(dl, (str, dict)):
        dl = [dl]
    out = []
    if not isinstance(dl, list):
        return out
    for x in dl:
        if isinstance(x, str):
            out.append(("", x))
        elif isinstance(x, dict):
            line = ""
            for k in ("line", "en", "subtitle", "english", "text"):
                if isinstance(x.get(k), str) and x.get(k).strip():
                    line = x[k]
                    break
            out.append((str(x.get("who", "")).strip(), line))
    return out


def near_spellings(word, candidates):
    """Likely spelling variants only (kuvera/kubera, susarman/susharman): length within 1 and high similarity."""
    return [c for c in difflib.get_close_matches(word, candidates, n=3, cutoff=0.8) if abs(len(c) - len(word)) <= 1][:1]


def verdict_tokens(v):
    return [t for t in re.split(r"[ +/,]+", str(v or "").lower()) if t in VERDICTS]


# ---------------------------------------------------------------- loaders

def normalise_shot(s, ep, file_tag, scene_default):
    dl = dialogue_items(s.get("dialogue"))
    canon = s.get("canon") if isinstance(s.get("canon"), dict) else {}
    return {
        "ep": ep,
        "id": s.get("id", "?"),
        "scene": f"{file_tag}{s.get('scene') or scene_default}",
        "dur": s.get("dur") or 0,
        "chars": [c for c in (s.get("chars") or []) if isinstance(c, str)],
        "route": s.get("route") if s.get("route") in ("3d", "ai") else UNROUTED,
        "shot_type": s.get("shot_type") or UNSET,
        "world": s.get("matched_ue5_world") or NO_WORLD,
        "dialogue": dl,
        "verdicts": verdict_tokens(canon.get("verdict")),
    }


def scene_table_rows(canon_md):
    """Count rows of the '## Scenes' table in a canon_check.md (rows starting '| <number> |')."""
    rows, on = 0, False
    for ln in canon_md.splitlines():
        if ln.startswith("## "):
            on = ln.strip().lower().startswith("## scenes")
            continue
        if on and re.match(r"^\|\s*\d{1,2}\s*\|", ln):
            rows += 1
    return rows


def load_episode(folder):
    code = ep_code(folder.name)
    ep = {"code": code, "folder": folder.name, "notes": [], "shots": [], "scenes": 0, "runtime_target": 0,
          "title": ""}
    root_json = folder / "shots.json"
    if root_json.exists():
        d = load_json(root_json) or {}
        ep["title"] = d.get("title", "")
        ep["runtime_target"] = d.get("runtime_s") or 0
        ep["scenes"] = len(d.get("scenes") or [])
        ep["shots"] = [normalise_shot(s, code, "", "") for s in d.get("shots") or []]
        ep["composite"] = False
        return ep
    parts = sorted(folder.glob("sc[0-9]*/shots.json"))
    if not parts:
        return None
    ep["composite"] = True
    for p in parts:
        d = load_json(p) or {}
        tag = p.parent.name
        ep["runtime_target"] += d.get("runtime_s") or 0
        ep["shots"] += [normalise_shot(s, code, f"{tag}:", tag) for s in d.get("shots") or []]
        missing = []
        sh = d.get("shots") or []
        if sh and not any("route" in s for s in sh):
            missing.append("route")
        if sh and not any("shot_type" in s for s in sh):
            missing.append("shot_type")
        if sh and not any("matched_ue5_world" in s for s in sh):
            missing.append("matched_ue5_world")
        if sh and not any("dialogue" in s for s in sh):
            missing.append("dialogue")
        if not d.get("scenes"):
            missing.append("scenes list")
        if missing:
            ep["notes"].append(f"`{tag}/shots.json` ({len(sh)} shots) has no {', '.join(missing)}")
    n_rows = scene_table_rows(read_text(folder / "canon_check.md"))
    ep["scenes"] = n_rows or len({s["scene"] for s in ep["shots"]})
    ep["notes"].append(f"split into {len(parts)} per-scene files ({', '.join(p.parent.name for p in parts)}); "
                       f"scene count taken from the canon_check.md scene table ({n_rows} rows)")
    return ep


def signoff(canon_md):
    """Return (ticked, total) in the Sign-off section and (ticked, total) for every other checkbox."""
    sec = ""
    so = [0, 0]
    other = [0, 0]
    for ln in canon_md.splitlines():
        if ln.startswith("## "):
            sec = ln.lower()
            continue
        m = re.match(r"^\s*[-*]\s*\[([ xX])\]", ln)
        if not m:
            continue
        bucket = so if "sign-off" in sec or "sign off" in sec or "signoff" in sec else other
        bucket[1] += 1
        bucket[0] += m.group(1) in "xX"
    return tuple(so), tuple(other)


def cue_sheet(sound_md):
    """Count VO rows in sound_cues.md tables that have a Who column and a seconds column; sum their seconds."""
    rows, secs, fs = 0, 0.0, set(re.findall(r"FS-\d+", sound_md))
    sec_col = None
    for ln in sound_md.splitlines():
        if not ln.startswith("|"):
            sec_col = None
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        low = [c.lower() for c in cells]
        if "who" in low:
            sec_col = None
            for i, c in enumerate(low):
                if c in ("approx s", "~s", "sec", "s", "secs", "seconds") or c.startswith("approx"):
                    sec_col = i
            continue
        if sec_col is None or re.match(r"^-+$", cells[0].replace(":", "")):
            continue
        rows += 1
        if sec_col < len(cells):
            m = re.search(r"\d+(?:\.\d+)?", cells[sec_col])
            if m:
                secs += float(m.group())
    return rows, secs, len(fs)


def plan_titles():
    out = {}
    for ln in read_text(PLAN).splitlines():
        m = re.match(r"^\|\s*(\d{1,2})\s*\|\s*([^|]+?)\s*\|", ln)
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


def plan_season_of(ep_no):
    season = 0
    cur = None
    for ln in read_text(PLAN).splitlines():
        m = re.match(r"^## Season (\d)", ln)
        if m:
            cur = int(m.group(1))
        m = re.match(r"^\|\s*(\d{1,2})\s*\|", ln)
        if m and int(m.group(1)) == ep_no:
            season = cur
    return season


def brief_locked():
    txt = " ".join(read_text(BRIEF).split())
    m = re.search(r"Never edit a LOCKED passport \(([^)]*)\)", txt)
    return sorted(t.strip() for t in m.group(1).split(",")) if m else []


def passport_status(tag, locked_by_brief):
    p = CAST / tag / "passport.md"
    if not p.exists():
        return "missing", ""
    txt = read_text(p)
    first = next((ln for ln in txt.splitlines() if ln.strip()), "")
    status_txt = ""
    on = False
    for ln in txt.splitlines():
        if ln.startswith("## "):
            if on:
                break
            on = ln.strip().lower().startswith("## status")
            continue
        if on and ln.strip():
            status_txt = ln.strip()
            break
    if "LOCKED" in first:
        return "locked", ""
    if "text lock candidate" in status_txt.lower():
        return "v2 text lock candidate", ""
    if tag in locked_by_brief:
        head = re.sub(r"^#+\s*", "", first)[:60]
        return "locked (per AGENT_BRIEF)", f"file has no lock line; header: '{head}'"
    if status_txt:
        return "other", status_txt[:80]
    head = re.sub(r"^#+\s*", "", first)[:60]
    return "other", f"no Status section; header: '{head}'"


def run_validator(folders):
    """Use validate_specs.check() for the same numbers, if it imports; returns {folder_name: stats}."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import validate_specs as vs  # noqa: E402
        reg = vs.load_register()
        src = vs.source_lengths()
    except Exception as e:  # noqa: BLE001
        print(f"WARNING: validator not usable for the cross-check: {e}", file=sys.stderr)
        return None
    out = {}
    for f in folders:
        if (f / "shots.json").exists():
            _, _, st = vs.check(f, reg, src)
            out[f.name] = st
    return out


# ---------------------------------------------------------------- main

def main():
    if os.environ.get("SOURCE_DATE_EPOCH"):
        today = datetime.datetime.fromtimestamp(int(os.environ["SOURCE_DATE_EPOCH"]), datetime.timezone.utc).date()
    else:
        today = datetime.datetime.now(datetime.timezone.utc).date()

    folders = sorted(p for p in EP_DIR.glob("s[1-7]e[0-9][0-9]_*") if p.is_dir())
    eps = [e for e in (load_episode(f) for f in folders) if e]
    titles = plan_titles()
    for e in eps:
        if not e["title"]:
            e["title"] = titles.get(int(e["code"][3:]), e["folder"])

    teaser = None
    if (TEASER / "shots.json").exists():
        td = load_json(TEASER / "shots.json") or {}
        teaser = {"title": td.get("title", ""), "runtime_target": td.get("runtime_s") or 0,
                  "shots": [normalise_shot(s, "teaser", "", "") for s in td.get("shots") or []]}

    locked = brief_locked()
    all_shots = [s for e in eps for s in e["shots"]]
    ep_order = {e["code"]: i for i, e in enumerate(eps)}

    # cast
    cast = {}

    def cast_row(tag):
        return cast.setdefault(tag, {"shots": 0, "eps": set(), "lines": 0, "speak_eps": set(), "teaser": 0})

    untagged = {}
    for s in all_shots:
        for c in set(s["chars"]):
            r = cast_row(c)
            r["shots"] += 1
            r["eps"].add(s["ep"])
        for who, line in s["dialogue"]:
            if not line.strip():
                continue
            if who.startswith("@"):
                r = cast_row(who)
                r["lines"] += 1
                r["speak_eps"].add(s["ep"])
            else:
                u = untagged.setdefault(who or "(blank)", {"lines": 0, "eps": set()})
                u["lines"] += 1
                u["eps"].add(s["ep"])
    if teaser:
        for s in teaser["shots"]:
            for c in set(s["chars"]):
                cast_row(c)["teaser"] += 1

    passports = sorted(p.parent.name for p in CAST.glob("*/passport.md"))
    pstat = {t: passport_status(t.lstrip("@"), locked) for t in cast}
    missing = sorted(t for t in cast if pstat[t][0] == "missing")
    speakers = sorted(t for t in cast if cast[t]["lines"])
    onscreen = sorted(t for t in cast if cast[t]["shots"] or cast[t]["teaser"])
    unused_passports = sorted(p for p in passports if f"@{p}" not in cast)

    def eps_str(eset):
        return ", ".join(sorted(eset, key=lambda c: ep_order.get(c, 99)))

    # ---------------------------------------------------------- per-episode numbers
    per_ep = []
    for e in eps:
        sh = e["shots"]
        n3, nai = sum(s["route"] == "3d" for s in sh), sum(s["route"] == "ai" for s in sh)
        nun = sum(s["route"] == UNROUTED for s in sh)
        words = sum(len(line.split()) for s in sh for _, line in s["dialogue"])
        dshots = sum(any(line.strip() for _, line in s["dialogue"]) for s in sh)
        vc = {v: sum(v in s["verdicts"] for s in sh) for v in VERDICTS}
        cm = read_text(EP_DIR / e["folder"] / "canon_check.md")
        so, other = signoff(cm) if cm else ((0, 0), (0, 0))
        sound_p = EP_DIR / e["folder"] / "sound_cues.md"
        cue = cue_sheet(read_text(sound_p)) if sound_p.exists() else None
        worlds = sorted({short_world(s["world"]) for s in sh if s["world"] != NO_WORLD})
        per_ep.append({"e": e, "shots": len(sh), "3d": n3, "ai": nai, "un": nun, "dur": sum(s["dur"] for s in sh),
                       "words": words, "dshots": dshots, "vc": vc, "so": so, "other": other,
                       "has_cc": bool(cm), "cue": cue, "worlds": worlds})

    T = {k: sum(p[k] for p in per_ep) for k in ("shots", "3d", "ai", "un", "dur", "words", "dshots")}
    T["scenes"] = sum(p["e"]["scenes"] for p in per_ep)
    T["target"] = sum(p["e"]["runtime_target"] for p in per_ep)
    T["vc"] = {v: sum(p["vc"][v] for p in per_ep) for v in VERDICTS}
    T["so"] = (sum(p["so"][0] for p in per_ep), sum(p["so"][1] for p in per_ep))
    T["other"] = (sum(p["other"][0] for p in per_ep), sum(p["other"][1] for p in per_ep))
    n_planned = len(titles)

    L = []
    L.append("# Series progress sheet")
    L.append("")
    L.append(f"Generated {today.isoformat()} (UTC) by `studio/episodes/_series_spec/build_progress_sheet.py`. "
             "Do not edit by hand. Regenerate from the repo root with:")
    L.append("")
    L.append("```")
    L.append("python3 studio/episodes/_series_spec/build_progress_sheet.py")
    L.append("```")
    L.append("")
    L.append("**Route rule (Decision A, sai, 9 Dec 2026):** `route: \"ai\"` only when `shot_type` is "
             + ", ".join(f"`{t}`" for t in AI_OK)
             + "; every other shot (hero close-up, dialogue, action, combat, astra, sacred, emotional) is `3d` "
               "(Blender 5.3 + Unreal 5.8). Every `ai` shot needs a `route_note`.")
    L.append("")
    L.append(f"Sources: `studio/episodes/s[1-7]eNN_*/shots.json` (S1E01 from its per-scene `sc0*/shots.json`), "
             f"`canon_check.md`, `sound_cues.md`, `studio/series_plan.md`, `studio/cast/*/passport.md`. Runtime is the "
             f"sum of shot `dur`. Spoken seconds are estimated at {WORDS_PER_S} words/s from the English subtitle "
             f"text in each shot's `dialogue[].line`. The teaser (`ep01_arjuna_vs_karna`) is kept out of the series "
             f"totals and listed on its own.")
    L.append("")

    # ---------------------------------------------------------- totals
    L.append("## Series totals")
    L.append("")
    rows = [
        ["Episodes specced", f"{len(eps)} of {n_planned} in series_plan.md"],
        ["Scenes", T["scenes"]],
        ["Anchor shots", T["shots"]],
        ["3d shots", f"{T['3d']} ({pct(T['3d'], T['shots'])})"],
        ["ai shots", f"{T['ai']} ({pct(T['ai'], T['shots'])})"],
    ]
    if T["un"]:
        rows.append(["Unrouted shots (no `route` field)", f"{T['un']} ({pct(T['un'], T['shots'])})"])
    rows += [
        ["Runtime (sum of shot dur)", f"{T['dur']} s = {T['dur'] / 60:.1f} min (targets: {T['target']} s = "
                                      f"{T['target'] / 60:.1f} min)"],
        ["Dialogue / VO", f"{T['words']} words in {T['dshots']} shots, about {T['words'] / WORDS_PER_S / 60:.1f} min "
                          f"spoken"],
        ["Distinct speaking characters (@tags)", len(speakers)],
        ["Untagged speaker labels (crowd, VO, chorus)", len(untagged)],
        ["Distinct on-screen character tags", f"{len(onscreen)} (incl. teaser)"],
        ["Passports existing", f"{len(passports)} (`studio/cast/*/passport.md`; "
                               f"{sum(1 for t in cast if pstat[t][0] != 'missing')} of them used by a tag)"],
        ["Tags with no passport", len(missing)],
        ["Shot canon verdicts", " / ".join(f"{v} {T['vc'][v]}" for v in VERDICTS)],
        ["sai sign-off boxes ticked", f"{T['so'][0]} of {T['so'][1]}"],
        ["Period/look checklist boxes ticked", f"{T['other'][0]} of {T['other'][1]}"],
    ]
    L += table(["Measure", "Value"], rows)
    L.append("")

    # ---------------------------------------------------------- per episode
    L.append("## Per episode")
    L.append("")
    hdr = ["S/E", "Title", "Scenes", "Shots", "3d", "ai", "ai %", "Runtime s", "Dlg words", "Est. spoken s",
           "Shots w/ dlg", "canon", "dram.", "added", "changed", "Sign-off ticked", "Worlds"]
    rows = []
    for p in per_ep:
        e = p["e"]
        three = f"{p['3d']}" + (f" (+{p['un']} unrouted)" if p["un"] else "")
        so = f"{p['so'][0]}/{p['so'][1]}" if p["has_cc"] else "no canon_check.md"
        rows.append([e["code"], e["title"], e["scenes"], p["shots"], three, p["ai"], pct(p["ai"], p["shots"]),
                     p["dur"], p["words"], round(p["words"] / WORDS_PER_S), p["dshots"],
                     p["vc"]["canon"], p["vc"]["dramatised"], p["vc"]["added"], p["vc"]["changed"], so,
                     ", ".join(p["worlds"]) or "-"])
    rows.append(["**Total**", "", T["scenes"], T["shots"], T["3d"], T["ai"], pct(T["ai"], T["shots"]), T["dur"],
                 T["words"], round(T["words"] / WORDS_PER_S), T["dshots"], T["vc"]["canon"], T["vc"]["dramatised"],
                 T["vc"]["added"], T["vc"]["changed"], f"{T['so'][0]}/{T['so'][1]}", ""])
    L += table(hdr, rows)
    L.append("")
    L.append("Sign-off counts only the boxes under `## Sign-off` in `canon_check.md` (sai's decisions); the period and "
             "look checklist boxes are counted separately below.")
    L.append("")
    notes = [(p["e"]["code"], n) for p in per_ep for n in p["e"]["notes"]]
    if notes:
        L.append("Notes on episode data:")
        L.append("")
        for code, n in notes:
            L.append(f"- {code}: {n}.")
        L.append("")

    # cross-check vs validator and cue sheet
    vstats = run_validator(folders)
    L.append("### Cross-checks")
    L.append("")
    hdr = ["S/E", "validate_specs (shots/3d/ai/s)", "Match", "Look boxes ticked", "Cue-sheet VO rows",
           "Cue-sheet VO s", "Shot dlg lines", "FS ids in cues"]
    rows = []
    for p in per_ep:
        e = p["e"]
        v = (vstats or {}).get(e["folder"])
        if v:
            vtxt = f"{v['shots']}/{v['3d']}/{v['ai']}/{v['dur']}"
            ok = (v["shots"], v["3d"], v["ai"], v["dur"]) == (p["shots"], p["3d"], p["ai"], p["dur"])
            match = "yes" if ok else "**NO**"
        else:
            vtxt, match = "not run (no top-level shots.json)", "-"
        n_lines = sum(1 for s in e["shots"] for _, ln in s["dialogue"] if ln.strip())
        cue = p["cue"]
        rows.append([e["code"], vtxt, match, f"{p['other'][0]}/{p['other'][1]}",
                     cue[0] if cue else "no sound_cues.md", f"{cue[1]:.0f}" if cue else "-", n_lines,
                     cue[2] if cue else "-"])
    L += table(hdr, rows)
    L.append("")
    L.append("Cue-sheet VO rows/seconds are read from the `| Shot | Who | Line | ... s |` tables in each "
             "`sound_cues.md` (seconds as the writer estimated them, mostly at about 2.5 words/s); they are a "
             "cross-check on the shot dialogue, not the source of the dialogue columns above.")
    L.append("")

    # ---------------------------------------------------------- teaser
    if teaser:
        sh = teaser["shots"]
        n3, nai = sum(s["route"] == "3d" for s in sh), sum(s["route"] == "ai" for s in sh)
        L.append("## Teaser (reused in S6E21)")
        L.append("")
        tags = sorted({c for s in sh for c in s["chars"]})
        L += table(["Folder", "Title", "Shots", "3d", "ai", "ai %", "Runtime s", "Characters"],
                   [["ep01_arjuna_vs_karna (teaser, reused in S6E21)", teaser["title"], len(sh), n3, nai,
                     pct(nai, len(sh)), sum(s["dur"] for s in sh), ", ".join(tags)]])
        L.append("")
        L.append(f"Teaser shots carry `route` but no `shot_type`, `scene` or `matched_ue5_world`, so they are not in "
                 f"the shot-type or worlds tables.")
        L.append("")

    # ---------------------------------------------------------- cast
    L.append("## Cast appearances")
    L.append("")
    L.append("One row per `@tag` used in a shot's `chars` or as a dialogue speaker. Shots = series shots with the tag "
             "on screen (teaser counted separately); Eps counts episodes where the tag is on screen or speaks. Passport status: **locked**, **v2 text lock candidate**, "
             "**missing**, or other (summarised).")
    L.append("")
    rows = []
    for t in sorted(cast, key=lambda x: (-cast[x]["shots"], x)):
        r = cast[t]
        st, note = pstat[t]
        voice_only = r["speak_eps"] - r["eps"]
        ep_txt = ", ".join([eps_str(r["eps"])] * bool(r["eps"]) + [f"voice only: {eps_str(voice_only)}"] * bool(voice_only))
        rows.append([f"`{t}`", r["shots"], len(r["eps"] | r["speak_eps"]), ep_txt or "-", r["lines"], r["teaser"] or "",
                     st + (f" ({note})" if note else "")])
    L += table(["Tag", "Shots", "Eps", "Episodes", "Dlg lines", "Teaser shots", "Passport"], rows)
    L.append("")
    counts = {}
    for t in cast:
        counts[pstat[t][0]] = counts.get(pstat[t][0], 0) + 1
    L.append("Passport status of used tags: " + ", ".join(f"{k} {counts[k]}" for k in sorted(counts)) + ".")
    L.append("")
    if unused_passports:
        L.append(f"Passports with no tag in any shot yet ({len(unused_passports)}): "
                 + ", ".join(f"`{p}`" for p in unused_passports) + ".")
        L.append("")

    # ---------------------------------------------------------- worlds
    L.append("## Worlds needed")
    L.append("")
    wmap = {}
    for s in all_shots:
        w = wmap.setdefault(s["world"], {"shots": 0, "3d": 0, "ai": 0, "eps": set()})
        w["shots"] += 1
        w[s["route"]] = w.get(s["route"], 0) + 1
        w["eps"].add(s["ep"])
    rows = []
    for w in sorted(wmap, key=lambda x: (-wmap[x]["shots"], x)):
        r = wmap[w]
        if w == NO_WORLD:
            status = "no world field"
        else:
            status = "**unbuilt**" if w.startswith("/Game/Unbuilt/") else "built"
        rows.append([short_world(w), f"`{w}`" if w != NO_WORLD else w, status, r["shots"], r["3d"], r["ai"],
                     len(r["eps"]), eps_str(r["eps"])])
    L += table(["World", "Path", "Status", "Shots", "3d", "ai", "Eps", "Episodes"], rows)
    L.append("")
    nb = sorted(w for w in wmap if w.startswith("/Game/Unbuilt/"))
    L.append(f"{len(nb)} unbuilt worlds carry {sum(wmap[w]['shots'] for w in nb)} of {T['shots']} shots. "
             "\"built\" only means the path is not under `/Game/Unbuilt/`; it is not checked against the Unreal "
             "project.")
    L.append("")

    # ---------------------------------------------------------- shot types
    L.append("## Shot types by route")
    L.append("")
    types = {}
    for s in all_shots:
        r = types.setdefault(s["shot_type"], {"3d": 0, "ai": 0, UNROUTED: 0})
        r[s["route"]] += 1
    rows = []
    for t in sorted(types, key=lambda x: (x not in AI_OK, x == UNSET, x)):
        r = types[t]
        tot = r["3d"] + r["ai"] + r[UNROUTED]
        rows.append([f"`{t}`" if t != UNSET else t, "yes" if t in AI_OK else "no", r["3d"], r["ai"],
                     r[UNROUTED] or "", tot, pct(tot, T["shots"])])
    rows.append(["**Total**", "", T["3d"], T["ai"], T["un"] or "", T["shots"], "100.0%"])
    L += table(["Shot type", "ai allowed", "3d", "ai", "Unrouted", "Total", "Share"], rows)
    L.append("")
    breaches = sorted(f"{s['ep']} {s['id']}" for s in all_shots if s["route"] == "ai" and s["shot_type"] not in AI_OK)
    L.append("Decision A breaches (ai on a non-allowed type): " + (", ".join(breaches) if breaches else "none") + ".")
    L.append("")

    # ---------------------------------------------------------- missing passports
    L.append("## Missing passports")
    L.append("")
    if missing:
        rows = []
        for t in sorted(missing, key=lambda x: (-(cast[x]["shots"] + cast[x]["lines"]), x)):
            r = cast[t]
            close = near_spellings(t.lstrip("@"), passports)
            close_tags = near_spellings(t, [m for m in missing if m != t])
            hint = []
            if close:
                hint.append(f"spelling of `{close[0]}`?")
            if close_tags:
                hint.append(f"same as `{close_tags[0]}`?")
            rows.append([f"`{t}`", r["shots"], r["lines"], eps_str(r["eps"] | r["speak_eps"]), " ".join(hint)])
        L += table(["Tag", "Shots on screen", "Dlg lines", "Episodes", "Possible alias"], rows)
    else:
        L.append("None.")
    L.append("")

    # ---------------------------------------------------------- untagged speakers
    L.append("## Untagged speaker labels")
    L.append("")
    L.append("Dialogue `who` values that are not `@tags` (crowds, choruses, voices). They are counted in the dialogue "
             "word totals but not as speaking characters, and need no passport unless one is made a tag.")
    L.append("")
    if untagged:
        L += table(["Label", "Lines", "Episodes"],
                   [[u, untagged[u]["lines"], eps_str(untagged[u]["eps"])] for u in sorted(untagged)])
    else:
        L.append("None.")
    L.append("")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(eps)} episodes, {T['scenes']} scenes, {T['shots']} shots "
          f"(3d {T['3d']}, ai {T['ai']}, unrouted {T['un']}), {T['dur']} s, {len(speakers)} speaking tags, "
          f"{len(missing)} tags without passport")
    if vstats:
        bad = [p["e"]["code"] for p in per_ep if p["e"]["folder"] in vstats and
               (vstats[p["e"]["folder"]]["shots"], vstats[p["e"]["folder"]]["3d"], vstats[p["e"]["folder"]]["ai"],
                vstats[p["e"]["folder"]]["dur"]) != (p["shots"], p["3d"], p["ai"], p["dur"])]
        print("validator cross-check: " + ("all match" if not bad else "MISMATCH in " + ", ".join(bad)))


if __name__ == "__main__":
    main()
