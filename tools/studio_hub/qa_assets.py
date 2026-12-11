"""QA suite d_assets: asset ids agree across the catalogue, pick lists, master register and library maps.

Files (read-only):

* ``studio/refs/asset-catalogue/catalogue.json``            106 planning slots (``rows``), no ids.
* ``studio/refs/asset-catalogue/*_picks.csv`` + ``mixamo_clips.csv``  what was actually picked.
* ``studio/refs/asset-catalogue/master_register/master_register.csv`` + ``SUMMARY.md`` (PR #35,
  built by tools/asset_register/build_register.py).
* ``studio/refs/asset-catalogue/INVENTORY.md``               Unreal ``Content/`` folders and the
  Megascans already inside the project.
* ``studio/refs/library/03_concepts.csv``, ``05_assets.csv``, ``08_concept_to_real_asset_map.csv``,
  ``09_ue5_concept_frames_index.csv``.

Id schemes and how they are mapped (taken from build_register.py, which writes the register):

==========================  ==================================================================
pick list                   master_register id
==========================  ==================================================================
megascans / megaplants      ``MS-`` + first 8 chars of ``listing_id`` (Fab listing uuid)
ambientcg                   ``AM-`` + ``id``         (``src[:2].upper()`` of "ambientCG")
polyhaven                   ``PO-`` + ``id``
smithsonian                 ``SM-`` + ``id``         (note: our built meshes are ``SM_krk_*``, underscore)
quaternius                  ``QU-`` + ``id``
sketchfab                   ``SK-`` + first 10 chars of ``id`` (32-hex uid)
freesound                   ``FS-`` + ``id``
mixamo_clips                ``MX-`` + ``re.sub(r"\\W+", "_", file + "_" + clip)[:40]``
catalogue.json OWN slot i   ``PLAN-%03d`` with i the **0-based** index into ``rows``
==========================  ==================================================================

* Pick lists carry ``row``: the **1-based** catalogue slot they fill (``rows[row-1]``). Source codes in
  catalogue ``src``: MS, MP, ACG, PH, SK, SI, QK, FS, MX, FAB, JG, OWN. MS and MP are treated as one family.
* 08 / 05 reference Unreal paths (``/Game/...``), never register ids. They are resolved as:
  ``/Game/Fab/Megascans/<kind>/<Name>_<quixelcode>/...`` -> Megascans by *title* (Quixel codes are not
  in the pick lists; the folder name minus its last ``_token`` is the title), checked against the
  INVENTORY.md "Megascans already in the project" list and ``megascans_picks.csv`` titles;
  ``/Game/Fab/<Pack>/...`` -> ``UE-Fab_<Pack>``; ``/Game/<Pack>/...`` -> ``UE-<Pack>``;
  ``/Game/Kurukshetra/Hero/<SM>`` -> register id ``<SM>``; ``/Game/Kurukshetra/L_*`` and
  ``/Game/Hastinapur/L_*`` -> the level named in built rows' status; ``/Game/Hastinapur/**/SM_[hst_]<n>``
  -> ``HST-<n>``; ``/Game/Cities/<City>/...`` -> ``CITY-<City>``; ``/Game/ForestRuins/...`` ->
  ``SET-forest_ruins``. Unregistered sub-meshes inside our own world folders are WARN (the register
  only lists hero pieces), unknown third-party packs are FAIL.
* 08 ``matched_blender_local_assets`` are paths in sibling working copies (``mahabharat-triage/...``);
  they PASS when the path minus its first folder exists in this repo or the file stem is a register id,
  else SKIP (cannot be verified from the repo).
* 09 ``ue5_assets_placed`` is free text ("L_Kurukshetra + Full Hero Cast + ..."), not ids: only its
  concept ids are checked.

``run()`` is read-only and deterministic. ``python3 qa_assets.py --write-patches`` writes
tools/studio_hub/patches/asset_id_fixes.csv (one suggested fix per FAIL that has one).
"""
from __future__ import annotations

import csv
import difflib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qa_common import PASS, FAIL, WARN, SKIP, REPO, Check, counts  # noqa: E402

SUITE = "d_assets"
TITLE = "Asset ids agree across catalogue, pick lists, master register and library maps"

CAT = "studio/refs/asset-catalogue"
LIB = "studio/refs/library"
REG = CAT + "/master_register/master_register.csv"
SUMMARY = CAT + "/master_register/SUMMARY.md"
PATCH_REL = "tools/studio_hub/patches/asset_id_fixes.csv"
SAMPLE = 8
MAX_PER_SOURCE = 40   # individual FAIL checks per source before aggregating

# pick file -> (catalogue src code, register source label, id function)
PICKS = {
    "megascans_picks.csv": ("MS", "Megascans (Fab)", lambda r: "MS-" + r.get("listing_id", "")[:8], "listing_id"),
    "megaplants_picks.csv": ("MP", "Megascans (Fab)", lambda r: "MS-" + r.get("listing_id", "")[:8], "listing_id"),
    "ambientcg_picks.csv": ("ACG", "ambientCG", lambda r: "AM-" + r.get("id", ""), "id"),
    "polyhaven_picks.csv": ("PH", "Poly Haven", lambda r: "PO-" + r.get("id", ""), "id"),
    "smithsonian_picks.csv": ("SI", "Smithsonian 3D", lambda r: "SM-" + r.get("id", ""), "id"),
    "quaternius_picks.csv": ("QK", "Quaternius", lambda r: "QU-" + r.get("id", ""), "id"),
    "sketchfab_picks.csv": ("SK", "Sketchfab", lambda r: "SK-" + r.get("id", "")[:10], "id"),
    "freesound_picks.csv": ("FS", "Freesound", lambda r: "FS-" + r.get("id", ""), "id"),
    "mixamo_clips.csv": ("MX", "Mixamo", lambda r: "MX-" + re.sub(r"\W+", "_", (r.get("file") or "") + "_" + (r.get("clip") or ""))[:40], None),
}
SRC_FAMILY = {"MP": "MS"}
OUR_PREFIXES = ("Our build", "Our cast", "Our FX")
# register source -> bucket folder(s) in INVENTORY.md section 1 (only 1-file-per-asset folders)
BUCKET_FOLDERS = {"Sketchfab": ["sketchfab/scan/"], "ambientCG": ["ambientcg/"], "Freesound": ["freesound/"],
                  "Smithsonian 3D": ["smithsonian/"]}


# ----------------------------------------------------------------------------------------------
def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[_\-]+", " ", s or "")).strip().casefold()


