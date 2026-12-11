"""QA validator (e): reference-library CSV integrity (studio/refs/library/).

Read-only and deterministic. Exposes SUITE, TITLE and run(repo) -> list[Check].

Files and conventions learned from the library (Dec 2026):

  01_references.csv            reference_id  REF-0001   one row per saved reel
  02_analysis_cards.csv        reference_id  REF-0001   one analysis card per ANALYSED reference
  03_concepts.csv              concept_id    CON-0001   source_reference_ids lists REF-xxxx
  04_shots.csv                 shot_id       EP01_TEASER_A01 / S1E01_SC01_S01 (episode, then the shots.json id)
  05_assets.csv                asset_id      AST-0001
  06_tag_dictionary.csv        (tag_group, tag) pairs; groups name enum columns of 01/02 in lower case
  07_deep_style_matrix.csv     reference_id  REF-0001   (+ shortcode, the Instagram code of the reel)
  08_concept_to_real_asset_map concept_id    CON-0001   mirrors 03 (title, episode, refs)
  09_ue5_concept_frames_index  concept_id    CON-0001   mirrors 03; frame_file = <concept_id>.png
  fab_matrix.csv               name + Fab listing url
  triage_*.csv                 grid_index (int) + shortcode; triage_new_score3.csv re-lists score-3 rows
  REF-xxxx_analysis.md         long-form card for a reference that has a row in 01 and 02

Each rule gives one Check per file. Broken references give one FAIL each; more than MAX_ITEMS
identical issues are folded into one Check with a sample. Asset paths in 05/08 are the d_assets
suite's job and are not repeated here.
"""
from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

try:
    from .qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel
except ImportError:  # pragma: no cover
    from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel

SUITE = "e_library"
TITLE = "reference library CSVs: ids, widths, cross-references, tags"

LIB = "studio/refs/library"
MAX_ITEMS = 50
SAMPLE = 8

