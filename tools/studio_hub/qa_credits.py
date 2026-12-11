"""QA suite c_credits: every CC-BY asset in the catalogue is attributed in CREDITS.md.

Inputs (all under studio/refs/asset-catalogue/, read-only):

* ``*_picks.csv`` and ``*_credits_ccby.csv`` (and any other ``*.csv`` there) that carry a
  ``licence`` / ``license`` column. The source name is the file-name prefix before ``_picks`` /
  ``_credits_ccby`` / ``_clips`` (``sketchfab``, ``freesound``, ``mixamo``...).
* ``CREDITS.md``: markdown tables ``| Title | Author | Source | Licence |`` under ``## CC-BY ...``
  headings, plus a ``## No credit required`` table with per-source counts.

Licence classes (see :func:`classify`):

* ``cc0``       CC0 / public domain: no credit needed.
* ``ccby``      CC-BY (any version, "Attribution"): must be credited with title, author, link, licence.
* ``restricted`` NC / ND / SA variants: WARN (cannot be monetised / modified / needs share-alike).
* ``permissive`` Fab Standard, Mixamo/Adobe, Epic terms: no per-item credit.
* ``unknown``   anything else: WARN so sai can look.

A CC-BY entry counts as credited when a CREDITS.md table row either links to its uid (the CSV id
appears as a path segment of the row's Source URL, e.g. the Sketchfab uid or the Freesound sound
number) with a matching author, or has a matching title AND author (case-insensitive, whitespace
normalised). The row's licence cell must say CC BY (and the same version, when the CSV records one).

``run()`` is read-only and deterministic. ``python3 qa_credits.py --write-patches`` writes
tools/studio_hub/patches/credits_missing.md with the exact table rows to append.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import PASS, FAIL, WARN, SKIP, REPO, Check, counts  # noqa: E402

SUITE = "c_credits"
TITLE = "CREDITS.md attributes every CC-BY asset (title, author, link, licence)"

CAT_REL = "studio/refs/asset-catalogue"
CREDITS_REL = CAT_REL + "/CREDITS.md"
PATCH_REL = "tools/studio_hub/patches/credits_missing.md"

LICENCE_COLS = ("licence", "license", "licence_name", "license_name")
TITLE_COLS = ("title", "name", "asset_name", "clip")
AUTHOR_COLS = ("author", "creator", "artist", "user", "username")
URL_COLS = ("url", "page", "source_url", "fab_url")
ID_COLS = ("id", "uid", "listing_id", "asset_id")

# Display labels used in CREDITS.md section headings / the no-credit table.
SOURCE_LABELS = {
    "sketchfab": "Sketchfab", "freesound": "Freesound", "ambientcg": "ambientCG", "polyhaven": "Poly Haven",
    "smithsonian": "Smithsonian", "quaternius": "Quaternius", "megascans": "Megascans", "megaplants": "Megaplants",
    "mixamo": "Mixamo",
}


# ----------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------
def slug(s: str) -> str:
    """Stable, path-safe id fragment."""
    return re.sub(r"[^0-9a-z]+", "_", norm(s)).strip("_") or "x"


def norm(s: str) -> str:
    """Case-insensitive, whitespace-normalised comparison key."""
    return re.sub(r"\s+", " ", (s or "").replace("\\|", "|")).strip().casefold()


def classify(lic: str) -> tuple[str, str]:
    """Return (class, version) for a licence string. version is '' when not stated."""
    raw = (lic or "").strip()
    u = re.sub(r"[-_/]+", " ", raw.upper())
    u = re.sub(r"\s+", " ", u)
    ver_m = re.search(r"(\d\.\d)", u)
    ver = ver_m.group(1) if ver_m else ""
    toks = set(re.findall(r"[A-Z0-9.]+", u))
    if not raw:
        return "unknown", ""
    if "CC0" in toks or "PUBLIC DOMAIN" in u or u.startswith("CC ZERO"):
        return "cc0", ver
    is_by = ("CC" in toks and "BY" in toks) or "CCBY" in u.replace(" ", "") or "ATTRIBUTION" in u
    if is_by:
        if toks & {"NC", "ND", "SA"} or any(w in u for w in ("NONCOMMERCIAL", "NON COMMERCIAL", "NODERIV",
                                                              "NO DERIV", "SHAREALIKE", "SHARE ALIKE")):
            return "restricted", ver
        return "ccby", ver
    if any(w in u for w in ("FAB", "MIXAMO", "ADOBE", "EPIC", "UNREAL", "STANDARD LICENSE", "ROYALTY FREE")):
        return "permissive", ver
    return "unknown", ver


def split_row(line: str) -> list[str]:
    """Split a markdown table row on unescaped pipes."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def source_of(path: Path) -> str:
    stem = path.stem.lower()
    for suf in ("_credits_ccby", "_picks", "_clips", "_credits"):
        if stem.endswith(suf):
            return stem[: -len(suf)]
    return stem