def closest(x: str, pool, n: int = 1, cutoff: float = 0.7) -> str:
    m = difflib.get_close_matches(x, sorted(pool), n=n, cutoff=cutoff)
    return ", ".join(m)


def sample(items, k: int = SAMPLE) -> str:
    items = sorted(items)
    s = ", ".join(str(i) for i in items[:k])
    return s + (f" (+{len(items) - k} more)" if len(items) > k else "")


def slug(s: str) -> str:
    return re.sub(r"[^0-9A-Za-z_.-]+", "_", s).strip("_") or "x"


class Ctx:
    """Everything loaded once per run."""

    def __init__(self, repo: Path):
        self.repo = repo
        self.cat = repo / CAT
        self.lib = repo / LIB
        self.picks: dict[str, list[dict]] = {}
        for fn in sorted(PICKS):
            p = self.cat / fn
            if p.exists():
                self.picks[fn] = read_csv(p)
        self.extra_picks = sorted(p.name for p in self.cat.glob("*_picks.csv") if p.name not in PICKS) if self.cat.is_dir() else []
        self.reg = read_csv(repo / REG) if (repo / REG).exists() else None
        self.reg_ids = {r["id"] for r in self.reg} if self.reg else set()
        cj = self.cat / "catalogue.json"
        self.catalogue = json.loads(cj.read_text(encoding="utf-8")).get("rows", []) if cj.exists() else None
        inv = self.cat / "INVENTORY.md"
        self.inventory = inv.read_text(encoding="utf-8") if inv.exists() else ""
        self.ue_folders, self.ms_in_project, self.bucket = parse_inventory(self.inventory)
        self.concepts = read_csv(self.lib / "03_concepts.csv") if (self.lib / "03_concepts.csv").exists() else None
        self.map08 = read_csv(self.lib / "08_concept_to_real_asset_map.csv") if (self.lib / "08_concept_to_real_asset_map.csv").exists() else None
        self.idx09 = read_csv(self.lib / "09_ue5_concept_frames_index.csv") if (self.lib / "09_ue5_concept_frames_index.csv").exists() else None
        self.assets05 = read_csv(self.lib / "05_assets.csv") if (self.lib / "05_assets.csv").exists() else None
        ms = self.picks.get("megascans_picks.csv", []) + self.picks.get("megaplants_picks.csv", [])
        self.ms_titles: dict[str, list[str]] = defaultdict(list)
        for r in ms:
            self.ms_titles[norm(r.get("title", ""))].append("MS-" + r.get("listing_id", "")[:8])
        self.quixel: dict[str, str] = {}  # quixel code (from /Game/Fab/Megascans folder names) -> normalised title
        self.native: dict[str, str] = {}  # pick native id (lower) -> register id, for free-text token references
        for fn, prs in self.picks.items():
            col, fnid = PICKS[fn][3], PICKS[fn][2]
            if col:
                for r in prs:
                    if len(r.get(col, "")) >= 6:
                        self.native[r[col].lower()] = fnid(r)
        self.patches: list[tuple] = []   # (file, key, field, current, suggested, reason)
        self.referenced_ids: set[str] = set()
        # register ids that two or more picks map to (reported by the idscheme check)
        mapped = Counter(PICKS[fn][2](r) for fn, rows in self.picks.items() for r in rows)
        self.collided = {k for k, v in mapped.items() if v > 1}
        # world/ docs and the 05/08 generator, for evidence lines in details
        self.docs: list[tuple[str, list[str]]] = []
        for d in ("world", "studio/refs/library"):
            base = repo / d
            if base.is_dir():
                for f in sorted(base.rglob("*")):
                    if f.suffix in (".md", ".py") and f.is_file():
                        try:
                            self.docs.append((f.relative_to(repo).as_posix(), f.read_text(encoding="utf-8-sig").splitlines()))
                        except (OSError, UnicodeDecodeError):
                            pass

    def find(self, needle: str, skip=()) -> list[str]:
        """'file line N' for each line of a world/ or library doc that mentions needle."""
        out = []
        for f, lines in self.docs:
            if f in skip:
                continue
            for n, ln in enumerate(lines, 1):
                if needle in ln:
                    out.append(f"{f} line {n}")
        return out


def parse_inventory(text: str):
    ue, ms, bucket = set(), set(), {}
    sec2 = text.split("## 2.", 1)[1].split("###", 1)[0] if "## 2." in text else ""
    for m in re.finditer(r"^\| `([^`]+)` \| ([\d,]+) \|", sec2, re.M):
        ue.add(m.group(1))
    if "### Megascans already in the project" in text:
        part = text.split("### Megascans already in the project", 1)[1].split("\n## ", 1)[0]
        for m in re.finditer(r"^- \*\*([^*]+)\*\* \(\d+\):\s*(.+)$", part, re.M):
            for name in m.group(2).split(","):
                name = name.strip()
                if name:
                    ms.add(norm(name))
    sec1 = text.split("## 1.", 1)[1].split("## 2.", 1)[0] if "## 1." in text else ""
    for m in re.finditer(r"^\| `([^`]+)` \| ([\d,]+) \|", sec1, re.M):
        bucket[m.group(1)] = int(m.group(2).replace(",", ""))
    return ue, ms, bucket


# ----------------------------------------------------------------------------------------------
# reference resolution for /Game paths and local asset paths
# ----------------------------------------------------------------------------------------------
def _add_row(rid: str, near: str) -> str:
    return f"add register row {rid}" + (f" (closest existing: {near})" if near else "")


