"""Collect everything the Master Production Control Dashboard shows, read-only, from the repo.

    from hub_data import collect
    data = collect(Path("."))      # plain dict, JSON-serialisable, deterministic for one commit

Nothing here writes to the repo, renders, imports Blender, or touches the network. Every list is sorted
or kept in file order so the same commit always gives the same dict. Facts that are not in repo files
(PR metadata, progress reported outside git) come only from the committed snapshots in
tools/studio_hub/data/.
"""
from __future__ import annotations

import ast
import csv
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

HUB = Path(__file__).resolve().parent

# --------------------------------------------------------------------------------------------- helpers


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return ""


def _rows(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _json(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _rel(repo: Path, p: Path) -> str:
    try:
        return p.resolve().relative_to(repo.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def _md_tables(text: str) -> list[dict]:
    """Every markdown pipe table in text: {"heading", "header", "rows"} with cells stripped."""
    out, heading, i = [], "", 0
    lines = text.splitlines()
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            heading = ln.lstrip("#").strip()
        if ln.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            out.append({"heading": heading, "header": header, "rows": rows})
            i = j
            continue
        i += 1
    return out


def _plain(md: str) -> str:
    """Markdown cell -> plain text (drop **, `, links keep their label)."""
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", md)
    return s.replace("**", "").replace("`", "").strip()


# --------------------------------------------------------------------------------------------- 1. story

SEASON_RE = re.compile(r"^## Season (\d+)\.\s*(.+?)\s*\((.+)\)\s*$")


def _expand_chapters(src: str, chapter_ids: set[str]) -> list[str]:
    """'B01C097-B01C101; about B02C047' -> sorted chapter ids that exist in chapters.csv."""
    found: set[str] = set()
    for a, b in re.findall(r"(B\d\dC\d{3})\s*-\s*(?:about\s+)?(B\d\dC\d{3})", src):
        if a[:3] == b[:3]:
            for n in range(int(a[4:]), int(b[4:]) + 1):
                found.add(f"{a[:3]}C{n:03d}")
    found.update(re.findall(r"B\d\dC\d{3}", src))
    return sorted(c for c in found if c in chapter_ids) if chapter_ids else sorted(found)


def _episode_folder_stats(repo: Path, folder: Path | None) -> dict:
    st = dict(folder="", exists=False, scenes=0, shots=0, route_3d=0, route_ai=0, route_unset=0,
              grades={}, runtime_s=0, canon_check=False, frame_prompts=False, animatic=False, shots_json=[])
    if folder is None or not folder.is_dir():
        return st
    st["folder"] = _rel(repo, folder)
    st["exists"] = True
    grades: Counter = Counter()
    for sj in sorted(folder.rglob("shots.json")):
        d = _json(sj, {})
        shots = d.get("shots", d) if isinstance(d, dict) else d
        if not isinstance(shots, list):
            continue
        st["shots_json"].append(_rel(repo, sj))
        st["scenes"] += 1
        st["shots"] += len(shots)
        if isinstance(d, dict):
            try:
                st["runtime_s"] += int(d.get("runtime_s") or 0)
            except (TypeError, ValueError):
                pass
        for s in shots:
            r = (s.get("route") or "").lower() if isinstance(s, dict) else ""
            if r == "3d":
                st["route_3d"] += 1
            elif r == "ai":
                st["route_ai"] += 1
            else:
                st["route_unset"] += 1
            g = s.get("grade") if isinstance(s, dict) else None
            if g:
                grades[str(g)] += 1
    st["grades"] = {g: grades[g] for g in ("S", "A", "B", "C") if grades.get(g)} | {
        g: n for g, n in sorted(grades.items()) if g not in ("S", "A", "B", "C")}
    names = [p.name for p in folder.rglob("*") if p.is_file()]
    st["canon_check"] = any(n.startswith("canon_check") for n in names)
    st["frame_prompts"] = any(n.startswith("frame_prompts") for n in names)
    st["animatic"] = any(n.startswith("animatic") for n in names)
    return st


def _status_rows(repo: Path) -> dict:
    """docs/STATUS.md 'Episodes' table -> {key: state text} for teaser / s1e01 / pilot."""
    out = {}
    for t in _md_tables(_read(repo / "docs/STATUS.md")):
        if t["header"][:2] == ["Episode", "State"]:
            for r in t["rows"]:
                if len(r) < 2:
                    continue
                name = r[0]
                key = ("teaser" if name.lower().startswith("teaser") else
                       "pilot" if name.lower().startswith("pilot") else
                       (re.match(r"(S\d+E\d+)", name).group(1).lower() if re.match(r"S\d+E\d+", name) else name))
                out[key] = _plain(r[1])
    return out


def _pipeline_matrix(repo: Path) -> dict:
    """studio/pipeline.md live table: step x episode -> {state, text}."""
    for t in _md_tables(_read(repo / "studio/pipeline.md")):
        if t["header"] and t["header"][0] == "Step" and len(t["header"]) >= 3 and "Teaser" in t["header"][1]:
            cols = [_plain(h) for h in t["header"][1:]]
            keys = ["teaser" if "Teaser" in c else (re.match(r"(S\d+E\d+)", c).group(1).lower()
                                                     if re.match(r"S\d+E\d+", c) else c) for c in cols]
            steps = []
            for r in t["rows"]:
                cells = []
                for c in r[1:len(cols) + 1]:
                    txt = _plain(c)
                    low = txt.lower()
                    state = ("todo" if low.startswith("not started") else
                             "done" if low.startswith(("locked", "built", "done")) else "wip")
                    cells.append({"state": state, "text": txt})
                steps.append({"step": _plain(r[0]), "cells": cells})
            return {"columns": cols, "keys": keys, "steps": steps}
    return {"columns": [], "keys": [], "steps": []}


def _derive_state(text: str, st: dict) -> str:
    low = text.lower()
    if "finished" in low:
        return "finished (concept)"
    if "canon locked" in low:
        return "canon locked"
    if st.get("exists"):
        return "in progress"
    return "planned"


def collect_story(repo: Path) -> dict:
    books = _rows(repo / "mahabharat-research/db/books.csv")
    chapters = _rows(repo / "mahabharat-research/db/chapters.csv")
    chapter_ids = {c["chapter_id"] for c in chapters}
    status = _status_rows(repo)
    pipeline = _pipeline_matrix(repo)
    pipe_by_key = {}
    for ci, k in enumerate(pipeline["keys"]):
        cells = [s["cells"][ci] for s in pipeline["steps"] if ci < len(s["cells"])]
        pipe_by_key[k] = {"done": sum(c["state"] == "done" for c in cells),
                          "wip": sum(c["state"] == "wip" for c in cells), "total": len(cells)}

    # 24-episode plan
    plan = _read(repo / "studio/series_plan.md")
    seasons, episodes, cur = [], [], None
    for t_line in plan.splitlines():
        m = SEASON_RE.match(t_line.strip())
        if m:
            cur = {"season": int(m.group(1)), "title": m.group(2), "parvas_label": m.group(3), "episodes": []}
            seasons.append(cur)
    for t in _md_tables(plan):
        m = SEASON_RE.match("## " + t["heading"]) if t["heading"].startswith("Season") else None
        if not m or t["header"][:2] != ["Ep", "Title"]:
            continue
        sn = int(m.group(1))
        for r in t["rows"]:
            if len(r) < 4 or not r[0].isdigit():
                continue
            ep = int(r[0])
            chs = _expand_chapters(r[3], chapter_ids)
            parvas = sorted({c[:3] for c in chs} | set(re.findall(r"(B\d\d)C", r[3])))
            episodes.append(dict(key=f"s{sn}e{ep:02d}", code=f"S{sn}E{ep:02d}", season=sn, ep=ep, title=_plain(r[1]),
                                 key_scenes=_plain(r[2]), source=_plain(r[3]), chapters=chs, parvas=parvas))
    for s in seasons:
        s["episodes"] = [e["code"] for e in episodes if e["season"] == s["season"]]

    ep_dir = repo / "studio/episodes"
    folders = sorted(p for p in ep_dir.iterdir() if p.is_dir()) if ep_dir.is_dir() else []

    def folder_for(e):
        pre = f"s{e['season']}e{e['ep']:02d}_"
        for p in folders:
            if p.name.lower().startswith(pre):
                return p
        return None

    rows = []
    # specials first: pilot and teaser
    pilot_st = _episode_folder_stats(repo, repo / "preproduction")
    pilot_st["folder"] = "preproduction" if (repo / "preproduction").is_dir() else ""
    pilot_text = status.get("pilot", "")
    rows.append(dict(key="pilot", code="Pilot", season=0, ep=0, title="The First Conch", kind="pilot",
                     key_scenes="Concept pilot (Oct 2026); its first-conch beat returns in S5E17 \"The Gita\".",
                     source="B06 (Bhishma Parva)", chapters=[], parvas=["B06"], related="S5E17",
                     status_text=pilot_text, state=_derive_state(pilot_text, pilot_st), pipeline=None, **pilot_st))
    teaser_dir = ep_dir / "ep01_arjuna_vs_karna"
    t_st = _episode_folder_stats(repo, teaser_dir if teaser_dir.is_dir() else None)
    t_text = status.get("teaser", "")
    rows.append(dict(key="teaser", code="Teaser", season=6, ep=0, title="The Anjalika", kind="teaser",
                     key_scenes="Arjuna vs Karna duel, released first; returns inside S6E21.",
                     source="B08C089-B08C091", chapters=_expand_chapters("B08C089-B08C091", chapter_ids),
                     parvas=["B08"], related="S6E21", status_text=t_text, state=_derive_state(t_text, t_st),
                     pipeline=pipe_by_key.get("teaser"), **t_st))
    for e in episodes:
        st = _episode_folder_stats(repo, folder_for(e))
        txt = status.get(e["code"].lower(), "")
        related = "Teaser" if e["ep"] == 21 else ("Pilot" if e["ep"] == 17 else "")
        rows.append(dict(e, kind="episode", related=related, status_text=txt, state=_derive_state(txt, st),
                         pipeline=pipe_by_key.get(e["code"].lower()), **st))

    # parvas
    annotated = {p.stem for p in (repo / "mahabharat-research/annotations").glob("B*.json")}
    digests = {p.stem[:3] for p in (repo / "studio/refs/asset-catalogue/digests").glob("P*_digest.md")}
    ch_by_book = Counter(c["book_id"] for c in chapters)
    parvas = []
    for b in books:
        bid = b["book_id"]
        eps = [r["code"] for r in rows if bid in r["parvas"]]
        used = sorted({c for r in rows if r["kind"] == "episode" for c in r["chapters"] if c.startswith(bid)})
        parvas.append(dict(id=bid, number=int(b["parva_number"]), name=b["book"], chapters=int(b["chapters"]),
                           chapters_in_db=ch_by_book.get(bid, 0), words=int(b["words_total"] or 0),
                           source=b["source"], annotated=bid in annotated, digest=f"P{int(b['parva_number']):02d}" in digests,
                           reader=(repo / f"mahabharat-research/reader/{bid}-{b['book'].split()[0].lower()}.html").exists(),
                           episodes=eps, chapters_used=len(used)))
    n_ep = sum(r["kind"] == "episode" for r in rows)
    return dict(seasons=seasons, episodes=rows, parvas=parvas, pipeline=pipeline,
                totals=dict(planned_episodes=n_ep, seasons=len(seasons),
                            episode_folders=sum(r["exists"] for r in rows if r["kind"] == "episode"),
                            shots=sum(r["shots"] for r in rows), parvas=len(parvas),
                            parvas_with_episodes=sum(bool(p["episodes"]) for p in parvas),
                            chapters=len(chapters), sources=["studio/series_plan.md", "docs/STATUS.md",
                                                             "studio/pipeline.md", "mahabharat-research/db/books.csv",
                                                             "mahabharat-research/db/chapters.csv", "studio/episodes/*/shots.json"]))


# --------------------------------------------------------------------------------------------- 2. concept rebuild

AGENTS = 5  # mirrors concept_rebuild/targets.py (read, never imported or executed)


def _targets_agents(src: str) -> int:
    try:
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "AGENTS" for t in node.targets):
                return int(ast.literal_eval(node.value))
    except (SyntaxError, ValueError):
        pass
    return AGENTS


def _spec_info(p: Path) -> dict:
    """TITLE / CHECKLIST / VISUAL / TARGET_CELL of one spec file via ast (never executed)."""
    info = dict(title="", checklist=0, visual_items=0, visual={"pass": 0, "partial": 0, "fail": 0, "pending": 0},
                target_cell="", parse_ok=True)
    try:
        tree = ast.parse(_read(p))
    except SyntaxError:
        info["parse_ok"] = False
        return info
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        names = [getattr(t, "id", "") for t in node.targets]
        try:
            if "TITLE" in names:
                info["title"] = str(ast.literal_eval(node.value))
            elif "TARGET_CELL" in names:
                info["target_cell"] = ",".join(str(x) for x in ast.literal_eval(node.value))
            elif "CHECKLIST" in names and isinstance(node.value, ast.List):
                info["checklist"] = len(node.value.elts)
                info["visual_items"] = sum(
                    1 for e in node.value.elts if isinstance(e, ast.Call) and any(
                        k.arg == "visual" and isinstance(k.value, ast.Constant) and k.value.value for k in e.keywords))
            elif "VISUAL" in names:
                for v in ast.literal_eval(node.value).values():
                    w = str(v).split(":")[0].strip().lower()
                    info["visual"][w if w in info["visual"] else "pending"] += 1
        except (ValueError, TypeError, SyntaxError):
            continue
    return info


def collect_concepts(repo: Path, snap: dict) -> dict:
    root = repo / "studio/tools/blender/concept_rebuild"
    lib = repo / "studio/refs/library"
    agents = _targets_agents(_read(root / "targets.py"))
    idx = {r["concept_id"]: r for r in _rows(lib / "09_ue5_concept_frames_index.csv")}
    amap = {r["concept_id"]: r for r in _rows(lib / "08_concept_to_real_asset_map.csv")}
    matrix = OrderedDict((r["reference_id"], r) for r in _rows(lib / "07_deep_style_matrix.csv"))
    concepts = _rows(lib / "03_concepts.csv")
    specs = {p.stem: p for p in sorted((root / "specs").glob("*.py")) if not p.stem.startswith("_")}
    targets = []
    for i, r in enumerate(concepts):
        cid = r["concept_id"]
        refs = re.findall(r"REF-\d+", r.get("source_reference_ids", ""))
        targets.append(dict(id=cid, kind="CON", title=r.get("concept_title", ""), ref=refs[0] if refs else "",
                            episode=r.get("episode", ""), district=idx.get(cid, {}).get("ue5_district", ""),
                            style=amap.get(cid, {}).get("art_style_cluster", ""),
                            agent=i * agents // max(len(concepts), 1) + 1))
    for i, (ref, m) in enumerate(matrix.items()):
        targets.append(dict(id=ref, kind="REF", title=m.get("mahabharata_application", "")[:120], ref=ref,
                            episode="", district="", style=m.get("art_style_cluster", ""),
                            agent=i * agents // max(len(matrix), 1) + 1))
    for t in targets:
        p = specs.get(t["id"])
        t["done"] = p is not None
        if p is not None:
            si = _spec_info(p)
            t.update(spec=_rel(repo, p), checklist=si["checklist"], visual_pass=si["visual"]["pass"],
                     visual_partial=si["visual"]["partial"], visual_fail=si["visual"]["fail"],
                     visual_pending=si["visual"]["pending"], target_cell=si["target_cell"])
            if si["title"]:
                t["spec_title"] = si["title"]
    per_agent = []
    for a in range(1, agents + 1):
        mine = [t for t in targets if t["agent"] == a]
        per_agent.append(dict(agent=a, con=sum(t["kind"] == "CON" for t in mine), ref=sum(t["kind"] == "REF" for t in mine),
                              done=sum(t["done"] for t in mine),
                              done_con=sum(t["done"] and t["kind"] == "CON" for t in mine),
                              done_ref=sum(t["done"] and t["kind"] == "REF" for t in mine),
                              helper=(root / f"specs/_agent{a}.py").exists(),
                              first=min((t["id"] for t in mine), default=""), last=max((t["id"] for t in mine), default="")))
    unknown_specs = sorted(set(specs) - {t["id"] for t in targets})
    done = [t for t in targets if t["done"]]
    vis = Counter()
    for t in done:
        for k in ("pass", "partial", "fail", "pending"):
            vis[k] += t.get("visual_" + k, 0)
    score_files = sorted(_rel(repo, p) for p in root.rglob("*") if p.is_file() and re.search(r"score", p.name, re.I))
    return dict(total=len(targets), con=sum(t["kind"] == "CON" for t in targets), ref=sum(t["kind"] == "REF" for t in targets),
                done=len(done), done_con=sum(t["kind"] == "CON" for t in done), done_ref=sum(t["kind"] == "REF" for t in done),
                agents=agents, per_agent=per_agent, targets=targets, unknown_specs=unknown_specs,
                visual=dict(vis), score_files=score_files, waves=snap.get("concept_rebuild", {}).get("waves", []),
                sources=["studio/tools/blender/concept_rebuild/targets.py (ast only)", "studio/refs/library/03_concepts.csv",
                         "studio/refs/library/07_deep_style_matrix.csv", "studio/tools/blender/concept_rebuild/specs/*.py (ast only)"])


# --------------------------------------------------------------------------------------------- 3. assets

SOURCE_FILES = [
    ("Megascans (Fab)", "megascans_picks.csv"), ("Megaplants (Fab)", "megaplants_picks.csv"),
    ("Sketchfab", "sketchfab_picks.csv"), ("Freesound", "freesound_picks.csv"), ("Poly Haven", "polyhaven_picks.csv"),
    ("ambientCG", "ambientcg_picks.csv"), ("Mixamo", "mixamo_clips.csv"), ("Quaternius", "quaternius_picks.csv"),
    ("Smithsonian 3D", "smithsonian_picks.csv"),
]


def _status_store_counts(repo: Path) -> dict:
    """docs/STATUS.md 'Asset catalogue' table -> {source: stored text}."""
    for t in _md_tables(_read(repo / "docs/STATUS.md")):
        if t["header"][:2] == ["Source", "Stored"]:
            return {_plain(r[0]): _plain(r[1]) for r in t["rows"] if len(r) >= 2}
    return {}


def collect_assets(repo: Path, snap: dict) -> dict:
    cat = repo / "studio/refs/asset-catalogue"
    credits = _read(cat / "CREDITS.md")
    sk_ids = set(re.findall(r"sketchfab\.com/(?:3d-)?models/(?:[^/\s|)]*-)?([0-9a-f]{32})", credits))
    fs_ids = set(re.findall(r"freesound\.org/people/[^/]+/sounds/(\d+)", credits))
    reg = _rows(cat / "master_register/master_register.csv")
    cols = ["id", "name", "kind", "category", "source", "licence", "qty", "parvas", "episodes", "worlds", "status", "credit"]
    rows = []
    for r in reg:
        lic = r.get("licence", "")
        credit = "n/a"
        if "CC-BY" in lic.upper().replace(" ", "-") or lic.upper().startswith("CC BY"):
            key = ""
            if r["source"] == "Sketchfab":
                m = re.search(r"([0-9a-f]{32})", r.get("location", "") + " " + r.get("page", ""))
                key = m.group(1) if m else ""
                credit = "yes" if key in sk_ids else "no"
            elif r["source"] == "Freesound":
                key = r["id"].split("-", 1)[-1]
                credit = "yes" if key in fs_ids else "no"
            else:
                credit = "yes" if r.get("name") and r["name"] in credits else "no"
        try:
            qty = int(r.get("qty") or 0)
        except ValueError:
            qty = 0
        rows.append([r.get("id", ""), r.get("name", ""), r.get("kind", ""), r.get("category", ""), r.get("source", ""),
                     lic, qty, r.get("parvas", ""), r.get("episodes", ""), r.get("worlds", ""), r.get("status", ""), credit])
    by_source = OrderedDict()
    for r in rows:
        s = by_source.setdefault(r[4], dict(source=r[4], rows=0, assets=0, ccby=0, credited=0, missing_credit=0,
                                            statuses=Counter(), licences=Counter()))
        s["rows"] += 1
        s["assets"] += r[6]
        s["statuses"][r[10]] += 1
        s["licences"][r[5]] += 1
        if r[11] != "n/a":
            s["ccby"] += 1
            s["credited"] += r[11] == "yes"
            s["missing_credit"] += r[11] == "no"
    for s in by_source.values():
        s["statuses"] = dict(sorted(s["statuses"].items()))
        s["licences"] = dict(sorted(s["licences"].items()))
    picks = []
    stored = _status_store_counts(repo)
    reported = snap.get("assets", {})
    for name, fn in SOURCE_FILES:
        p = cat / fn
        n = len(_rows(p))
        key = name.split(" (")[0]
        picks.append(dict(source=name, file=_rel(repo, p) if p.exists() else "", picks=n,
                          stored_doc=stored.get(key, ""), reported=reported.get(key, {})))
    extra = [dict(source="Epic Game Animation Sample (UE5 GASP)", file="", picks=0,
                  stored_doc=stored.get("Epic Game Animation Sample", ""), reported=reported.get("UE5 GASP", {}))]
    ms_dropped = len([ln for ln in _read(cat / "megascans_picks_dropped.txt").splitlines() if ln.strip()])
    credits_counts = {m.group(2).strip(): int(m.group(3)) for m in
                      re.finditer(r"^## (CC-BY [^\n]*?\(([^)]+)\)),\s*(\d+)", credits, re.M)}
    inv = []
    for t in _md_tables(_read(cat / "INVENTORY.md")):
        if t["header"][:2] == ["Folder", "Files"]:
            inv = [dict(folder=_plain(r[0]), files=_plain(r[1]), size=_plain(r[2]), what=_plain(r[3]) if len(r) > 3 else "")
                   for r in t["rows"]]
            break
    return dict(columns=cols, rows=rows, by_source=list(by_source.values()), picks=picks + extra,
                megascans=dict(picks=len(_rows(cat / "megascans_picks.csv")), dropped_lines=ms_dropped,
                               doc_done=stored.get("Megascans", ""), reported=reported.get("Megascans", {})),
                credits=dict(sketchfab_ids=len(sk_ids), freesound_ids=len(fs_ids), headings=credits_counts),
                bucket_inventory=inv, total_rows=len(rows), total_assets=sum(r[6] for r in rows),
                ccby_rows=sum(r[11] != "n/a" for r in rows), ccby_missing=sum(r[11] == "no" for r in rows),
                sources=["studio/refs/asset-catalogue/master_register/master_register.csv",
                         "studio/refs/asset-catalogue/*_picks.csv", "studio/refs/asset-catalogue/CREDITS.md",
                         "studio/refs/asset-catalogue/INVENTORY.md", "docs/STATUS.md"])


# --------------------------------------------------------------------------------------------- 4. blockers

LANES = ["Sai Laptop", "Naveen RTX 5090", "Claude Cloud CPU"]


def _lane(who: str, task: str, blocked: str) -> str:
    w, t = who.lower(), (task + " " + blocked).lower()
    if "naveen" in w or "5090" in t and not w.startswith("sai"):
        return "Naveen RTX 5090"
    if w.startswith("sai") or w == "sai":
        return "Sai Laptop"
    return "Claude Cloud CPU"


def collect_blockers(repo: Path, concepts: dict, qa: dict) -> dict:
    text = _read(repo / "docs/NEXT_TASKS.md")
    cards, gates = [], []
    for t in _md_tables(text):
        h = [x.lower() for x in t["header"]]
        if "who" in h and "blocked by" in h:
            ci = {k: h.index(k) for k in ("#", "task", "who", "blocked by") if k in h}
            for r in t["rows"]:
                num = _plain(r[ci["#"]]) if "#" in ci else ""
                task, who, blk = (_plain(r[ci[k]]) if ci.get(k, 99) < len(r) else "" for k in ("task", "who", "blocked by"))
                done = bool(re.search(r"\(done\b", blk, re.I))
                refs, ext = [], []
                if not done:
                    low = blk.lower()
                    core = re.sub(r"the \d+ filmed moves|5090 online", " ", low)
                    refs = re.findall(r"(?<![\w.])(\d+[a-z]?)(?![\w.])", core)
                    if "filmed moves" in low:
                        refs.append("moves")
                    if "5090 online" in low:
                        refs.append("8")
                    rest = re.sub(r"(?<![\w.])\d+[a-z]?(?![\w.])|[,;—-]", " ", core).strip()
                    if rest:
                        ext.append(re.sub(r"\s+", " ", _plain(blk) if not refs else rest).strip())
                cards.append(dict(id=num, title=task, who=who, blocked_by_text=blk, blocked_by=refs, external=ext,
                                  section=t["heading"], lane=_lane(who, task, blk), done=done, kind="task",
                                  source="docs/NEXT_TASKS.md"))
    for m in re.finditer(r"^- \[( |x)\] (.+)$", text, re.M):
        label = _plain(m.group(2))
        tm = re.search(r"task (\d+)", label)
        gates.append(dict(label=label, done=m.group(1) == "x", task=tm.group(1) if tm else ("moves" if "film" in label.lower() else "")))
    # extra cards from repo facts
    moves = re.findall(r"^\| (\d+) \| ([^|]+) \| ([^|]+) \|", text.split("## sai's task now", 1)[-1].split("##", 1)[0], re.M)
    moves_gate = next((g for g in gates if g["task"] == "moves"), None)
    cards.append(dict(id="moves", title=f"Film the {len(moves) or 10} battle moves (two phones, 60 fps, ChArUco calibration)",
                      who="sai", blocked_by_text="—", blocked_by=[], external=[], section="sai's task now",
                      lane="Sai Laptop", done=bool(moves_gate and moves_gate["done"]), kind="task",
                      detail="; ".join(f"{n}. {_plain(mv)}" for n, mv, _ in moves), source="docs/NEXT_TASKS.md"))
    bg = re.search(r"^## Ongoing, in the background\s*\n(.*?)(?=^## )", text, re.M | re.S)
    for i, ln in enumerate(re.findall(r"^- (.+)$", bg.group(1) if bg else "", re.M)):
        txt = _plain(ln)
        lane = "Sai Laptop" if "megascans" in txt.lower() or "sai's pc" in txt.lower() else "Claude Cloud CPU"
        cards.append(dict(id=f"bg{i + 1}", title=txt, who="background", blocked_by_text="—", blocked_by=[], external=[],
                          section="Ongoing, in the background", lane=lane, done=False, kind="ongoing", source="docs/NEXT_TASKS.md"))
    for a in concepts.get("per_agent", []):
        left = a["con"] + a["ref"] - a["done"]
        cards.append(dict(id=f"cr{a['agent']}", title=f"Concept rebuild agent {a['agent']}: {left} targets left "
                                                      f"({a['done']}/{a['con'] + a['ref']} specs, {a['first']}..{a['last']})",
                          who="Claude builder agent", blocked_by_text="—", blocked_by=[], external=[],
                          section="Concept rebuild waves", lane="Claude Cloud CPU", done=left == 0, kind="wave",
                          source="studio/tools/blender/concept_rebuild/specs/"))
    if qa.get("present"):
        for s in qa["suites"]:
            cards.append(dict(id=f"qa-{s['suite']}", title=f"QA {s['suite']}: fix {s['fail']} failing checks",
                              who="Claude", blocked_by_text="—", blocked_by=[], external=[], section="QA",
                              lane="Claude Cloud CPU", done=s["fail"] == 0, kind="qa", source="tools/studio_hub/qa_results.json"))
    else:
        cards.append(dict(id="qa", title="Run the studio_hub QA suites and regenerate the dashboard",
                          who="Claude", blocked_by_text="—", blocked_by=[], external=[], section="QA",
                          lane="Claude Cloud CPU", done=False, kind="qa", source="tools/studio_hub/qa_common.py"))
    by_id = {c["id"]: c for c in cards}
    for c in cards:  # "6" means every 6x task (6a, 6b) when there is no plain 6
        refs = []
        for b in c["blocked_by"]:
            refs += [b] if b in by_id else sorted(i for i in by_id if re.fullmatch(re.escape(b) + r"[a-z]", i)) or [b]
        c["blocked_by"] = list(dict.fromkeys(refs))
    gate_open = {g["task"] for g in gates if not g["done"] and g["task"]}
    for c in cards:
        open_blockers = [b for b in c["blocked_by"] if b in by_id and not by_id[b]["done"]]
        c["open_blockers"] = open_blockers
        c["gate"] = c["id"] in gate_open
        c["blocks"] = sorted({d["id"] for d in cards if c["id"] in d["blocked_by"]}, key=lambda x: (len(x), x))
        c["state"] = "done" if c["done"] else ("blocked" if open_blockers or c["external"] else "ready")
    lanes = []
    for ln in LANES:
        mine = [c for c in cards if c["lane"] == ln]
        lanes.append(dict(lane=ln, cards=[c["id"] for c in mine], open=sum(not c["done"] for c in mine),
                          blocked=sum(c["state"] == "blocked" for c in mine)))
    decisions = []
    for t in _md_tables(text):
        if t["header"][:2] == ["#", "Decision"]:
            decisions = [dict(id=_plain(r[0]), decision=_plain(r[1]), meaning=_plain(r[2]) if len(r) > 2 else "") for r in t["rows"]]
    snap_m = re.search(r"Snapshot as of ([^.(]+)", text)
    return dict(lanes=lanes, cards=cards, gates=gates, decisions=decisions,
                snapshot=snap_m.group(1).strip() if snap_m else "",
                open=sum(not c["done"] for c in cards), blocked=sum(c["state"] == "blocked" for c in cards),
                sources=["docs/NEXT_TASKS.md", "studio/tools/blender/concept_rebuild/specs/", "tools/studio_hub/qa_results.json"])


# --------------------------------------------------------------------------------------------- 5. QA


PATCH_MAX = 6000      # characters of one suggested patch embedded in the page (longer ones are cut, with a note)
DETAIL_MAX = 600


def _qa_raw(repo: Path) -> list | None:
    data = _json(repo / "tools/studio_hub/qa_results.json", None)
    return [x for x in data if isinstance(x, dict)] if isinstance(data, list) else None


def _suite_titles(repo: Path) -> dict:
    """{SUITE: {title, module}} from every tools/studio_hub/qa_*.py, read with ast (a new suite shows up by itself)."""
    out = {}
    for p in sorted((repo / "tools/studio_hub").glob("qa_*.py")):
        try:
            tree = ast.parse(_read(p))
        except SyntaxError:
            continue
        vals = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                for t in node.targets:
                    if getattr(t, "id", "") in ("SUITE", "TITLE"):
                        vals[t.id] = node.value.value
        if vals.get("SUITE"):
            out[vals["SUITE"]] = dict(title=vals.get("TITLE", ""), module=_rel(repo, p))
    return out


QA_ORDER = ("fail", "warn", "skip", "pass")


def collect_qa(repo: Path) -> dict:
    p = repo / "tools/studio_hub/qa_results.json"
    data = _qa_raw(repo)
    if data is None:
        return dict(present=False, file="tools/studio_hub/qa_results.json", suites=[], rows=[], total=0, patches={},
                    statuses=[], error="" if not p.exists() else "qa_results.json is not a JSON list")
    titles = _suite_titles(repo)
    suites: dict = OrderedDict()
    rows, patches = [], {}
    for d in sorted(data, key=lambda x: (str(x.get("suite", "")), str(x.get("id", "")))):
        s = str(d.get("suite", "?"))
        st = str(d.get("status", "?")).lower()
        c = suites.setdefault(s, dict(suite=s, pass_=0, fail=0, warn=0, skip=0, other=0, total=0,
                                      title=titles.get(s, {}).get("title", ""), module=titles.get(s, {}).get("module", "")))
        k = {"pass": "pass_", "fail": "fail", "warn": "warn", "skip": "skip"}.get(st, "other")
        c[k] += 1
        c["total"] += 1
        cid = str(d.get("id", ""))
        patch = str(d.get("patch") or "")
        if patch and st != "pass":  # the page shows the suggested fix of every check that does not pass
            patches[cid] = patch if len(patch) <= PATCH_MAX else (
                patch[:PATCH_MAX] + f"\n... (cut at {PATCH_MAX} characters; the full patch is in qa_results.json)")
        rows.append([s, cid, str(d.get("target", "")), str(d.get("name", "")), st,
                     str(d.get("detail", ""))[:DETAIL_MAX], "yes" if patch else ""])
    out = [dict(v, **{"pass": v.pop("pass_")}) for v in suites.values()]
    statuses = sorted({r[4] for r in rows}, key=lambda x: (QA_ORDER.index(x) if x in QA_ORDER else 9, x))
    return dict(present=True, file="tools/studio_hub/qa_results.json", suites=out, statuses=statuses,
                columns=["suite", "id", "target", "name", "status", "detail", "patch"], rows=rows, total=len(rows),
                patches=patches, fail=sum(s["fail"] for s in out), warn=sum(s["warn"] for s in out),
                passed=sum(s["pass"] for s in out), skip=sum(s["skip"] for s in out))


# --------------------------------------------------------------------------------------------- 6. teaser shots + moves

TEASER_DIR = "studio/episodes/ep01_arjuna_vs_karna"
MOVES_DIR = "studio/tools/moves_automation"
MOVE_KEYS = ("id", "folder", "name", "description", "shots", "heroes", "expected_s")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "tests", ".pytest_cache"}


def _moves_from_map(src: str) -> list:
    """MOVES = [dict(id=..., folder=..., shots=[...]), ...] from moves_map.py via ast; nothing is imported or run."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MOVES" for t in node.targets)):
            continue
        if not isinstance(node.value, (ast.List, ast.Tuple)):
            continue
        for e in node.value.elts:
            if isinstance(e, ast.Call):
                pairs = [(k.arg, k.value) for k in e.keywords]
            elif isinstance(e, ast.Dict):
                pairs = [(getattr(k, "value", None), v) for k, v in zip(e.keys, e.values)]
            else:
                continue
            m = {}
            for k, v in pairs:
                if k in MOVE_KEYS:
                    try:
                        m[k] = ast.literal_eval(v)
                    except (ValueError, TypeError, SyntaxError):
                        pass
                elif k == "checks" and isinstance(v, (ast.List, ast.Tuple)):
                    m["checks"] = len(v.elts)
            if m.get("id"):
                m["id"] = str(m["id"])
                m["folder"] = str(m.get("folder", ""))
                m["shots"] = [str(s) for s in m.get("shots", [])]
                m["heroes"] = [str(s) for s in m.get("heroes", [])]
                m["expected_s"] = [float(x) for x in m.get("expected_s", []) if isinstance(x, (int, float))]
                m.setdefault("checks", 0)
                out.append(m)
    return out


def _capture_hits(repo: Path, moves: list) -> dict:
    """{move id: [repo paths]}: capture folders (moveNN*/) and reports (reports/ or captured/<folder>.json) in the repo."""
    hits: dict = {m["id"]: [] for m in moves}
    stack = [repo]
    while stack:
        d = stack.pop()
        try:
            kids = sorted(d.iterdir())
        except OSError:
            continue
        for p in kids:
            if p.name in SKIP_DIRS or p.is_symlink():
                continue
            low = p.name.lower()
            isdir = p.is_dir()
            for m in moves:
                if isdir and low.startswith(m["id"]):
                    hits[m["id"]].append(_rel(repo, p) + "/")
                elif not isdir and p.suffix == ".json" and p.parent.name in ("reports", "captured") and p.stem == m["folder"]:
                    hits[m["id"]].append(_rel(repo, p))
            if isdir:
                stack.append(p)
    return {k: sorted(v) for k, v in hits.items()}


def _queue_state(job: dict) -> str:
    st = str(job.get("state") or job.get("status") or "").lower()
    if st:
        return st
    return "blocked" if job.get("blocked_reason") else "ready"


def collect_teaser(repo: Path, qa_raw) -> dict:
    """The 22 teaser shots and what each one waits on: a captured move, its render-queue job, its QA checks."""
    sj = repo / TEASER_DIR / "shots.json"
    shots_doc = _json(sj, None)
    mm = repo / MOVES_DIR / "moves_map.py"
    rq = repo / MOVES_DIR / "render_queue.json"
    ck = repo / MOVES_DIR / "CHARUCO_CHECKLIST.md"
    moves = _moves_from_map(_read(mm))
    hits = _capture_hits(repo, moves) if moves else {}
    for m in moves:
        m["capture_paths"] = hits.get(m["id"], [])
        m["capture"] = ("report" if any(p.endswith(".json") for p in m["capture_paths"]) else
                        "folder" if m["capture_paths"] else "not filmed")
    queue = _json(rq, None)
    queue = queue if isinstance(queue, dict) else {}
    job_rows = []
    for j in queue.get("jobs", []) if isinstance(queue.get("jobs"), list) else []:
        if not isinstance(j, dict):
            continue
        job_rows.append(dict(id=str(j.get("id", "")), shot=str(j.get("shot", "")), kind=str(j.get("kind", "")),
                             route=str(j.get("route", "")), state=_queue_state(j),
                             blocked_reason=str(j.get("blocked_reason", "") or ""),
                             depends_on=[str(x) for x in j.get("depends_on", []) or []], benchmark=bool(j.get("benchmark")),
                             priority=j.get("priority", 0) if isinstance(j.get("priority", 0), (int, float)) else 0,
                             frames=j.get("frames", 0) if isinstance(j.get("frames", 0), (int, float)) else 0,
                             notes=str(j.get("notes", "") or "")[:400], script=str(j.get("script", "") or ""),
                             model=str(j.get("model", "") or "")))
    if isinstance(shots_doc, dict):
        shots_list, acts = shots_doc.get("shots", []), shots_doc.get("acts", [])
    else:
        shots_list, acts = (shots_doc if isinstance(shots_doc, list) else []), []
    acts = [a for a in acts if isinstance(a, dict)]

    def act_of(sid: str) -> str:
        for a in acts:
            if str(a.get("from", "")) <= sid <= str(a.get("to", "")):
                return str(a.get("name", ""))
        return ""

    qa_rows = [d for d in (qa_raw or []) if "archive/" not in (str(d.get("id", "")) + " " + str(d.get("target", "")))]
    other_ep = re.compile(r"(?<![A-Za-z0-9])s\d+e\d\d", re.I)
    moves_by_id = {m["id"]: m for m in moves}
    moves_by_shot: dict = {}
    for m in moves:
        for s in m["shots"]:
            moves_by_shot.setdefault(s, []).append(m["id"])
    shots = []
    for s in shots_list:
        if not isinstance(s, dict) or not s.get("id"):
            continue
        sid = str(s["id"])
        rx = re.compile(r"(?<![A-Za-z0-9])" + re.escape(sid) + r"(?![0-9])")
        mine = []
        for d in qa_rows:
            text = str(d.get("id", "")) + " " + str(d.get("target", ""))
            if rx.search(text) and ("ep01_arjuna_vs_karna" in text or not other_ep.search(text)):
                mine.append(d)
        qc = Counter(str(d.get("status", "")).lower() for d in mine)
        qa_fail = sorted(str(d.get("id", "")) for d in mine if str(d.get("status", "")).lower() == "fail")
        qa_warn = sorted(str(d.get("id", "")) for d in mine if str(d.get("status", "")).lower() == "warn")
        sjobs = [j for j in job_rows if j["shot"] == sid]
        main = next((j for j in sjobs if not j["benchmark"]), sjobs[0] if sjobs else None)
        need = moves_by_shot.get(sid, [])
        missing = [mid for mid in need if moves_by_id[mid]["capture"] == "not filmed"]
        blockers, waits = [], []
        job_ok = bool(main) and main["state"] != "blocked"
        if missing and not job_ok:
            blockers.append("needs filmed " + ", ".join(missing))
        elif missing:  # the job renders today (e.g. a hand-keyed proof); the filmed move replaces it later
            waits.append("renders now; filmed " + ", ".join(missing) + " replaces the proof animation later")
        if main and main["state"] == "blocked":
            blockers.append("render queue: " + (main["blocked_reason"] or "blocked"))
        elif main is None and job_rows:
            blockers.append("no render-queue job")
        if qa_fail:
            blockers.append(f"{len(qa_fail)} failing QA check" + ("" if len(qa_fail) == 1 else "s"))
        state = "blocked" if blockers else ("done" if main and main["state"] in ("done", "rendered") else "ready")
        dur = s.get("dur", 0)
        shots.append(dict(id=sid, act=act_of(sid), dur=dur if isinstance(dur, (int, float)) else 0,
                          grade=str(s.get("grade", "") or ""), route=str(s.get("route", "") or "unset").lower(),
                          chars=[str(c) for c in s.get("chars", []) or []], beat=str(s.get("beat", "") or ""),
                          action=str(s.get("action", "") or "")[:300], camera=str(s.get("camera", "") or "")[:200],
                          moves=need, moves_missing=missing, job=main["id"] if main else "",
                          job_state=main["state"] if main else "none", job_kind=main["kind"] if main else "",
                          job_reason=main["blocked_reason"] if main else "", jobs=[j["id"] for j in sjobs],
                          qa_total=len(mine), qa_pass=qc.get("pass", 0), qa_fail=len(qa_fail), qa_warn=len(qa_warn),
                          qa_skip=qc.get("skip", 0), qa_fail_ids=qa_fail, qa_warn_ids=qa_warn,
                          blockers=blockers, waits=waits, state=state))
    for m in moves:
        m["shot_states"] = {s["id"]: s["state"] for s in shots if s["id"] in m["shots"]}
    text = _read(ck)
    checklist = dict(path=MOVES_DIR + "/CHARUCO_CHECKLIST.md" if ck.exists() else "",
                     boxes=len(re.findall(r"^\s*- \[[ xX]\]", text, re.M)),
                     ticked=len(re.findall(r"^\s*- \[[xX]\]", text, re.M)),
                     sections=[_plain(h) for h in re.findall(r"^## (.+)$", text, re.M)])
    inputs = ((TEASER_DIR + "/shots.json", sj.exists()), (MOVES_DIR + "/moves_map.py", mm.exists()),
              (MOVES_DIR + "/render_queue.json", rq.exists()), ("tools/studio_hub/qa_results.json", qa_raw is not None),
              (MOVES_DIR + "/CHARUCO_CHECKLIST.md", ck.exists()))
    title = str(shots_doc.get("title", "")) if isinstance(shots_doc, dict) else ""
    return dict(present=bool(shots), title=title, shots=shots,
                acts=[dict(name=str(a.get("name", "")), first=str(a.get("from", "")), last=str(a.get("to", ""))) for a in acts],
                moves=moves, jobs=job_rows, queue_counts=dict(sorted(Counter(j["state"] for j in job_rows).items())),
                queue_engine=str(queue.get("engine", "")), checklist=checklist,
                missing_inputs=[p for p, ok in inputs if not ok],
                totals=dict(shots=len(shots), blocked=sum(s["state"] == "blocked" for s in shots),
                            ready=sum(s["state"] == "ready" for s in shots), done=sum(s["state"] == "done" for s in shots),
                            route_3d=sum(s["route"] == "3d" for s in shots), route_ai=sum(s["route"] == "ai" for s in shots),
                            need_moves=sum(bool(s["moves"]) for s in shots),
                            waiting_moves=sum(bool(s["moves_missing"]) for s in shots),
                            qa_fail=sum(s["qa_fail"] for s in shots), moves=len(moves),
                            moves_captured=sum(m["capture"] != "not filmed" for m in moves),
                            runtime_s=sum(s["dur"] for s in shots)),
                sources=[TEASER_DIR + "/shots.json", MOVES_DIR + "/moves_map.py (ast only)", MOVES_DIR + "/render_queue.json",
                         MOVES_DIR + "/CHARUCO_CHECKLIST.md", "tools/studio_hub/qa_results.json"])


# --------------------------------------------------------------------------------------------- 7. parva timeline


def collect_timeline(story: dict) -> dict:
    """18 equal-width parva bands; an episode spans its first to last chapter (as a fraction of each parva)."""
    parvas = story.get("parvas", [])
    pos = {p["id"]: i for i, p in enumerate(parvas)}
    size = {p["id"]: max(1, int(p.get("chapters") or 0)) for p in parvas}

    def x(ch: str) -> float:
        b, n = ch[:3], int(ch[4:])
        return pos[b] + (min(n, size[b]) - 1) / size[b]

    items = []
    for e in story.get("episodes", []):
        chs = sorted(c for c in e.get("chapters", []) if c[:3] in pos and c[4:].isdigit())
        if chs:
            x0 = min(x(c) for c in chs)
            x1 = max(x(c) + 1 / size[c[:3]] for c in chs)
        else:
            ps = [pos[p] for p in e.get("parvas", []) if p in pos]
            if not ps:
                continue
            x0, x1 = min(ps) + 0.15, max(ps) + 0.85
        items.append(dict(key=e["key"], code=e["code"], title=e["title"], state=e["state"], kind=e["kind"],
                          season=e["season"], x0=round(x0, 4), x1=round(max(x1, x0 + 0.08), 4), parvas=e.get("parvas", [])))
    return dict(parvas=[dict(id=p["id"], number=p["number"], name=p["name"], chapters=p["chapters"],
                             episodes=len(p["episodes"])) for p in parvas],
                items=items, seasons=sorted({i["season"] for i in items}))


# --------------------------------------------------------------------------------------------- all


def _link_tasks(story: dict, blockers: dict) -> None:
    """Attach NEXT_TASKS cards to the episode they serve (by section heading or task text)."""
    for e in story["episodes"]:
        keys = {"teaser": ("teaser",), "pilot": ("pilot", "first conch")}.get(e["key"], (e["code"].lower(),))
        mine = [c for c in blockers["cards"] if c["kind"] == "task" and c["id"] != "moves"
                and any(k in (c["section"] + " " + c["title"]).lower() for k in keys)]
        if e["key"] == "teaser":
            mine += [c for c in blockers["cards"] if c["id"] == "moves"]
        e["tasks"] = [c["id"] for c in mine]
        e["tasks_open"] = sum(not c["done"] for c in mine)
        e["tasks_blocked"] = sum(c["state"] == "blocked" for c in mine)
        e["gates_open"] = sum(1 for c in mine if c["gate"] and not c["done"])
        if e["tasks_open"] and e["state"] == "canon locked":
            e["state_detail"] = f"{e['tasks_open']} open tasks, {e['gates_open']} waiting on sai"
        else:
            e["state_detail"] = ""


def collect(repo: Path) -> dict:
    repo = Path(repo).resolve()
    snap = _json(repo / "tools/studio_hub/data/progress_snapshot.json", {}) or {}
    prs = _json(repo / "tools/studio_hub/data/pr_snapshot.json", {}) or {}
    story = collect_story(repo)
    concepts = collect_concepts(repo, snap)
    assets = collect_assets(repo, snap)
    qa = collect_qa(repo)
    blockers = collect_blockers(repo, concepts, qa)
    _link_tasks(story, blockers)
    teaser = collect_teaser(repo, _qa_raw(repo))
    timeline = collect_timeline(story)
    return dict(story=story, concepts=concepts, assets=assets, blockers=blockers, qa=qa, prs=prs, teaser=teaser,
                timeline=timeline, snapshot_notes=snap.get("notes", []))