# file stem prefix -> (id column, id regex). 04 shot ids: episode token(s), then the shots.json id.
ID_RULES = {
    "01_": ("reference_id", r"REF-\d{4}"),
    "02_": ("reference_id", r"REF-\d{4}"),
    "03_": ("concept_id", r"CON-\d{4}"),
    "04_": ("shot_id", r"[A-Z0-9]+(?:_[A-Z0-9]+)*_[A-Z]\d{2}"),
    "05_": ("asset_id", r"AST-\d{4}"),
    "07_": ("reference_id", r"REF-\d{4}"),
    "08_": ("concept_id", r"CON-\d{4}"),
    "09_": ("concept_id", r"CON-\d{4}"),
}
ENUM_TOKEN = re.compile(r"^[A-Z][A-Z0-9_]*$")
REF_RE = re.compile(r"REF-\d{4}")
CON_RE = re.compile(r"CON-\d{4}")
AST_RE = re.compile(r"AST-\d{4}")
SHORTCODE_RE = re.compile(r"instagram\.com/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)")
FAB_URL = re.compile(r"^https://www\.fab\.com/listings/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
ANALYSED = {"ANALYSED", "APPROVED"}


def _cid(*parts: str) -> str:
    return "/".join([SUITE, *parts])


def _sample(items) -> str:
    items = list(items)
    s = ", ".join(str(x) for x in items[:SAMPLE])
    return s + (f" ... (+{len(items) - SAMPLE} more)" if len(items) > SAMPLE else "")


class Table:
    """A parsed CSV: header, dict rows (with csv line numbers), and width problems."""

    def __init__(self, repo: Path, path: Path):
        self.path = path
        self.rel = rel(repo, path)
        self.name = path.name
        self.error = ""
        self.header: list[str] = []
        self.rows: list[dict] = []
        self.lines: list[int] = []
        self.bad_width: list[tuple[int, int]] = []
        self.blank: list[int] = []
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as e:
            self.error = f"cannot read: {type(e).__name__}: {e}"
            return
        try:
            reader = csv.reader(io.StringIO(text, newline=""))
            raw = list(reader)
        except csv.Error as e:
            self.error = f"csv parse error: {e}"
            return
        if not raw:
            self.error = "empty file"
            return
        self.header = [h.strip() for h in raw[0]]
        # line numbers: csv.reader does not expose them per row after list(); recount with line_num.
        reader = csv.reader(io.StringIO(text, newline=""))
        next(reader, None)
        for row in reader:
            ln = reader.line_num
            if not any(c.strip() for c in row):
                self.blank.append(ln)
                continue
            if len(row) != len(self.header):
                self.bad_width.append((ln, len(row)))
            d = {h: (row[i].strip() if i < len(row) else "") for i, h in enumerate(self.header)}
            self.rows.append(d)
            self.lines.append(ln)

    def col(self, c: str) -> list[str]:
        return [r.get(c, "") for r in self.rows]


def _emit(checks: list, cid: str, target: str, name: str, issues: list[tuple[str, str]], ok_detail: str,
          status: str = FAIL, patch: str = "") -> None:
    """issues: (key, detail). None -> PASS; <= MAX_ITEMS -> one check each; more -> one folded check."""
    if not issues:
        checks.append(Check(SUITE, cid, target, name, PASS, ok_detail))
        return
    if len(issues) <= MAX_ITEMS:
        seen = Counter()
        for key, detail in issues:
            seen[key] += 1
            k = key if seen[key] == 1 else f"{key}#{seen[key]}"
            checks.append(Check(SUITE, f"{cid}/{k}", target + f"#{key}", name, status, detail))
        return
    checks.append(Check(SUITE, cid, target, name, status,
                        f"{len(issues)} issues (folded): " + _sample(f"{k}: {d}" for k, d in issues), patch))


def _load(repo: Path) -> dict[str, Table]:
    lib = repo / LIB
    if not lib.is_dir():
        return {}
    out = {}
    for p in sorted(lib.glob("*.csv")):
        out[p.name] = Table(repo, p)
    return out


def _find(tables: dict, prefix: str):
    for name in sorted(tables):
        if name.startswith(prefix) and not tables[name].error:
            return tables[name]
    return None


# ------------------------------------------------------------------------------------------ per-file rules

def check_file_shape(t: Table, checks: list) -> None:
    base = _cid("file", t.name)
    if t.error:
        checks.append(Check(SUITE, base + "/parse", t.rel, "CSV parses with a header row", FAIL, t.error))
        return
    dup_h = sorted(h for h, n in Counter(t.header).items() if n > 1)
    empty_h = [i for i, h in enumerate(t.header) if not h]
    if dup_h or empty_h:
        checks.append(Check(SUITE, base + "/header", t.rel, "header names unique and non-empty", FAIL,
                            (f"duplicate header(s): {', '.join(dup_h)}. " if dup_h else "")
                            + (f"empty header at column(s) {empty_h}" if empty_h else "")))
    else:
        checks.append(Check(SUITE, base + "/header", t.rel, "header names unique and non-empty", PASS,
                            f"{len(t.header)} columns"))
    if t.bad_width:
        checks.append(Check(SUITE, base + "/widths", t.rel, "every row has as many cells as the header", FAIL,
                            f"{len(t.bad_width)} row(s) differ from {len(t.header)} columns: "
                            + _sample(f"line {ln} has {n}" for ln, n in t.bad_width)))
    else:
        checks.append(Check(SUITE, base + "/widths", t.rel, "every row has as many cells as the header", PASS,
                            f"{len(t.rows)} rows x {len(t.header)} columns"))
    if t.blank:
        checks.append(Check(SUITE, base + "/blank_rows", t.rel, "no blank rows", WARN,
                            f"blank line(s): {_sample(t.blank)}"))


def check_ids(t: Table, checks: list) -> None:
    if t.error:
        return
    base = _cid("file", t.name)
    rule = next((v for k, v in ID_RULES.items() if t.name.startswith(k)), None)
    if t.name.startswith("06_"):
        keys = [f"{r.get('tag_group', '')}:{r.get('tag', '')}" for r in t.rows]
        col, rx = "tag_group+tag", re.compile(r"[A-Z][A-Z0-9_]*:[A-Z][A-Z0-9_]*")
    elif t.name.startswith("triage_"):
        keys, col, rx = t.col("grid_index"), "grid_index", re.compile(r"\d+")
    elif t.name == "fab_matrix.csv":
        keys, col, rx = t.col("url"), "url", FAB_URL
    elif rule:
        col, pat = rule
        keys, rx = t.col(col), re.compile(pat)
    else:
        checks.append(Check(SUITE, base + "/id", t.rel, "id column unique and well-formed", SKIP,
                            "no id convention known for this file"))
        return
    if col not in ("tag_group+tag",) and col not in t.header:
        checks.append(Check(SUITE, base + "/id", t.rel, f"id column '{col}' present", FAIL,
                            f"header has no '{col}' column: {', '.join(t.header[:6])}"))
        return
    bad = [(k or "(empty)", ln) for k, ln in zip(keys, t.lines) if not rx.fullmatch(k)]
    dups = sorted(k for k, n in Counter(keys).items() if n > 1 and k)
    name = f"'{col}' unique and well-formed ({rx.pattern})"
    if bad or dups:
        det = []
        if bad:
            det.append(f"{len(bad)} malformed: " + _sample(f"{k} (line {ln})" for k, ln in bad))
        if dups:
            det.append(f"{len(dups)} duplicated: " + _sample(dups))
        checks.append(Check(SUITE, base + "/id", t.rel, name, FAIL, ". ".join(det)))
    else:
        checks.append(Check(SUITE, base + "/id", t.rel, name, PASS, f"{len(keys)} ids, all unique"))
    # the 'name' column of fab_matrix should be unique too (a listing entered twice)
    if t.name == "fab_matrix.csv" and "name" in t.header:
        dn = sorted(k for k, n in Counter(t.col("name")).items() if n > 1)
        checks.append(Check(SUITE, base + "/name", t.rel, "listing names unique", FAIL if dn else PASS,
                            ("duplicated: " + _sample(dn)) if dn else f"{len(t.rows)} names"))
    if t.name == "fab_matrix.csv" and "fit" in t.header:
        badfit = [(r.get("name", "?"), r.get("fit", "")) for r in t.rows if not re.fullmatch(r"[1-5]", r.get("fit", ""))]
        _emit(checks, base + "/fit", t.rel, "fit is a 1-5 score",
              [(n, f"fit {v!r}") for n, v in badfit], f"{len(t.rows)} rows score 1-5")


# ------------------------------------------------------------------------------------------ tag dictionary

def check_tags(tables: dict, checks: list) -> None:
    d = _find(tables, "06_")
    if d is None:
        checks.append(Check(SUITE, _cid("tags"), f"{LIB}/06_tag_dictionary.csv", "tag dictionary present", SKIP,
                            "06_tag_dictionary.csv missing or unreadable; tag checks not run"))
        return
    groups = defaultdict(set)
    for r in d.rows:
        groups[r.get("tag_group", "").strip()].add(r.get("tag", "").strip())
    for name in sorted(tables):
        t = tables[name]
        if t.error or name.startswith("06_"):
            continue
        for g in sorted(groups):
            col = g.lower()
            if col not in t.header:
                continue
            vals = [(v, ln) for v, ln in zip(t.col(col), t.lines)]
            filled = [v for v, _ in vals if v]
            cid = _cid("tags", name, col)
            if not filled:
                continue
            tokens = sum(1 for v in filled if ENUM_TOKEN.match(v))
            if tokens < 0.8 * len(filled):
                checks.append(Check(SUITE, cid, t.rel, f"'{col}' values are {g} tags", SKIP,
                                    f"column is free text here ({tokens}/{len(filled)} values look like tags), "
                                    "so the dictionary does not apply"))
                continue
            unknown = Counter(v for v in filled if v not in groups[g])
            if unknown:
                lines = defaultdict(list)
                for v, ln in vals:
                    if v in unknown:
                        lines[v].append(ln)
                checks.append(Check(
                    SUITE, cid, t.rel, f"'{col}' values are {g} tags in 06_tag_dictionary.csv", FAIL,
                    f"{sum(unknown.values())} row(s) use {len(unknown)} value(s) not in the dictionary: "
                    + ", ".join(f"{v} x{n} (lines {_sample(lines[v])})" for v, n in sorted(unknown.items()))
                    + f". Known {g}: {', '.join(sorted(groups[g]))}",
                    "\n".join(f'{g},{v},"<meaning: add if {v} is a real {g.lower()}, else retag the rows>"'
                              for v in sorted(unknown))))
            else:
                checks.append(Check(SUITE, cid, t.rel, f"'{col}' values are {g} tags in 06_tag_dictionary.csv",
                                    PASS, f"{len(filled)} values, {len(set(filled))} distinct, all known"))
    # triage 'tag' column has no dictionary group: say so rather than fail it.
    trig = [t for n, t in sorted(tables.items()) if n.startswith("triage_") and not t.error and "tag" in t.header]
    if trig and "TRIAGE_TAG" not in groups and "TAG" not in groups:
        vals = Counter(v for t in trig for v in t.col("tag") if v)
        checks.append(Check(SUITE, _cid("tags", "triage", "tag"), f"{LIB}/triage_*.csv",
                            "triage tags are in the dictionary", SKIP,
                            "06_tag_dictionary.csv has no group for triage tags; values seen: "
                            + ", ".join(f"{k} x{n}" for k, n in sorted(vals.items()))))


# ------------------------------------------------------------------------------------------ cross-references

def _ids(t, col):
    return set(t.col(col)) if t is not None and col in t.header else None


def check_crossrefs(repo: Path, tables: dict, checks: list) -> None:
    t01, t02, t03 = _find(tables, "01_"), _find(tables, "02_"), _find(tables, "03_")
    t04, t05, t07 = _find(tables, "04_"), _find(tables, "05_"), _find(tables, "07_")
    t08, t09 = _find(tables, "08_"), _find(tables, "09_")
    refs = _ids(t01, "reference_id")
    cons = _ids(t03, "concept_id")
    assets = _ids(t05, "asset_id")

    def need(cid, target, name, *deps):
        if any(d is None for d in deps):
            checks.append(Check(SUITE, cid, target, name, SKIP, "a file this rule compares is missing or unreadable"))
            return False
        return True

    # 02 / 07 reference ids -> 01
    for t, label in ((t02, "02"), (t07, "07")):
        cid = _cid("xref", f"{label}_to_01")
        target = t.rel if t is not None else f"{LIB}/{label}_*.csv"
        if need(cid, target, f"every {label} reference_id has a row in 01_references.csv", t, refs):
            miss = [(r, "no row in 01_references.csv") for r in t.col("reference_id") if r and r not in refs]
            _emit(checks, cid, target, f"every {label} reference_id has a row in 01_references.csv", miss,
                  f"{len(t.rows)} ids all in 01")

    # 01 analysis_status ANALYSED <-> 02 card
    cid = _cid("xref", "01_analysed_has_card")
    if need(cid, f"{LIB}/01_references.csv", "ANALYSED references have an analysis card in 02", t01, t02):
        cards = set(t02.col("reference_id"))
        status = dict(zip(t01.col("reference_id"), t01.col("analysis_status")))
        miss = [(r, f"analysis_status {s} but no card in 02") for r, s in status.items() if s in ANALYSED and r not in cards]
        _emit(checks, cid, t01.rel, "ANALYSED references have an analysis card in 02", miss,
              f"{sum(s in ANALYSED for s in status.values())} ANALYSED/APPROVED references all have cards")
        cid2 = _cid("xref", "02_card_is_analysed")
        odd = [(r, f"card exists but 01 analysis_status is {status.get(r) or '(empty)'}")
               for r in t02.col("reference_id") if r in status and status[r] not in ANALYSED]
        _emit(checks, cid2, t02.rel, "references with a card are marked ANALYSED/APPROVED in 01", odd,
              f"{len(t02.rows)} cards, all on ANALYSED/APPROVED references", status=WARN)

    # 07 vs 02 coverage
    cid = _cid("xref", "07_matches_02")
    if need(cid, f"{LIB}/07_deep_style_matrix.csv", "deep style matrix covers the same references as 02", t07, t02):
        a, b = set(t07.col("reference_id")), set(t02.col("reference_id"))
        iss = [(r, "in 07 but no card in 02") for r in sorted(a - b)] + [(r, "card in 02 but not in 07") for r in sorted(b - a)]
        _emit(checks, cid, t07.rel, "deep style matrix covers the same references as 02", iss,
              f"{len(a)} references in both", status=WARN)

    # 07 shortcode agrees with 01 url
    cid = _cid("xref", "07_shortcode")
    if need(cid, f"{LIB}/07_deep_style_matrix.csv", "07 shortcode matches the 01 instagram_url", t07, t01) \
            and "shortcode" in t07.header:
        sc01 = {}
        for r in t01.rows:
            m = SHORTCODE_RE.search(r.get("instagram_url", ""))
            sc01[r.get("reference_id")] = m.group(1) if m else ""
        bad = [(r["reference_id"], f"07 shortcode {r['shortcode']!r}, 01 url gives {sc01.get(r['reference_id'])!r}")
               for r in t07.rows if r["reference_id"] in sc01 and r.get("shortcode") and sc01[r["reference_id"]] != r["shortcode"]]
        _emit(checks, cid, t07.rel, "07 shortcode matches the 01 instagram_url", bad, f"{len(t07.rows)} shortcodes agree")

    # 03 source refs -> 01
    cid = _cid("xref", "03_refs_to_01")
    if need(cid, f"{LIB}/03_concepts.csv", "03 source_reference_ids exist in 01", t03, refs):
        iss = []
        for r in t03.rows:
            ids = REF_RE.findall(r.get("source_reference_ids", ""))
            if not ids:
                iss.append((r["concept_id"], "no REF-xxxx in source_reference_ids"))
            iss += [(r["concept_id"], f"{x} not in 01_references.csv") for x in ids if x not in refs]
        _emit(checks, cid, t03.rel, "03 source_reference_ids exist in 01", iss, f"{len(t03.rows)} concepts, refs all known")

    # 03 <-> 08 / 09 same concept set and the same mirrored fields
    for t, label in ((t08, "08"), (t09, "09")):
        cid = _cid("xref", f"03_vs_{label}")
        target = t.rel if t is not None else f"{LIB}/{label}_*.csv"
        if not need(cid, target, f"{label} lists exactly the concepts of 03", t, t03):
            continue
        a, b = set(t03.col("concept_id")), set(t.col("concept_id"))
        iss = [(c, f"in 03 but missing from {label}") for c in sorted(a - b)] + \
              [(c, f"in {label} but not in 03") for c in sorted(b - a)]
        _emit(checks, cid, t.rel, f"{label} lists exactly the concepts of 03", iss, f"{len(b)} concepts match 03")
        d3 = {r["concept_id"]: r for r in t03.rows}
        shared = [c for c in ("source_reference_ids", "concept_title", "episode", "scene") if c in t.header and c in t03.header]
        iss = []
        for r in t.rows:
            o = d3.get(r["concept_id"])
            if o is None:
                continue
            for c in shared:
                if r[c] != o[c]:
                    iss.append((r["concept_id"], f"{c}: {label} {r[c]!r} vs 03 {o[c]!r}"))
        _emit(checks, cid + "/fields", t.rel, f"{label} copies of {', '.join(shared)} agree with 03", iss,
              f"{len(t.rows)} rows agree on {len(shared)} field(s)")

    if t09 is not None and "frame_file" in t09.header:
        bad = [(r["concept_id"], f"frame_file {r['frame_file']!r}") for r in t09.rows
               if r["frame_file"] and r["frame_file"] != f"{r['concept_id']}.png"]
        _emit(checks, _cid("xref", "09_frame_file"), t09.rel, "09 frame_file is <concept_id>.png", bad,
              f"{len(t09.rows)} frame names follow the rule", status=WARN)

    # 04 shots -> 03 concepts, 05 assets, cast, episode shots.json
    if t04 is not None:
        _check_shots04(repo, t04, cons, assets, checks)
    else:
        checks.append(Check(SUITE, _cid("xref", "04"), f"{LIB}/04_shots.csv", "04 shot rows", SKIP, "04_shots.csv missing"))

    # analysis md files -> 01 / 02
    lib = repo / LIB
    mds = sorted(lib.glob("REF-*_analysis.md")) if lib.is_dir() else []
    cid = _cid("xref", "analysis_md")
    if mds and need(cid, f"{LIB}/REF-*_analysis.md", "each REF-xxxx_analysis.md has rows in 01 and 02", t01, t02):
        cards = set(t02.col("reference_id"))
        iss = []
        for p in mds:
            rid = p.name.split("_", 1)[0]
            if not REF_RE.fullmatch(rid):
                iss.append((p.name, "file name does not start with REF-dddd"))
                continue
            if rid not in refs:
                iss.append((rid, f"{p.name} has no row in 01_references.csv"))
            if rid not in cards:
                iss.append((rid, f"{p.name} has no card in 02_analysis_cards.csv"))
        _emit(checks, cid, f"{LIB}/REF-*_analysis.md", "each REF-xxxx_analysis.md has rows in 01 and 02", iss,
              f"{len(mds)} analysis files, all with 01 and 02 rows (02 has {len(cards)} cards; long-form files are optional)")

    _check_triage(tables, t01, checks)


def _episode_index(repo: Path) -> dict[str, dict]:
    """'EP01' / 'S1E01_SC01' -> {shot id: shot} from current studio/episodes/**/shots.json."""
    out = {}
    root = repo / "studio/episodes"
    if not root.is_dir():
        return out
    for p in sorted(root.rglob("shots.json")):
        parts = p.relative_to(root).parts
        if parts[0] in ("archive", "preproduction") or "archive" in parts or "preproduction" in parts:
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        shots = {s.get("id"): s for s in data.get("shots", []) if isinstance(s, dict)} if isinstance(data, dict) else {}
        ep = parts[0].split("_", 1)[0].upper()
        key = ep if len(parts) == 2 else ep + "_" + "_".join(x.upper() for x in parts[1:-1])
        out[key] = {"file": p.relative_to(repo).as_posix(), "shots": shots}
    return out


def _check_shots04(repo: Path, t04: Table, cons, assets, checks: list) -> None:
    idx = _episode_index(repo)
    cast = repo / "studio/cast"
    iss_con, iss_ast, iss_cast, iss_shot, iss_dur, iss_chars = [], [], [], [], [], []
    unmapped = []
    for r in t04.rows:
        sid = r["shot_id"]
        for c in [x.strip() for x in r.get("concept_ids", "").split(",") if x.strip()]:
            if not CON_RE.fullmatch(c):
                iss_con.append((sid, f"concept id {c!r} malformed"))
            elif cons is not None and c not in cons:
                iss_con.append((sid, f"{c} not in 03_concepts.csv"))
        for a in [x.strip() for x in r.get("environment_id", "").split(",") if x.strip()]:
            if not AST_RE.fullmatch(a):
                iss_ast.append((sid, f"environment id {a!r} malformed"))
            elif assets is not None and a not in assets:
                iss_ast.append((sid, f"{a} not in 05_assets.csv"))
        handles = [x.strip() for x in r.get("character_ids", "").split(",") if x.strip()]
        if cast.is_dir():
            for h in handles:
                if not (cast / h.lstrip("@")).is_dir():
                    iss_cast.append((sid, f"{h} has no studio/cast/{h.lstrip('@')}/ folder"))
        ep, seq = r.get("episode", "").upper(), r.get("sequence", "").upper()
        prefix, _, local = sid.rpartition("_")
        key = next((k for k in (prefix, f"{ep}_{seq}", ep) if k in idx), prefix)
        if key not in idx:
            unmapped.append(sid)
            continue
        shot = idx[key]["shots"].get(local)
        if shot is None:
            iss_shot.append((sid, f"no shot {local} in {idx[key]['file']}"))
            continue
        dur = r.get("duration_seconds", "")
        try:
            if dur and float(dur) != float(shot.get("dur")):
                iss_dur.append((sid, f"duration_seconds {dur} but {idx[key]['file']} {local} dur {shot.get('dur')}"))
        except (TypeError, ValueError):
            iss_dur.append((sid, f"duration_seconds {dur!r} or dur {shot.get('dur')!r} not a number"))
        jc = sorted(str(c) for c in (shot.get("chars") or []) if str(c).strip())
        jc = sorted(c if c.startswith("@") else "@" + c for c in jc)
        if sorted(handles) != jc:
            iss_chars.append((sid, f"character_ids {sorted(handles)} vs shots.json chars {jc}"))
    _emit(checks, _cid("xref", "04_concepts"), t04.rel, "04 concept_ids exist in 03", iss_con, f"{len(t04.rows)} shots, concepts known")
    _emit(checks, _cid("xref", "04_environment"), t04.rel, "04 environment_id exists in 05", iss_ast, f"{len(t04.rows)} shots, environments known")
    if cast.is_dir():
        _emit(checks, _cid("xref", "04_cast"), t04.rel, "04 character_ids have a studio/cast/ folder", iss_cast, "all handles have a cast folder")
    else:
        checks.append(Check(SUITE, _cid("xref", "04_cast"), t04.rel, "04 character_ids have a studio/cast/ folder", SKIP,
                            "studio/cast/ not found"))
    if not idx:
        checks.append(Check(SUITE, _cid("xref", "04_shots_json"), t04.rel, "04 rows match a current shots.json", SKIP,
                            "no current studio/episodes/**/shots.json found"))
        return
    if unmapped:
        checks.append(Check(SUITE, _cid("xref", "04_unmapped"), t04.rel, "04 rows map to a current episode folder", WARN,
                            f"{len(unmapped)} row(s) name an episode/scene with no current shots.json: " + _sample(unmapped)))
    _emit(checks, _cid("xref", "04_shots_json"), t04.rel, "04 shot_id exists in its episode's shots.json", iss_shot,
          f"{len(t04.rows) - len(unmapped)} shots found in shots.json")
    _emit(checks, _cid("xref", "04_duration"), t04.rel, "04 duration_seconds equals shots.json dur", iss_dur,
          "durations agree with shots.json")
    _emit(checks, _cid("xref", "04_characters"), t04.rel, "04 character_ids equal shots.json chars", iss_chars,
          "characters agree with shots.json", status=WARN)


def _check_triage(tables: dict, t01, checks: list) -> None:
    tri = [(n, t) for n, t in sorted(tables.items()) if n.startswith("triage_") and not t.error]
    if not tri:
        return
    by_sc = defaultdict(list)
    for n, t in tri:
        for r, ln in zip(t.rows, t.lines):
            by_sc[r.get("shortcode", "")].append((n, ln, r))
    # a shortcode listed in two triage files must carry the same grid_index, tag and score
    iss = []
    for sc, hits in sorted(by_sc.items()):
        if len(hits) < 2:
            continue
        keys = {(h[2].get("grid_index"), h[2].get("tag"), h[2].get("score")) for h in hits}
        if len(keys) > 1:
            iss.append((sc, "; ".join(f"{n}:{ln} grid {r.get('grid_index')} {r.get('tag')}/{r.get('score')}" for n, ln, r in hits)))
    multi = sum(1 for h in by_sc.values() if len(h) > 1)
    _emit(checks, _cid("xref", "triage_repeats"), f"{LIB}/triage_*.csv",
          "a reel listed in two triage files has the same grid_index, tag and score", iss,
          f"{multi} reel(s) re-listed across triage files, all consistent")
    # grid_index across files: same index, different reel
    gi = defaultdict(set)
    for n, t in tri:
        for r in t.rows:
            gi[r.get("grid_index", "")].add(r.get("shortcode", ""))
    clash = [(g, f"grid_index {g} used for reels {', '.join(sorted(s))}") for g, s in sorted(gi.items(), key=lambda x: (len(x[0]), x[0]))
             if len(s) > 1]
    _emit(checks, _cid("xref", "triage_grid_index"), f"{LIB}/triage_*.csv",
          "grid_index names one reel across triage files", clash, f"{len(gi)} grid indices, one reel each")
    # 01 tag/score agree with triage for the same reel
    if t01 is not None and {"tag", "score", "instagram_url"} <= set(t01.header):
        iss = []
        for r in t01.rows:
            if not r.get("tag"):
                continue
            m = SHORTCODE_RE.search(r.get("instagram_url", ""))
            hits = by_sc.get(m.group(1)) if m else None
            if not hits:
                continue
            tri_tags = {(h[2].get("tag"), h[2].get("score")) for h in hits}
            if (r["tag"], r["score"]) not in tri_tags:
                iss.append((r["reference_id"], f"01 {r['tag']}/{r['score']} vs triage "
                            + ", ".join(f"{a}/{b}" for a, b in sorted(tri_tags))))
        _emit(checks, _cid("xref", "01_vs_triage"), t01.rel, "01 tag/score agree with the triage files", iss,
              "tags and scores agree with triage", status=WARN)


def run(repo: Path = REPO) -> list[Check]:
    repo = Path(repo)
    checks: list[Check] = []
    tables = _load(repo)
    if not tables:
        return [Check(SUITE, _cid("library"), LIB, "reference library present", SKIP, f"{LIB}/ has no CSV files")]
    for name in sorted(tables):
        check_file_shape(tables[name], checks)
        check_ids(tables[name], checks)
    check_tags(tables, checks)
    check_crossrefs(repo, tables, checks)
    return sorted(checks, key=lambda c: c.id)


if __name__ == "__main__":  # pragma: no cover
    from qa_common import counts
    cs = run(REPO)
    print(counts(cs))
    for c in cs:
        if c.status != PASS:
            print(c.status.upper(), c.id, "|", c.detail[:300])