def resolve_game_path(ctx: Ctx, path: str) -> tuple[str, str, str]:
    """Return (status, detail, suggestion) for one /Game/... reference."""
    p = path.strip().rstrip("*").rstrip("/")
    parts = [x for x in p.split("/") if x]
    if len(parts) < 2 or parts[0] != "Game":
        return FAIL, f"not a /Game path: {path}", ""
    top, rest = parts[1], parts[2:]
    reg = ctx.reg_ids
    status_text = " ".join(r.get("status", "") + " " + r.get("location", "") for r in (ctx.reg or []))

    if top == "Fab" and rest and rest[0] == "Megascans":
        folder = rest[2] if len(rest) >= 3 else ""
        name = norm(re.sub(r"_[A-Za-z0-9]+$", "", folder)) if "_" in folder else norm(folder)
        full = norm(folder)
        if "_" in folder:
            ctx.quixel[folder.rsplit("_", 1)[1]] = name
        in_proj = name in ctx.ms_in_project or full in ctx.ms_in_project
        ids = ctx.ms_titles.get(name) or ctx.ms_titles.get(full) or []
        ctx.referenced_ids.update(ids)
        if ids:
            return PASS, f"Megascans {name!r} -> {', '.join(sorted(ids)[:3])}" + ("" if in_proj else " (not in INVENTORY Megascans list)"), ""
        if in_proj:
            return WARN, (f"Megascans {name!r} is in the UE project (INVENTORY.md) but not in megascans_picks.csv, "
                          "so master_register has no row for it"), ""
        sug = closest(name, ctx.ms_titles.keys())
        return FAIL, f"Megascans {name!r} not in megascans_picks.csv nor in the project", sug
    if top == "Kurukshetra":
        if rest and rest[0] == "Hero" and len(rest) > 1:
            rid = rest[1]
            ctx.referenced_ids.add(rid)
            if rid in reg:
                return PASS, f"register id {rid}", ""
            return FAIL, f"built hero mesh {rid} has no master_register row", _add_row(rid, closest(rid, [i for i in reg if i.startswith("SM_krk")]))
        if rest and rest[0].startswith("L_"):
            ok = rest[0] in status_text
            return (PASS, f"level {rest[0]} named in built rows' status", "") if ok else (
                WARN, f"level {rest[0]} not named in master_register", "")
        return WARN, "sub-asset of our Kurukshetra world not individually registered (register lists hero pieces only)", ""
    if top == "Hastinapur":
        if rest and rest[0].startswith("L_"):
            ok = "/Game/Hastinapur" in status_text or "Content/Hastinapur" in status_text
            return (PASS, f"level {rest[0]} (HST built rows)", "") if ok else (WARN, f"level {rest[0]} not in register", "")
        leaf = rest[-1] if rest else ""
        n = re.sub(r"^SM_(hst_)?", "", leaf)
        rid = "HST-" + n
        ctx.referenced_ids.add(rid)
        if rid in reg:
            return PASS, f"register id {rid}", ""
        hst = [i for i in reg if i.startswith("HST-")]
        if rest and rest[0] == "Trellis":
            base = re.sub(r"^SM_", "", leaf)
            ev = [e for e in ctx.find(base) if not e.startswith(LIB + "/0") and "build_prod_db.py" not in e]
            if ev:
                why = (f"{', '.join(ev[:3])} use(s) {base} as an existing build, but the hard-coded HST list in "
                       f"tools/asset_register/build_register.py ('HST = (...)') leaves it out: add '{n}' there and "
                       f"rebuild the register (whether the Unreal path itself exists cannot be checked from the repo)")
                sug = f"add '{n}' to HST in tools/asset_register/build_register.py -> register row {rid}"
            else:
                why = (f"nothing in world/ or the library docs mentions {base} besides this reference, so it may never "
                       f"have been built: build and register it, or point the reference at an existing mesh"
                       + (f" (closest register row: {closest(rid, hst)})" if closest(rid, hst) else ""))
                sug = _add_row(rid, closest(rid, hst)) + " or fix the path"
            return FAIL, f"TRELLIS mesh {leaf} has no {rid} row in master_register; {why}", sug
        return WARN, f"{leaf} under our Hastinapur world is not individually registered", closest(rid, hst)
    if top == "Cities":
        city = rest[0] if rest else ""
        rid = "CITY-" + city
        ctx.referenced_ids.add(rid)
        if rid in reg:
            return PASS, f"covered by {rid}", ""
        return FAIL, f"no {rid} row", closest(rid, [i for i in reg if i.startswith("CITY-")])
    if top in ("ForestRuins", "Forest"):
        hit = [r["id"] for r in (ctx.reg or []) if "ForestRuins" in r.get("location", "") or "forest_ruins" in r["id"]]
        ctx.referenced_ids.update(hit)
        return (PASS, f"covered by {hit[0]}", "") if hit else (FAIL, "no ForestRuins set in register", "")
    folder = top + ("_" + rest[0] if top == "Fab" and rest else "")
    rid = "UE-" + folder
    ctx.referenced_ids.add(rid)
    if rid in reg:
        return PASS, f"pack {rid}", ""
    inv_key = top + ("/" + rest[0] if top == "Fab" and rest else "")
    if inv_key in ctx.ue_folders:
        return WARN, f"folder {inv_key} is in INVENTORY.md but has no {rid} register row", ""
    pool = [i for i in reg if i.startswith("UE-")] + ["UE-" + f.replace("/", "_") for f in ctx.ue_folders]
    return FAIL, (f"no Content/{inv_key} folder in INVENTORY.md section 2 and no {rid} row in master_register, so "
                  "nothing in the Unreal project is known at this path"), closest(rid, set(pool))


def resolve_local(ctx: Ctx, path: str) -> tuple[str, str, str]:
    p = path.strip().replace("\\", "/")
    parts = [x for x in p.split("/") if x]
    stem = Path(p).stem
    for cut in (0, 1):
        cand = "/".join(parts[cut:])
        if cand and (ctx.repo / cand).exists():
            return PASS, f"exists in repo as {cand}", ""
    if stem in ctx.reg_ids:
        ctx.referenced_ids.add(stem)
        return PASS, f"stem is register id {stem}", ""
    code = re.split(r"_(?:tier|LOD)", stem, maxsplit=1, flags=re.I)[0]
    if code in ctx.quixel:
        ids = ctx.ms_titles.get(ctx.quixel[code], [])
        ctx.referenced_ids.update(ids)
        if ids:
            return PASS, f"export of Megascans {ctx.quixel[code]!r} (Quixel code {code}) -> {', '.join(sorted(ids)[:3])}", ""
        return WARN, f"export of Megascans {ctx.quixel[code]!r} (Quixel code {code}), which is not in megascans_picks.csv", ""
    hits = token_hits(ctx, p)
    if hits:
        ctx.referenced_ids.update(hits)
        return PASS, f"names pick {', '.join(sorted(hits))} (file itself is outside this repo)", ""
    return SKIP, "path in a sibling working copy / local machine; not verifiable from this repo", ""


def token_hits(ctx: Ctx, text: str) -> set[str]:
    """Register ids of picks whose native id appears as a token in free text (e.g. a Poly Haven slug
    inside a local path, or 'aarfontein_dusk_2k.exr'). Resolution suffixes (_1k/_2k/_4k/_8k) are dropped."""
    out = set()
    for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9_\-]{4,}", text or ""):
        t = re.sub(r"_(?:[1248]k|hdr|exr)$", "", tok.lower())
        if t in ctx.native:
            out.add(ctx.native[t])
    return out