def pick(row: dict, cols) -> str:
    for c in cols:
        if c in row and row[c] is not None and str(row[c]).strip():
            return str(row[c]).strip()
    return ""


def url_has_id(url: str, uid: str) -> bool:
    if not uid or not url:
        return False
    return re.search(r"(?<![0-9A-Za-z])" + re.escape(uid.lower()) + r"(?![0-9A-Za-z])", url.lower()) is not None


def lic_text(version: str) -> str:
    v = version or "4.0"
    return f"[CC BY {v}](https://creativecommons.org/licenses/by/{v}/)"


def esc(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip().replace("|", "\\|")


def credit_url(source: str, uid: str, url: str) -> str:
    """URL in the style CREDITS.md already uses for that source."""
    if source == "sketchfab" and re.fullmatch(r"[0-9a-f]{32}", uid or ""):
        return f"https://sketchfab.com/models/{uid}"
    return url


# ----------------------------------------------------------------------------------------------
# data model
# ----------------------------------------------------------------------------------------------
@dataclass
class Entry:
    source: str
    file: str          # repo-relative csv
    line: int          # 1-based csv line (header = 1)
    uid: str
    title: str
    author: str
    url: str
    licence: str
    cls: str
    version: str


@dataclass
class CreditRow:
    line: int
    section: str
    title: str
    author: str
    url: str
    licence: str


@dataclass
class Credits:
    rows: list = field(default_factory=list)
    sections: dict = field(default_factory=dict)    # heading -> (declared count or None, line)
    nocredit: list = field(default_factory=list)    # (label, items cell, licence, line)


def load_csvs(cat: Path) -> dict[str, list[Entry]]:
    out: dict[str, list[Entry]] = {}
    for p in sorted(cat.glob("*.csv")):
        with open(p, encoding="utf-8-sig", newline="") as f:
            rd = csv.DictReader(f)
            cols = [c.strip().lower() for c in (rd.fieldnames or [])]
            if not any(c in cols for c in LICENCE_COLS):
                continue
            entries = []
            for i, r in enumerate(rd, start=2):
                r = {(k or "").strip().lower(): (v or "") for k, v in r.items()}
                lic = pick(r, LICENCE_COLS)
                cls, ver = classify(lic)
                entries.append(Entry(source_of(p), rel_cat(cat, p), i, pick(r, ID_COLS), pick(r, TITLE_COLS),
                                     pick(r, AUTHOR_COLS), pick(r, URL_COLS), lic, cls, ver))
        out[p.name] = entries
    return out


def rel_cat(cat: Path, p: Path) -> str:
    return f"{CAT_REL}/{p.name}"


def parse_credits(text: str) -> Credits:
    cr = Credits()
    section = ""
    header: list[str] | None = None
    for n, line in enumerate(text.splitlines(), start=1):
        if line.startswith("#"):
            section = line.lstrip("#").strip()
            m = re.search(r",\s*([\d,]+)\s*$", section)
            cr.sections[section] = (int(m.group(1).replace(",", "")) if m else None, n)
            header = None
            continue
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = split_row(line)
        if all(re.fullmatch(r":?-{2,}:?", c or "--") for c in cells):
            continue
        if header is None:
            header = [c.casefold() for c in cells]
            continue
        h = {name: (cells[i] if i < len(cells) else "") for i, name in enumerate(header)}
        if "author" in h:
            title = h.get("title") or h.get("sound") or h.get("name") or (cells[0] if cells else "")
            licence = h.get("licence") or h.get("license") or ""
            cr.rows.append(CreditRow(n, section, title, h.get("author", ""), h.get("source", ""), licence))
        elif "items" in h:
            cr.nocredit.append((h.get("source", ""), h.get("items", ""), h.get("licence", ""), n))
    return cr


def licence_cell_ok(cell: str, version: str) -> tuple[bool, str]:
    u = re.sub(r"[-_]+", " ", cell.upper())
    if not re.search(r"CC\s*BY", u) and "ATTRIBUTION" not in u:
        return False, f"licence cell {cell!r} does not state CC BY"
    if re.search(r"\b(NC|ND|SA)\b", u):
        return False, f"licence cell {cell!r} states a restricted CC BY variant"
    if version:
        vs = set(re.findall(r"(\d\.\d)", u))
        if vs and version not in vs:
            return False, f"licence cell says CC BY {'/'.join(sorted(vs))} but CSV says {version}"
        if not vs:
            return False, f"licence cell {cell!r} has no version; CSV says {version}"
    return True, ""


# ----------------------------------------------------------------------------------------------
# licence logs outside the catalogue (e.g. world/forest/fab_asset_licences.md)
# ----------------------------------------------------------------------------------------------
LOG_SKIP_DIRS = {".git", "node_modules", "__pycache__", "archive", "preproduction"}
REG_REL = CAT_REL + "/master_register/master_register.csv"
FAB_SECTION = "CC-BY Unreal / Fab assets"
IN_USE = re.compile(r"\b(installed|in use|used in|imported|placed)\b", re.I)


@dataclass
class LogRow:
    file: str
    line: int
    title: str
    author: str
    uid: str
    url: str
    licence: str
    version: str
    in_use: bool


def _md_files(repo: Path) -> list[Path]:
    out = []
    for p in sorted(repo.rglob("*.md")):
        parts = p.relative_to(repo).parts
        if any(x in LOG_SKIP_DIRS for x in parts[:-1]):
            continue
        if p.relative_to(repo).as_posix() in (CREDITS_REL, PATCH_REL):
            continue
        out.append(p)
    return out


def load_licence_logs(repo: Path) -> list[LogRow]:
    """CC-BY rows of markdown tables that have a licence column, anywhere in the repo except the
    catalogue's own CREDITS.md and legacy folders. These are assets that never went through a
    *_picks.csv (Fab / Unreal packs installed by hand), so the per-entry check above cannot see them."""
    rows = []
    for p in _md_files(repo):
        try:
            text = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            continue
        if "|" not in text or not re.search(r"licen[cs]e", text, re.I):
            continue
        header = last_header = None
        relp = p.relative_to(repo).as_posix()
        lines = text.splitlines()
        is_sep = lambda ln: ln.lstrip().startswith("|") and all(re.fullmatch(r":?-{2,}:?", c or "--") for c in split_row(ln))
        for n, line in enumerate(lines, start=1):
            if not line.lstrip().startswith("|"):
                header = None
                continue
            cells = split_row(line)
            if is_sep(line):
                continue
            if header is None:
                nxt = lines[n] if n < len(lines) else ""
                if not is_sep(nxt) and last_header and len(cells) == len(last_header):
                    header = last_header   # a table row split off from its table by a blank line
                else:
                    header = last_header = [c.casefold() for c in cells]
                    continue
            lic_i = next((i for i, h in enumerate(header) if "licen" in h), None)
            if lic_i is None or len(cells) != len(header):
                continue
            lic = re.sub(r"[*`]", "", cells[lic_i])
            cls, ver = classify(lic)
            if cls != "ccby":
                continue
            ti = next((i for i, h in enumerate(header) if any(w in h for w in ("listing", "title", "name", "asset"))
                       and " id" not in f" {h}" and i != lic_i), 0)
            raw_title = re.sub(r"[*`]", "", cells[ti]).strip()
            m = re.match(r"(.+?)\s*\(([^)]+)\)\s*$", raw_title)
            title, author = (m.group(1), m.group(2)) if m else (raw_title, "")
            q = re.search(r'credit\s+"([^"]+?)\s+by\s+([^"(]+?)(?:\s*\([^)]*\))?"', lic, re.I)
            if q:
                title, author = q.group(1).strip(), q.group(2).strip()
            uid = next((re.sub(r"[`*]", "", cells[i]).strip() for i, h in enumerate(header) if re.search(r"\bid\b", h)), "")
            url = next((u for c in cells for u in re.findall(r"https?://[^\s|)]+", c)), "")
            if not url and re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", uid) \
                    and "fab" in (" ".join(header) + line).lower():
                url = f"https://www.fab.com/listings/{uid}"
            rows.append(LogRow(relp, n, title, author, uid, url, lic.strip(), ver, bool(IN_USE.search(line))))
    return rows


def check_licence_logs(repo: Path, cr: Credits, missing: dict) -> list[Check]:
    checks = []
    reg = {}
    rp = repo / REG_REL
    if rp.exists():
        with open(rp, encoding="utf-8-sig", newline="") as f:
            reg = {r.get("id", ""): r for r in csv.DictReader(f)}
    for e in load_licence_logs(repo):
        cid = f"{SUITE}/licence_log/{slug(e.file.rsplit('/', 1)[-1])}/{slug(e.title)}"
        target = f"{e.file}:{e.line}"
        name = "CC-BY asset in a licence log is credited in CREDITS.md"
        hit = [r for r in cr.rows if (e.uid and url_has_id(r.url, e.uid)) or norm(r.title) == norm(e.title)
               or (len(norm(e.title)) > 8 and norm(e.title) in norm(r.title))]
        if hit:
            ok, why = licence_cell_ok(hit[0].licence, e.version)
            checks.append(Check(SUITE, cid, target, name, PASS if ok else FAIL,
                                f"{CREDITS_REL} line {hit[0].line}" + ("" if ok else f": {why}")))
            continue
        row = f"| {esc(e.title)} | {esc(e.author) or '?'} | {e.url or '(link)'} | {lic_text(e.version)} |"
        missing[FAB_SECTION].append(row)
        if not e.author:
            row = row.replace("| ? |", "| (author from the listing page) |")
            missing[FAB_SECTION][-1] = row
        detail = (f"{e.title!r} by {e.author or '(author not recorded)'} is {e.licence!r} in {e.file} line {e.line}"
                  + (" and marked installed/in use there" if e.in_use else " (listed, not marked as installed)")
                  + f", but {CREDITS_REL} has no row for it (its CC-BY sections cover only the Sketchfab and "
                    "Freesound pick lists)"
                  + ("" if e.version else "; the log records no CC-BY version, so the row below assumes 4.0: confirm on the listing"))
        # the register may carry the pack under a UE-<folder> id with the generic Fab/Epic licence
        folder = re.search(r"/Game/([A-Za-z0-9_]+)", e.file + " " + (repo / e.file).read_text(encoding="utf-8-sig").splitlines()[e.line - 1])
        rid = f"UE-{folder.group(1)}" if folder else ""
        patch = f"# {CREDITS_REL}: add a '## {FAB_SECTION}' table (Title | Author | Source | Licence) with:\n{row}"
        if rid in reg and classify(reg[rid].get("licence", ""))[0] != "ccby":
            detail += (f"; {REG_REL} row {rid} gives its licence as {reg[rid].get('licence')!r}, which is wrong for "
                       "this pack (build_register.py sets that licence for every Unreal folder)")
            patch += (f"\n# tools/asset_register/build_register.py, section 5 (Unreal project packs): give folder "
                      f"{folder.group(1)} licence {('CC-BY ' + e.version).strip()!r} instead of 'Fab / Epic content licence'")
        checks.append(Check(SUITE, cid, target, name, FAIL if e.in_use else WARN, detail, patch=patch))
    return checks


# ----------------------------------------------------------------------------------------------
# main logic
# ----------------------------------------------------------------------------------------------
def _section_for(cr: Credits, source: str) -> str:
    label = SOURCE_LABELS.get(source, source).casefold()
    for s in cr.sections:
        if "cc-by" in s.casefold().replace(" ", "-") and label in s.casefold():
            return s
    return f"CC-BY ({SOURCE_LABELS.get(source, source)})"


def analyse(repo: Path):
    """Return (checks, missing) where missing maps section -> list of markdown rows to append."""
    cat = repo / CAT_REL
    cpath = repo / CREDITS_REL
    checks: list[Check] = []
    missing: dict[str, list[str]] = defaultdict(list)
    if not cat.is_dir():
        return [Check(SUITE, f"{SUITE}/catalogue", CAT_REL, "asset catalogue folder exists", SKIP,
                      "studio/refs/asset-catalogue not found")], missing
    files = load_csvs(cat)
    if not cpath.exists():
        checks.append(Check(SUITE, f"{SUITE}/credits_md/exists", CREDITS_REL, "CREDITS.md exists", FAIL,
                            "CREDITS.md is missing; every CC-BY entry below fails"))
        cr = Credits()
    else:
        cr = parse_credits(cpath.read_text(encoding="utf-8"))
        checks.append(Check(SUITE, f"{SUITE}/credits_md/exists", CREDITS_REL, "CREDITS.md exists", PASS,
                            f"{len(cr.rows)} credit table rows parsed"))

    # ---- duplicates within each CSV
    for fname, entries in sorted(files.items()):
        if not any(e.uid for e in entries):
            continue
        c = Counter(e.uid for e in entries if e.uid)
        d = sorted(k for k, v in c.items() if v > 1)
        checks.append(Check(SUITE, f"{SUITE}/dup/{fname}", f"{CAT_REL}/{fname}", "no duplicate ids in licence CSV",
                            FAIL if d else PASS,
                            (f"{len(d)} duplicate id(s): " + ", ".join(d[:10])) if d else f"{len(entries)} rows, ids unique"))

    # ---- collect CC-BY entries: union of picks and credits csv, keyed by (source, uid)
    ccby: dict[tuple, Entry] = {}
    by_src_files: dict[str, dict[str, list[Entry]]] = defaultdict(dict)
    for fname, entries in files.items():
        by_src_files[source_of(Path(fname))][fname] = entries
    for src in sorted(by_src_files):
        # prefer picks rows (they are the inventory); credits csv fills gaps
        for fname in sorted(by_src_files[src], key=lambda n: (0 if "_picks" in n else 1, n)):
            for e in by_src_files[src][fname]:
                if e.cls == "ccby":
                    ccby.setdefault((src, e.uid or norm(e.title) + "|" + norm(e.author)), e)

    # ---- picks vs *_credits_ccby.csv consistency, per source
    for src in sorted(by_src_files):
        fs = by_src_files[src]
        picks = {n: es for n, es in fs.items() if "_credits" not in n}
        credf = {n: es for n, es in fs.items() if "_credits" in n}
        if not credf:
            n_by = sum(1 for es in picks.values() for e in es if e.cls == "ccby")
            if n_by:
                checks.append(Check(SUITE, f"{SUITE}/ccby_csv/{src}", f"{CAT_REL}/{src}_credits_ccby.csv",
                                    "CC-BY picks have a *_credits_ccby.csv", WARN,
                                    f"{n_by} CC-BY pick(s) in {src} but no {src}_credits_ccby.csv; checked against CREDITS.md directly"))
            continue
        cred_entries = [e for es in credf.values() for e in es]
        cred_ids = {e.uid for e in cred_entries}
        pick_by = [e for es in picks.values() for e in es if e.cls == "ccby"]
        pick_all = {e.uid: e for es in picks.values() for e in es}
        miss = sorted({e.uid for e in pick_by if e.uid not in cred_ids})
        cfile = sorted(credf)[0]
        checks.append(Check(SUITE, f"{SUITE}/ccby_csv/{src}/picks_covered", f"{CAT_REL}/{cfile}",
                            "every CC-BY pick is listed in the source's credits csv", FAIL if miss else PASS,
                            (f"{len(miss)} CC-BY pick(s) missing from {cfile}: " + ", ".join(miss[:12])) if miss
                            else f"{len(pick_by)} CC-BY picks all listed"))
        extra = sorted(e.uid for e in cred_entries if e.uid not in pick_all)
        notby = sorted(e.uid for e in cred_entries if e.uid in pick_all and pick_all[e.uid].cls != "ccby")
        st = WARN if (extra or notby) else PASS
        det = []
        if extra:
            det.append(f"{len(extra)} id(s) not in any {src} pick list: " + ", ".join(extra[:10]))
        if notby:
            det.append(f"{len(notby)} id(s) whose pick licence is not CC-BY: " + ", ".join(notby[:10]))
        checks.append(Check(SUITE, f"{SUITE}/ccby_csv/{src}/no_strays", f"{CAT_REL}/{cfile}",
                            "credits csv lists only CC-BY picks", st, "; ".join(det) or f"{len(cred_entries)} rows all match CC-BY picks"))
        lic_mis = []
        for e in cred_entries:
            p = pick_all.get(e.uid)
            if p and p.cls == "ccby" and e.version and p.version and e.version != p.version:
                lic_mis.append(f"{e.uid} ({p.version} vs {e.version})")
        checks.append(Check(SUITE, f"{SUITE}/ccby_csv/{src}/licence_versions", f"{CAT_REL}/{cfile}",
                            "licence version agrees between picks and credits csv", FAIL if lic_mis else PASS,
                            (f"{len(lic_mis)} mismatch(es): " + ", ".join(sorted(lic_mis)[:10])) if lic_mis else "versions agree"))

    # ---- CC-BY entries whose CSV records no licence version: CREDITS.md's version is then unverified
    nover = defaultdict(list)
    for (src, _k), e in ccby.items():
        if not e.version:
            nover[src].append(e.uid or e.title)
    for src in sorted(by_src_files):
        n = sorted(nover.get(src, []))
        if not any(e.cls == "ccby" for es in by_src_files[src].values() for e in es):
            continue
        checks.append(Check(SUITE, f"{SUITE}/licence/{src}/version_recorded", f"{CAT_REL}/{src}_picks.csv",
                            "CC-BY licence version recorded in the pick list", WARN if n else PASS,
                            (f"{len(n)} CC-BY entr(ies) in {src}_picks.csv say only 'CC-BY'; the version CREDITS.md "
                             "states for them is not backed by the CSV, so re-check it on the source page"
                             + (" (tools/asset_catalogue/fetch_sketchfab.py writes the bare string 'CC-BY' for every "
                                "Sketchfab 'by' licence, and tools/asset_catalogue/make_credits.py then prints "
                                "'CC BY 4.0' for all of them)" if src == "sketchfab" else "")
                             + ", e.g. " + ", ".join(n[:5])) if n
                            else "every CC-BY entry records its version"))

    # ---- restricted / unknown licences (WARN, flagged for sai)
    for fname, entries in sorted(files.items()):
        for e in entries:
            if e.cls == "restricted":
                checks.append(Check(SUITE, f"{SUITE}/licence/{source_of(Path(fname))}/{e.uid or e.line}",
                                    f"{e.file}:{e.line}", "licence allows commercial use and modification", WARN,
                                    f"{e.title!r} by {e.author or '?'} is {e.licence!r}: NC/ND/SA terms; cannot be monetised "
                                    "and/or modified freely. Flag for sai: drop or replace."))
        unk = [e for e in entries if e.cls == "unknown"]
        if unk:
            sample = ", ".join(sorted({repr(e.licence) for e in unk})[:5])
            checks.append(Check(SUITE, f"{SUITE}/licence/{fname}/unknown", f"{CAT_REL}/{fname}",
                                "every licence string is recognised", WARN,
                                f"{len(unk)} row(s) with unrecognised licence ({sample}); sai to confirm terms"))

    # ---- per CC-BY entry: credited in CREDITS.md?
    rows_by_author: dict[str, list[CreditRow]] = defaultdict(list)
    for r in cr.rows:
        rows_by_author[norm(r.author)].append(r)
    used_rows: set[int] = set()
    for (src, key), e in sorted(ccby.items()):
        cid = f"{SUITE}/entry/{src}/{slug(e.uid) if e.uid else slug(key)}"
        target = f"{CREDITS_REL}#{src}:{e.uid or e.title}"
        name = "CC-BY asset credited with title, author, link and licence"
        by_url = [r for r in cr.rows if url_has_id(r.url, e.uid)] if e.uid else []
        by_ta = [r for r in rows_by_author.get(norm(e.author), []) if norm(r.title) == norm(e.title)]
        row = None
        problem = ""
        if by_url:
            ok_auth = [r for r in by_url if norm(r.author) == norm(e.author)]
            if ok_auth:
                row = ok_auth[0]
            else:
                row = by_url[0]
                problem = f"credited by link at line {row.line} but author is {row.author!r}, CSV says {e.author!r}"
        elif by_ta:
            row = by_ta[0]
        if row is not None:
            used_rows.update(r.line for r in by_url + by_ta)
        if row is None:
            line = (f"| {esc(e.title)} | {esc(e.author)} | {credit_url(src, e.uid, e.url)} | {lic_text(e.version)} |")
            missing[_section_for(cr, src)].append(line)
            checks.append(Check(SUITE, cid, target, name, FAIL,
                                f"{e.title!r} by {e.author!r} ({e.licence}, {e.file}:{e.line}) not found in CREDITS.md",
                                patch=line))
            continue
        if problem:
            checks.append(Check(SUITE, cid, target, name, FAIL, problem,
                                patch=f"| {esc(e.title)} | {esc(e.author)} | {credit_url(src, e.uid, e.url)} | {lic_text(e.version)} |"))
            continue
        ok, why = licence_cell_ok(row.licence, e.version)
        if ok and not re.match(r"https?://\S+$", row.url.strip()):
            ok, why = False, f"source cell {row.url!r} is not a link"
        if not ok:
            checks.append(Check(SUITE, cid, target, name, FAIL, f"line {row.line}: {why}",
                                patch=f"| {esc(row.title)} | {esc(row.author)} | {credit_url(src, e.uid, e.url)} | {lic_text(e.version)} |"))
            continue
        note = "" if e.version else " (CSV records no version; CREDITS states one)"
        if by_url and norm(row.title) != norm(e.title):
            note += f"; title differs ({row.title!r})"
        checks.append(Check(SUITE, cid, target, name, PASS, f"line {row.line}{note}"))

    # ---- CC-BY assets that never went through a pick list (hand-installed Fab / Unreal packs)
    checks += check_licence_logs(repo, cr, missing)

    # ---- duplicates and strays in CREDITS.md
    url_c = Counter(r.url.strip().lower() for r in cr.rows if r.url.strip())
    dups = sorted(u for u, n in url_c.items() if n > 1)
    checks.append(Check(SUITE, f"{SUITE}/credits_md/duplicates", CREDITS_REL, "no duplicate credit rows",
                        WARN if dups else PASS,
                        (f"{len(dups)} link(s) credited more than once: " + ", ".join(dups[:8])) if dups
                        else f"{len(cr.rows)} rows, links unique"))
    known_ids = {(e.uid or "").lower() for es in files.values() for e in es if e.uid}
    strays = []
    for r in cr.rows:
        if r.line in used_rows:
            continue
        segs = set(re.split(r"[^0-9a-z]+", r.url.lower()))
        if segs & known_ids:
            continue
        strays.append(r)
    checks.append(Check(SUITE, f"{SUITE}/credits_md/unknown_rows", CREDITS_REL,
                        "every credit row is known to a licence CSV", WARN if strays else PASS,
                        (f"{len(strays)} row(s) no CSV knows: " + "; ".join(f"line {r.line} {r.title!r} by {r.author!r}"
                                                                         for r in strays[:8])) if strays
                        else "all rows trace to a CSV entry"))

    # ---- declared section counts
    for sec, (declared, line) in sorted(cr.sections.items(), key=lambda kv: kv[1][1]):
        if declared is None:
            continue
        actual = sum(1 for r in cr.rows if r.section == sec)
        sec_key = slug(re.sub(r",\s*[\d,]+\s*$", "", sec))
        checks.append(Check(SUITE, f"{SUITE}/credits_md/count/{sec_key}", f"{CREDITS_REL}:{line}",
                            "section heading count matches its rows", PASS if actual == declared else WARN,
                            f"heading says {declared}, table has {actual}"))
    # no-credit table counts vs CSV CC0 / permissive counts
    for label, items, lic, line in cr.nocredit:
        m = re.match(r"\s*([\d,]+)", items or "")
        if not m:
            continue
        declared = int(m.group(1).replace(",", ""))
        lab = label.casefold()
        src = next((s for s, l in SOURCE_LABELS.items() if l.casefold() in lab), None)
        if not src:
            continue
        ents = [e for n, es in by_src_files.get(src, {}).items() if "_credits" not in n for e in es]
        if not ents:
            continue
        want = "cc0" if "cc0" in lab or "cc0" in (lic or "").casefold() else None
        actual = sum(1 for e in ents if (e.cls == want if want else True))
        if src == "quaternius":
            continue  # counted as animals inside a pack, not as csv rows
        checks.append(Check(SUITE, f"{SUITE}/credits_md/nocredit/{slug(label)}", f"{CREDITS_REL}:{line}",
                            "no-credit table count matches the pick list", PASS if actual == declared else WARN,
                            f"table says {declared}, {src} csv has {actual}"))
    return sorted(checks, key=lambda c: c.id), missing


def run(repo: Path = REPO) -> list[Check]:
    return analyse(Path(repo))[0]


def patch_text(repo: Path) -> str:
    _, missing = analyse(Path(repo))
    out = ["# Missing CC-BY credits (generated by tools/studio_hub/qa_credits.py --write-patches)", ""]
    if not any(missing.values()):
        out += ["No missing credits: every CC-BY entry in the pick lists is attributed in "
                "studio/refs/asset-catalogue/CREDITS.md.", ""]
        return "\n".join(out)
    out += ["Append each block's rows to the table under the named heading in "
            "studio/refs/asset-catalogue/CREDITS.md (rows there are sorted by author), and raise the "
            "count in the heading. Sketchfab rows whose CSV records no licence version are written as "
            "CC BY 4.0; confirm on the model page.", ""]
    for sec in sorted(missing):
        out += [f"## {sec}", ""]
        if sec == FAB_SECTION:
            out += ["New section (CREDITS.md has none for hand-installed Fab / Unreal packs): add the heading "
                    f"'## {FAB_SECTION}, <n>' and a `| Title | Author | Source | Licence |` table. Mobile Trees "
                    "Pack 44 is installed in the forest level and must be credited; a row whose log does not mark "
                    "it installed is needed only once that asset is used.", ""]
        out += [*sorted(missing[sec], key=lambda l: (split_row(l)[1].casefold(), l)), ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    repo = REPO
    if "--write-patches" in argv:
        p = repo / PATCH_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(patch_text(repo) + "\n", encoding="utf-8")
        print(f"wrote {PATCH_REL}")
    checks = run(repo)
    c = counts(checks)
    print(f"{SUITE}: {c}")
    for ch in checks:
        if ch.status in (FAIL, WARN):
            print(f"  {ch.status.upper():4} {ch.id}: {ch.detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