# ----------------------------------------------------------------------------------------------
# check groups
# ----------------------------------------------------------------------------------------------
def dup_check(checks, file_rel, ids, what="id"):
    c = Counter(i for i in ids if i)
    d = sorted(k for k, v in c.items() if v > 1)
    checks.append(Check(SUITE, f"{SUITE}/dup/{slug(file_rel.split('/')[-1])}/{what}", file_rel,
                        f"no duplicate {what} within the file", FAIL if d else PASS,
                        (f"{len(d)} duplicated {what}(s): " + sample(d)) if d else f"{len(ids)} rows, {what}s unique"))


def check_duplicates(ctx: Ctx, checks):
    for fn, rows in sorted(ctx.picks.items()):
        native = PICKS[fn][3]
        if native:
            dup_check(checks, f"{CAT}/{fn}", [r.get(native, "") for r in rows], native)
        else:
            dup_check(checks, f"{CAT}/{fn}", [(r.get("file", "") + " :: " + r.get("clip", "")) for r in rows], "file+clip")
    if ctx.reg is not None:
        ids = [r["id"] for r in ctx.reg]
        c = Counter(i for i in ids if i)
        d = sorted(k for k, v in c.items() if v > 1)
        own = [k for k in d if k not in ctx.collided]
        explained = [k for k in d if k in ctx.collided]
        srcs = sorted({fn for fn, rows in ctx.picks.items() for r in rows if PICKS[fn][2](r) in set(explained)})
        ref = ", ".join(f"{SUITE}/idscheme/{slug(fn)}" for fn in srcs)
        note = (f"; {len(explained)} more duplicated id(s) come from pick-list id truncation and are reported once, by "
                f"{ref}" if explained else "")
        checks.append(Check(SUITE, f"{SUITE}/dup/{slug(REG.split('/')[-1])}/id", REG, "no duplicate id within the file",
                            FAIL if own else PASS,
                            ((f"{len(own)} duplicated id(s): " + sample(own)) if own else f"{len(ids)} rows; no other duplicate ids")
                            + note))
    for name, rows, col in (("03_concepts.csv", ctx.concepts, "concept_id"), ("08_concept_to_real_asset_map.csv", ctx.map08, "concept_id"),
                            ("09_ue5_concept_frames_index.csv", ctx.idx09, "concept_id"), ("05_assets.csv", ctx.assets05, "asset_id")):
        if rows is not None:
            dup_check(checks, f"{LIB}/{name}", [r.get(col, "") for r in rows], col)
    if ctx.catalogue is not None:
        dup_check(checks, f"{CAT}/catalogue.json", [norm(r.get("item", "")) for r in ctx.catalogue], "item")


def _idscheme_patch(fn: str, rows: list[dict]) -> str:
    if fn != "mixamo_clips.csv":
        return (f"tools/asset_register/build_register.py: stop truncating the register id built from {fn} "
                "(see tools/studio_hub/patches/asset_id_fixes.csv for per-row ids)")
    full = ["MX-" + re.sub(r"\W+", "_", (r.get("file") or "") + "_" + (r.get("clip") or "")) for r in rows]
    longer = sum(1 for f in full if len(f) > 43)
    uniq = len(set(full)) == len(full)
    return ("--- a/tools/asset_register/build_register.py\n+++ b/tools/asset_register/build_register.py\n"
            "@@ section 4. Animation clips @@\n"
            " for r in read_csv(\"mixamo_clips.csv\"):\n"
            "-    add(id=\"MX-\" + re.sub(r\"\\W+\", \"_\", (r.get(\"file\") or \"\") + \"_\" + (r.get(\"clip\") or \"\"))[:40],\n"
            "+    add(id=\"MX-\" + re.sub(r\"\\W+\", \"_\", (r.get(\"file\") or \"\") + \"_\" + (r.get(\"clip\") or \"\")),\n"
            f"# The [:40] slice cuts the file+clip slug, so clips of one pack collide. Without it the ids are "
            f"{'all unique' if uniq else 'still NOT unique'} ({len(full)} rows, longest {max(map(len, full)) if full else 0} chars); "
            f"{longer} ids change. Nothing references MX- ids yet (see d_assets/unreferenced/mixamo_clips_csv), so "
            f"rebuilding the register is safe. Then mirror the change in qa_assets.PICKS['mixamo_clips.csv'].")


def check_id_schemes(ctx: Ctx, checks):
    """Mapped register ids must be unique per pick list (truncation must not collide)."""
    allmapped = defaultdict(list)
    for fn, rows in sorted(ctx.picks.items()):
        fnid = PICKS[fn][2]
        for i, r in enumerate(rows, start=2):
            allmapped[fnid(r)].append((fn, i, r))
    for fn, rows in sorted(ctx.picks.items()):
        fnid = PICKS[fn][2]
        collide = defaultdict(list)
        for i, r in enumerate(rows, start=2):
            mid = fnid(r)
            if len(allmapped[mid]) > 1:
                collide[mid].append(i)
        n = len(collide)
        det = f"{len(rows)} rows map to unique register ids"
        if n:
            lost = sum(len(v) - 1 for v in collide.values())
            det = (f"{n} register id(s) shared by several picks after truncation; {lost} pick(s) are shadowed: "
                   + sample(f"{k} (csv lines {','.join(map(str, v))})" for k, v in collide.items()))
            for k, v in sorted(collide.items()):
                for line in v[1:]:
                    r = rows[line - 2]
                    full = ("MX-" + re.sub(r"\W+", "_", (r.get("file") or "") + "_" + (r.get("clip") or ""))) if fn == "mixamo_clips.csv" else k
                    sug = full if full != k and full not in allmapped else f"{k}-{line}"
                    ctx.patches.append((REG, f"{k} ({fn}:{line})", "id", k, sug,
                                        f"collides with another pick at {k}; use an untruncated id"))
            if fn == "mixamo_clips.csv":
                ctx.patches.append(("tools/asset_register/build_register.py", "MX- id", "id scheme",
                                    'add(id="MX-" + re.sub(...)[:40], ...)', "drop the [:40] slice (or append the csv line)",
                                    f"{lost} Mixamo clips share a truncated register id"))
        checks.append(Check(SUITE, f"{SUITE}/idscheme/{slug(fn)}", f"{CAT}/{fn}", "register id scheme is collision-free",
                            FAIL if n else PASS, det,
                            patch=_idscheme_patch(fn, rows) if n else ""))


def check_register_vs_picks(ctx: Ctx, checks):
    if ctx.reg is None:
        checks.append(Check(SUITE, f"{SUITE}/register/exists", REG, "master_register.csv exists", SKIP, "file not found"))
        return
    by_src = defaultdict(list)
    for r in ctx.reg:
        by_src[r.get("source", "")].append(r)
    reg_by_id = defaultdict(list)
    for r in ctx.reg:
        reg_by_id[r["id"]].append(r)
    # pick -> register coverage, and field agreement
    src_files = defaultdict(list)
    for fn in sorted(ctx.picks):
        src_files[PICKS[fn][1]].append(fn)
    for label, fns in sorted(src_files.items()):
        mapped = {}
        for fn in fns:
            fnid = PICKS[fn][2]
            for i, r in enumerate(ctx.picks[fn], start=2):
                mapped.setdefault(fnid(r), (fn, i, r))
        missing = sorted(k for k in mapped if k not in reg_by_id)
        tgt = ", ".join(f"{CAT}/{f}" for f in fns)
        checks.append(Check(SUITE, f"{SUITE}/register/{slug(label)}/picks_registered", tgt,
                            "every pick has a master_register row", FAIL if missing else PASS,
                            (f"{len(missing)} pick(s) not in register: " + sample(missing)) if missing
                            else f"{len(mapped)} distinct pick ids all registered"
                            + (f" ({sum(len(ctx.picks[f]) for f in fns)} csv rows; see idscheme check)"
                               if sum(len(ctx.picks[f]) for f in fns) != len(mapped) else "")))
        # orphan register rows for this source
        orphans = sorted(r["id"] for r in by_src.get(label, []) if r["id"] not in mapped)
        for oid in orphans[:MAX_PER_SOURCE]:
            sug = closest(oid, mapped.keys())
            if sug:
                ctx.patches.append((REG, oid, "id", oid, sug, "register row has no pick; closest pick id"))
            checks.append(Check(SUITE, f"{SUITE}/register/orphan/{slug(oid)}", f"{REG}#{oid}",
                                "register row traces to a pick list entry", FAIL,
                                f"{oid} ({label}) is in master_register but in no pick list" + (f"; closest: {sug}" if sug else ""),
                                patch=sug))
        if len(orphans) > MAX_PER_SOURCE:
            checks.append(Check(SUITE, f"{SUITE}/register/{slug(label)}/orphans_more", REG, "register rows trace to picks", FAIL,
                                f"{len(orphans) - MAX_PER_SOURCE} further orphan rows: " + sample(orphans[MAX_PER_SOURCE:])))
        if not orphans:
            checks.append(Check(SUITE, f"{SUITE}/register/{slug(label)}/no_orphans", REG, "register rows trace to picks", PASS,
                                f"{len(by_src.get(label, []))} {label} rows all trace to a pick"))
        # field agreement
        lic_bad, name_bad, loc_bad, page_bad = [], [], [], []
        for mid, (fn, line, p) in sorted(mapped.items()):
            for r in reg_by_id.get(mid, [])[:1]:
                pl = p.get("licence", "")
                if fn not in ("megascans_picks.csv", "megaplants_picks.csv") and pl and r.get("licence", "") != pl:
                    lic_bad.append(f"{mid} ({r.get('licence')!r} vs pick {pl!r})")
                    ctx.patches.append((REG, mid, "licence", r.get("licence", ""), pl, f"licence from {fn}:{line}"))
                title = p.get("title") or p.get("name") or ""
                if title and fn != "mixamo_clips.csv" and norm(r.get("name", "")) != norm(title):
                    name_bad.append(f"{mid} ({r.get('name')!r} vs {title!r})")
                gs = p.get("gcs_path") or p.get("gs") or ""
                if gs and r.get("location", "") != gs:
                    loc_bad.append(mid)
                url = p.get("url") or p.get("fab_url") or ""
                if url and r.get("page", "") != url:
                    page_bad.append(mid)
                if r.get("status", "") == "in bucket" and not gs and fn != "mixamo_clips.csv":
                    loc_bad.append(mid + " (status 'in bucket' but pick has no bucket path)")
        for key, bad, st, what in (("licence", lic_bad, FAIL, "licence agrees with the pick"),
                                   ("name", name_bad, WARN, "name agrees with the pick title"),
                                   ("location", loc_bad, WARN, "bucket location agrees with the pick"),
                                   ("page", page_bad, WARN, "source page agrees with the pick url")):
            checks.append(Check(SUITE, f"{SUITE}/register/{slug(label)}/{key}", REG, what, st if bad else PASS,
                                (f"{len(bad)} row(s) differ: " + sample(bad, 5)) if bad else "all agree"))

    # status vs bucket inventory (a source cannot have more assets 'in bucket' than files in its folder)
    for label, folders in sorted(BUCKET_FOLDERS.items()):
        rows = [r for r in by_src.get(label, []) if r.get("status") == "in bucket"]
        if not rows or not all(f in ctx.bucket for f in folders):
            continue
        files = sum(ctx.bucket[f] for f in folders)
        st = WARN if len(rows) > files else PASS
        checks.append(Check(SUITE, f"{SUITE}/register/{slug(label)}/bucket_status", f"{REG} vs {CAT}/INVENTORY.md",
                            "rows marked 'in bucket' fit the bucket file count", st,
                            f"{len(rows)} rows say 'in bucket'; INVENTORY.md lists {files} file(s) in {', '.join(folders)}"
                            + (" -> some picks were never uploaded or INVENTORY.md is stale" if st == WARN else "")))

    # Megascans already in the UE project (INVENTORY.md) should be in the pick list, else no register row
    if ctx.ms_in_project and ctx.ms_titles:
        def in_picks(n):
            return n in ctx.ms_titles or norm(re.sub(r"\s+\S+$", "", n)) in ctx.ms_titles
        gone = sorted(n for n in ctx.ms_in_project if not in_picks(n) and not n.startswith("bp "))
        ev = []
        for g in gone:
            hits = [e for e in ctx.find(g.title()) if "licen" in e.lower()]
            if hits:
                ev.append(f"{g!r} was installed by hand ({hits[0]})")
        checks.append(Check(SUITE, f"{SUITE}/register/megascans_in_project", f"{CAT}/INVENTORY.md",
                            "Megascans in the UE project are in megascans_picks.csv (so registered)", WARN if gone else PASS,
                            (f"{len(gone)} project Megascans with no pick/register row: " + sample(gone)
                             + ("; " + "; ".join(ev) + ": add it to megascans_picks.csv so the register lists it" if ev else "")) if gone
                            else f"{len(ctx.ms_in_project)} project Megascans all picked"))

    # Megascans rows whose asset INVENTORY.md says is already inside the UE project but whose status still
    # says bucket-only (status is stale, informational)
    if ctx.ms_in_project:
        stale = sorted(f"{r['id']} {r.get('name', '')!r}" for r in by_src.get("Megascans (Fab)", [])
                       if norm(r.get("name", "")) in ctx.ms_in_project and "unreal" not in r.get("status", "").lower())
        checks.append(Check(SUITE, f"{SUITE}/register/megascans_status_vs_project", REG,
                            "status of Megascans already in the UE project says so", WARN if stale else PASS,
                            (f"{len(stale)} row(s) still say {'picked; installing in batches (bucket)'!r} although INVENTORY.md "
                             f"lists the asset in Content/Fab/Megascans (title match; titles can repeat): " + sample(stale, 5))
                            if stale else "consistent"))

    # our own rows
    own = [r for r in ctx.reg if r.get("source", "").startswith(OUR_PREFIXES)]
    by = Counter(r["source"] for r in own)
    checks.append(Check(SUITE, f"{SUITE}/register/our_build/count", REG, "our-build rows counted", PASS,
                        f"{len(own)} rows ({sum(int(r.get('qty') or 1) for r in own)} assets): "
                        + "; ".join(f"{k}: {v}" for k, v in sorted(by.items()))))
    # CAST rows vs studio/cast folders, FX rows vs fxlib functions
    cast_dir = ctx.repo / "studio/cast"
    if cast_dir.is_dir():
        dirs = {d.name for d in cast_dir.iterdir() if d.is_dir() and d.name not in ("checks", "kit")}
        regc = {r["id"][5:] for r in ctx.reg if r["id"].startswith("CAST-")}
        a, b = sorted(regc - dirs), sorted(dirs - regc)
        checks.append(Check(SUITE, f"{SUITE}/register/cast_folders", REG, "CAST rows match studio/cast folders",
                            FAIL if a else (WARN if b else PASS),
                            "; ".join(x for x in ((f"rows without folder: {sample(a)}" if a else ""),
                                                  (f"folders without row: {sample(b)}" if b else "")) if x) or f"{len(regc)} match"))
    fxlib = ctx.repo / "studio/fx/fxlib.py"
    if fxlib.exists():
        defs = set(re.findall(r"^def (\w+)\(", fxlib.read_text(encoding="utf-8"), re.M))
        fx = sorted(r["id"][3:] for r in ctx.reg if r["id"].startswith("FX-"))
        bad = [f for f in fx if f not in defs]
        checks.append(Check(SUITE, f"{SUITE}/register/fx_functions", REG, "FX rows name a function in studio/fx/fxlib.py",
                            FAIL if bad else PASS, f"missing: {sample(bad)}" if bad else f"{len(fx)} FX functions found"))
    # UE rows vs INVENTORY
    if ctx.ue_folders:
        ue = sorted((r for r in ctx.reg if r["id"].startswith("UE-")), key=lambda r: r["id"])
        inv_ids = {"UE-" + f.replace("/", "_") for f in ctx.ue_folders}
        bad = sorted(r["id"] for r in ue if r["id"] not in inv_ids)
        checks.append(Check(SUITE, f"{SUITE}/register/ue_packs", REG, "UE pack rows match INVENTORY.md folders",
                            FAIL if bad else PASS, f"not in INVENTORY.md: {sample(bad)}" if bad else f"{len(ue)} packs match"))


def check_catalogue(ctx: Ctx, checks):
    if ctx.catalogue is None:
        checks.append(Check(SUITE, f"{SUITE}/catalogue/exists", f"{CAT}/catalogue.json", "catalogue.json exists", SKIP, "not found"))
        return
    rows = ctx.catalogue
    filled = Counter()
    for fn, picks in sorted(ctx.picks.items()):
        code = PICKS[fn][0]
        if not picks or "row" not in picks[0]:
            checks.append(Check(SUITE, f"{SUITE}/catalogue/link/{slug(fn)}", f"{CAT}/{fn}", "picks link to a catalogue slot",
                                SKIP, "no 'row' column: cannot link to catalogue.json slots"))
            continue
        per_row = defaultdict(list)
        for i, p in enumerate(picks, start=2):
            per_row[p.get("row", "")].append(i)
        for rv, lines in sorted(per_row.items(), key=lambda kv: (len(kv[0]), kv[0])):
            cid = f"{SUITE}/catalogue/link/{slug(fn)}/row{rv}"
            try:
                n = int(rv)
            except ValueError:
                checks.append(Check(SUITE, cid, f"{CAT}/{fn}", "pick row is a catalogue slot number", FAIL, f"row {rv!r} not a number ({len(lines)} picks)"))
                continue
            if not 1 <= n <= len(rows):
                checks.append(Check(SUITE, cid, f"{CAT}/{fn}", "pick row is a catalogue slot", FAIL,
                                    f"row {n} out of range 1..{len(rows)} ({len(lines)} picks)"))
                continue
            slot = rows[n - 1]
            filled[n - 1] += len(lines)
            src = slot.get("src", "")
            same = SRC_FAMILY.get(src, src) == SRC_FAMILY.get(code, code)
            checks.append(Check(SUITE, cid, f"{CAT}/{fn}", "pick fills a catalogue slot of its own source",
                                PASS if same else WARN,
                                f"{len(lines)} {code} pick(s) -> slot {n} [{src}] {slot.get('item', '')[:60]!r}"
                                + ("" if same else f"; slot is planned as {src}, filled from {code} instead")))
    # unfilled slots, OWN slots vs PLAN rows
    plan = {r["id"]: r for r in (ctx.reg or []) if r["id"].startswith("PLAN-")}
    linkable = {SRC_FAMILY.get(PICKS[fn][0], PICKS[fn][0]) for fn, ps in ctx.picks.items() if ps and "row" in ps[0]}
    unfilled, unlinkable = [], []
    for i, r in enumerate(rows):
        src, cnt = r.get("src", ""), int(r.get("count") or 0)
        if src == "OWN":
            pid = f"PLAN-{i:03d}"
            if not cnt:
                continue
            if ctx.reg is None:
                continue
            p = plan.get(pid)
            if p is None:
                checks.append(Check(SUITE, f"{SUITE}/catalogue/plan/{pid}", f"{REG}#{pid}", "OWN slot has a PLAN register row",
                                    FAIL, f"slot {i} (0-based) {r.get('item', '')[:60]!r} has no {pid}"))
            elif norm(p.get("name", "")) != norm(r.get("item", "")) or str(p.get("qty")) != str(cnt):
                checks.append(Check(SUITE, f"{SUITE}/catalogue/plan/{pid}", f"{REG}#{pid}", "PLAN row matches its OWN slot",
                                    FAIL, f"{pid}: name/qty {p.get('name')!r}/{p.get('qty')} vs slot {r.get('item')!r}/{cnt}"))
            continue
        if not cnt:
            continue
        if SRC_FAMILY.get(src, src) not in linkable:
            unlinkable.append(f"{i + 1}:{src}")
        elif not filled.get(i):
            unfilled.append(f"slot {i + 1} [{src}] {r.get('item', '')[:50]!r} (target {cnt})")
    bad_plan = [r["id"] for r in plan.values()
                if not (int(r["id"][5:]) < len(rows) and rows[int(r["id"][5:])].get("src") == "OWN")]
    checks.append(Check(SUITE, f"{SUITE}/catalogue/plan/ids_point_to_own_slots", REG, "PLAN-nnn ids point to OWN slots (0-based)",
                        FAIL if bad_plan else PASS, f"bad: {sample(bad_plan)}" if bad_plan else f"{len(plan)} PLAN rows ok"))
    checks.append(Check(SUITE, f"{SUITE}/catalogue/unfilled_slots", f"{CAT}/catalogue.json", "every non-OWN slot has picks",
                        WARN if unfilled else PASS,
                        (f"{len(unfilled)} slot(s) with a target but no picks: " + "; ".join(unfilled[:10])
                         + (f" (+{len(unfilled) - 10} more)" if len(unfilled) > 10 else "")) if unfilled else "all linkable slots have picks"))
    if unlinkable:
        checks.append(Check(SUITE, f"{SUITE}/catalogue/unlinkable_slots", f"{CAT}/catalogue.json", "slot fill can be measured",
                            SKIP, f"{len(unlinkable)} slot(s) whose source has no row-linked pick list (MX/FAB/JG): {sample(unlinkable)}"))


def check_concepts(ctx: Ctx, checks):
    if ctx.concepts is None:
        checks.append(Check(SUITE, f"{SUITE}/concepts/exists", f"{LIB}/03_concepts.csv", "03_concepts.csv exists", SKIP, "not found"))
        return
    known = {r.get("concept_id", "") for r in ctx.concepts}
    for name, rows in (("08_concept_to_real_asset_map.csv", ctx.map08), ("09_ue5_concept_frames_index.csv", ctx.idx09)):
        if rows is None:
            continue
        ids = sorted({r.get("concept_id", "") for r in rows})
        miss = [i for i in ids if i not in known]
        for m in miss[:MAX_PER_SOURCE]:
            sug = closest(m, known)
            if sug:
                ctx.patches.append((f"{LIB}/{name}", m, "concept_id", m, sug, "concept id not in 03_concepts.csv"))
            checks.append(Check(SUITE, f"{SUITE}/concepts/{slug(name)}/{m}", f"{LIB}/{name}#{m}", "concept id exists in 03_concepts.csv",
                                FAIL, f"{m} not in 03_concepts.csv" + (f"; closest: {sug}" if sug else ""), patch=sug))
        if not miss:
            checks.append(Check(SUITE, f"{SUITE}/concepts/{slug(name)}/all_known", f"{LIB}/{name}", "concept ids exist in 03_concepts.csv",
                                PASS, f"{len(ids)} ids all in 03_concepts.csv"))
        unmapped = sorted(known - set(ids))
        checks.append(Check(SUITE, f"{SUITE}/concepts/{slug(name)}/coverage", f"{LIB}/{name}", "every 03 concept appears",
                            WARN if unmapped else PASS, (f"{len(unmapped)} concept(s) absent: " + sample(unmapped)) if unmapped
                            else f"all {len(known)} concepts present"))
    if ctx.map08 is not None:
        title_bad = []
        c03 = {r["concept_id"]: r for r in ctx.concepts}
        for r in ctx.map08:
            o = c03.get(r.get("concept_id"))
            if o and norm(o.get("concept_title", "")) != norm(r.get("concept_title", "")):
                title_bad.append(r["concept_id"])
        checks.append(Check(SUITE, f"{SUITE}/concepts/08_titles_match_03", f"{LIB}/08_concept_to_real_asset_map.csv",
                            "08 concept titles match 03", WARN if title_bad else PASS,
                            (f"{len(title_bad)} title(s) drifted: " + sample(title_bad)) if title_bad else "titles match"))


def check_references(ctx: Ctx, checks):
    refs = defaultdict(lambda: defaultdict(set))  # kind -> ref -> set(where)
    if ctx.map08 is not None:
        for r in ctx.map08:
            for col in ("matched_ue5_world", "matched_ue5_real_meshes", "matched_ue5_niagara_vfx"):
                for t in (r.get(col) or "").split(";"):
                    if t.strip():
                        refs["game"][t.strip()].add(f"08:{r.get('concept_id')}")
            for t in (r.get("matched_blender_local_assets") or "").split(";"):
                if t.strip():
                    refs["local"][t.strip()].add(f"08:{r.get('concept_id')}")
    a05_ids = set()
    if ctx.assets05 is not None:
        a05_ids = {r.get("asset_id", "") for r in ctx.assets05}
        known_con = {r.get("concept_id", "") for r in (ctx.concepts or [])}
        for r in ctx.assets05:
            aid = r.get("asset_id", "")
            for t in re.split(r"[;,]", r.get("unreal_asset_path") or ""):
                if t.strip().startswith("/Game"):
                    refs["game"][t.strip()].add(f"05:{aid}")
            bf = (r.get("blender_file") or "").strip()
            if bf:
                refs["local"][bf].add(f"05:{aid}")
            deps = re.findall(r"\b(CON-\d{4}|AST-\d{4})\b", (r.get("dependencies") or "") + " " + (r.get("material_status") or ""))
            bad = sorted({d for d in deps if (d.startswith("CON-") and ctx.concepts is not None and d not in known_con)
                          or (d.startswith("AST-") and d not in a05_ids)})
            if bad:
                checks.append(Check(SUITE, f"{SUITE}/refs/05_deps/{aid}", f"{LIB}/05_assets.csv#{aid}",
                                    "dependency ids exist", FAIL, f"unknown dependency id(s): {', '.join(bad)}",
                                    patch=", ".join(filter(None, (closest(b, known_con | a05_ids) for b in bad)))))
    for ref, where in sorted(refs["game"].items()):
        st, det, sug = resolve_game_path(ctx, ref)
        if st == FAIL and any(w.startswith("05:") for w in where):
            gen = [e for e in ctx.find(ref) if "build_prod_db.py" in e]
            if gen:
                det += f"; 05_assets.csv is generated, so change the path at {gen[0]}, not in the CSV"
        if st == FAIL and sug:
            files = {"05": f"{LIB}/05_assets.csv", "08": f"{LIB}/08_concept_to_real_asset_map.csv"}
            for f in sorted({w.split(':')[0] for w in where}):
                ctx.patches.append((files.get(f, f), ref, "ue_path", ref, sug, det))
        checks.append(Check(SUITE, f"{SUITE}/refs/game/{slug(ref)}", f"{LIB} ({len(where)} rows)", "Unreal reference resolves to a registered asset",
                            st, f"{ref}: {det}; used by {sample(where, 4)}" + (f"; suggestion: {sug}" if sug else ""), patch=sug if st == FAIL else ""))
    for ref, where in sorted(refs["local"].items()):
        st, det, sug = resolve_local(ctx, ref)
        if any(w.startswith("05:") for w in where) and st == SKIP and not ref.startswith(("mahabharat", "MAHABHARATA_STUDIO", "Mahabharat")):
            st, det = WARN, "repo-relative path does not exist in this repo (moved, renamed or never committed)"
        checks.append(Check(SUITE, f"{SUITE}/refs/local/{slug(ref)}", f"{LIB} ({len(where)} rows)", "local asset path resolves",
                            st, f"{ref}: {det}; used by {sample(where, 4)}"))


def check_unreferenced(ctx: Ctx, checks):
    """Informational: picks never used by any concept/asset map (one check per source)."""
    for rows in (ctx.assets05 or [], ctx.map08 or [], ctx.idx09 or []):
        for r in rows:
            ctx.referenced_ids.update(token_hits(ctx, " ".join(r.values())))
    for fn, rows in sorted(ctx.picks.items()):
        fnid = PICKS[fn][2]
        ids = sorted({fnid(r) for r in rows})
        un = [i for i in ids if i not in ctx.referenced_ids]
        # Informational only: a pick list is a library to draw from, and an unused pick is not a defect, so
        # this never warns (round 1 warned 9 times here; nothing for sai to act on).
        checks.append(Check(SUITE, f"{SUITE}/unreferenced/{slug(fn)}", f"{CAT}/{fn}", "picks referenced by 05/08 maps (informational)",
                            PASS, f"info: {len(ids) - len(un)}/{len(ids)} referenced; {len(un)} not used by any concept or asset map yet"
                            + (f", e.g. {sample(un, 5)}" if un else "")))
    for fn in ctx.extra_picks:
        checks.append(Check(SUITE, f"{SUITE}/idscheme/{slug(fn)}", f"{CAT}/{fn}", "pick list has a known register id mapping",
                            SKIP, "new pick list; add its id mapping to qa_assets.PICKS"))


def check_summary(ctx: Ctx, checks):
    p = ctx.repo / SUMMARY
    if ctx.reg is None or not p.exists():
        checks.append(Check(SUITE, f"{SUITE}/summary/exists", SUMMARY, "SUMMARY.md exists", SKIP, "register or SUMMARY.md missing"))
        return
    text = p.read_text(encoding="utf-8")
    rows, assets = len(ctx.reg), sum(int(r.get("qty") or 1) for r in ctx.reg)
    m = re.search(r"\*\*([\d,]+) rows, ([\d,]+) assets\*\*", text)
    if m:
        dr, da = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
        ok = (dr, da) == (rows, assets)
        checks.append(Check(SUITE, f"{SUITE}/summary/totals", SUMMARY, "SUMMARY totals match master_register.csv",
                            PASS if ok else FAIL, f"SUMMARY {dr} rows/{da} assets; CSV {rows}/{assets}"))
    sections = {"kind": "kind", "source": "source", "status": "status"}
    for sec, col in sections.items():
        part = re.search(r"## By " + sec + r"\n(.*?)(?:\n## |\Z)", text, re.S)
        if not part:
            continue
        declared = {}
        for line in part.group(1).splitlines():
            mm = re.match(r"\|\s*(.+?)\s*\|\s*([\d,]+)\s*\|\s*([\d,]+)\s*\|", line)
            if mm:
                declared[mm.group(1)] = (int(mm.group(2).replace(",", "")), int(mm.group(3).replace(",", "")))
        actual = defaultdict(lambda: [0, 0])
        for r in ctx.reg:
            actual[r.get(col, "")][0] += 1
            actual[r.get(col, "")][1] += int(r.get("qty") or 1)
        diff = [f"{k}: {declared.get(k)} vs {tuple(actual[k]) if k in actual else None}"
                for k in sorted(set(declared) | set(actual)) if declared.get(k) != (tuple(actual[k]) if k in actual else None)]
        checks.append(Check(SUITE, f"{SUITE}/summary/by_{sec}", SUMMARY, f"SUMMARY 'By {sec}' table matches the CSV",
                            FAIL if diff else PASS, ("; ".join(diff[:6])) if diff else f"{len(declared)} lines match"))


def analyse(repo: Path):
    repo = Path(repo)
    ctx = Ctx(repo)
    checks: list[Check] = []
    if not ctx.cat.is_dir():
        return [Check(SUITE, f"{SUITE}/catalogue", CAT, "asset catalogue folder exists", SKIP, "not found")], ctx
    check_duplicates(ctx, checks)
    check_id_schemes(ctx, checks)
    check_register_vs_picks(ctx, checks)
    check_catalogue(ctx, checks)
    check_concepts(ctx, checks)
    check_references(ctx, checks)
    check_unreferenced(ctx, checks)
    check_summary(ctx, checks)
    # make ids unique and deterministic
    seen = Counter()
    out = []
    for c in sorted(checks, key=lambda c: (c.id, c.target, c.detail)):
        seen[c.id] += 1
        if seen[c.id] > 1:
            c.id = f"{c.id}#{seen[c.id]}"
        out.append(c)
    return out, ctx


def run(repo: Path = REPO) -> list[Check]:
    return analyse(repo)[0]


def patch_csv(repo: Path) -> str:
    _, ctx = analyse(repo)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["file", "key", "field", "current", "suggested", "reason"])
    for row in sorted(set(ctx.patches)):
        w.writerow(row)
    return buf.getvalue()


def main(argv: list[str]) -> int:
    if "--write-patches" in argv:
        p = REPO / PATCH_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(patch_csv(REPO), encoding="utf-8")
        print(f"wrote {PATCH_REL}")
    checks = run(REPO)
    print(f"{SUITE}: {counts(checks)}")
    for ch in checks:
        if ch.status in (FAIL, WARN):
            print(f"  {ch.status.upper():4} {ch.id}: {ch.detail[:220]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
