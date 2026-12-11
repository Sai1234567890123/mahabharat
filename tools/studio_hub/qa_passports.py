"""QA validator (b): character passports and verbatim descriptors in frame prompts.

Read-only and deterministic. Exposes SUITE, TITLE and run(repo) -> list[Check].

Conventions inferred (Dec 2026) from studio/cast/*/passport.md and
studio/episodes/**/frame_prompts.md:

* A passport's lock text is the prose under its "## Descriptor" heading (the @-format adds
  "(paste verbatim, never shorten)"; the "Character Passport:" format just says "## Descriptor").
  It runs until the first bullet, heading, table or rule. Legacy passports under archive/ use
  "descriptor (paste verbatim, never shorten):" plus a code fence; they are reported as SKIP.
* frame_prompts.md: one "## <SHOT> (<n> s)" section per shot, a fenced prompt inside it, and one
  line "@handle: <descriptor>" per character, pasted verbatim. The header of each file says
  "Each prompt = global style + passport descriptors verbatim + ...".
* Which characters a prompt must carry comes from the sibling shots.json "chars" list for that
  shot id. Comparison normalises whitespace only.
* Status: the passport's H1 says LOCKED / draft / NOT USED; "**Approved:**" in the body counts
  as approved. Draft = WARN; no status at all = WARN.
"""
from __future__ import annotations

import difflib
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

try:
    from .qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel, counts
except ImportError:  # pragma: no cover
    from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel, counts

SUITE = "b_passports"
TITLE = "Character passports + verbatim descriptors in frame prompts"

PRUNE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
LEGACY_PREFIXES = ("archive/", "preproduction/")
CAST_DIR = "studio/cast"
NEAR_MATCH = 0.85

DESC_HEAD = re.compile(r"^#{2,4}\s*descriptor\b(.*)$", re.I)
LEGACY_DESC = re.compile(r"^descriptor\b[^:]*:\s*$", re.I)
H2 = re.compile(r"^##\s+(.+?)\s*$")
BOLD_KEY = re.compile(r"^\s*[-*]\s+\*\*([^*]+?):?\*\*")
DESC_LINE = re.compile(r"^@([a-z][a-z0-9_]*):\s*(.*)$")
PROMPT_HEAD = re.compile(r"^##\s+([A-Z]+\d+[a-z]?)\b(?:\s*\((\d+(?:\.\d+)?)\s*s\))?")
HANDLE = re.compile(r"(?<![\w@])@([a-z][a-z0-9_]*)")


def _cid(*parts: str) -> str:
    return "/".join([SUITE, *parts])


def norm_ws(s: str) -> str:
    return " ".join(s.split())


def token_ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()


def _walk(repo: Path, name: str) -> list[Path]:
    out = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in PRUNE_DIRS)
        if name in files:
            out.append(Path(root) / name)
    return sorted(out, key=lambda p: rel(repo, p))


def _is_legacy(relpath: str) -> bool:
    return relpath.startswith(LEGACY_PREFIXES)


# ---- passports --------------------------------------------------------------------------------

def _norm_key(k: str) -> str:
    k = k.strip().rstrip(":").lower()
    if "costume" in k:
        return "costume"
    if k.startswith("change "):
        return "change"
    return re.sub(r"s$", "", k)


def _norm_section(h: str) -> str:
    return re.sub(r"\s*\(.*?\)\s*", " ", h).strip().lower()


def parse_passport(text: str) -> dict:
    lines = text.splitlines()
    h1 = next((ln for ln in lines if ln.startswith("# ")), "")
    info = {"h1": h1, "descriptor": "", "desc_line": None, "verbatim_marked": False,
            "sections": [], "keys": [], "key_lines": {}, "status": "unmarked", "family": "other", "variant_of": None}
    if h1.startswith("# @"):
        info["family"] = "at"
    elif re.match(r"#\s+character passport", h1, re.I):
        info["family"] = "character"
    m = re.search(r"variant of @([a-z][a-z0-9_]*)", h1)
    if m:
        info["variant_of"] = m.group(1)
    up = h1.upper()
    if "NOT USED" in up:
        info["status"] = "unused"
    elif "LOCKED" in up:
        info["status"] = "locked"
    elif "DRAFT" in up:
        info["status"] = "draft"
    elif re.search(r"^\s*[-*]\s+\*\*approved:?\*\*", text, re.I | re.M):
        info["status"] = "approved"
    for n_ln, ln in enumerate(lines, 1):
        mh = H2.match(ln)
        if mh and not ln.startswith("###"):
            info["sections"].append(_norm_section(mh.group(1)))
        mk = BOLD_KEY.match(ln)
        if mk:
            info["keys"].append(_norm_key(mk.group(1)))
            info["key_lines"].setdefault(_norm_key(mk.group(1)), n_ln)
    # descriptor block
    start = None
    for i, ln in enumerate(lines):
        md = DESC_HEAD.match(ln)
        if md:
            start, info["verbatim_marked"] = i + 1, "verbatim" in md.group(1).lower()
            break
        if LEGACY_DESC.match(ln):
            start, info["verbatim_marked"] = i + 1, "verbatim" in ln.lower()
            break
    if start is not None:
        paras, cur, in_fence, first_line = [], [], False, None
        for j in range(start, len(lines)):
            ln = lines[j]
            st = ln.strip()
            if st.startswith("```"):
                if in_fence:
                    break
                in_fence = True
                continue
            if in_fence:
                if st:
                    cur.append(st)
                    first_line = first_line if first_line is not None else j + 1
                continue
            if not st:
                if cur:
                    paras.append(" ".join(cur))
                    cur = []
                continue
            if st.startswith(("#", "-", "* ", "|", "---", "**", ">")) or re.match(r"^\d+\.\s", st):
                break
            cur.append(st)
            first_line = first_line if first_line is not None else j + 1
        if cur:
            paras.append(" ".join(cur))
        info["descriptor"] = norm_ws(" ".join(paras))
        info["desc_line"] = first_line
    return info


def load_passports(repo: Path) -> dict[str, dict]:
    out = {}
    cast = repo / CAST_DIR
    if not cast.is_dir():
        return out
    for d in sorted(cast.iterdir()):
        p = d / "passport.md"
        if d.is_dir() and p.is_file():
            info = parse_passport(p.read_text(encoding="utf-8"))
            info["path"] = rel(repo, p)
            out[d.name] = info
    return out


def _pipeline_drafts(repo: Path) -> dict[str, int]:
    """handle -> line of studio/pipeline.md that lists it among the draft passports."""
    p = repo / "studio" / "pipeline.md"
    if not p.is_file():
        return {}
    out = {}
    for n, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if "draft passport" in ln.lower():
            seg = ln[ln.lower().index("draft passport"):]
            seg = seg.split("|", 1)[0]
            for h in re.findall(r"`([a-z][a-z0-9_]*)`", seg):
                out.setdefault(h, n)
    return out


def check_passports(repo: Path, passports: dict[str, dict]) -> list[Check]:
    out = []
    fam_members = defaultdict(list)
    for h, info in passports.items():
        fam_members[info["family"]].append(h)
    fam_req = {}
    for fam, members in fam_members.items():
        n = len(members)
        if fam == "other" or n < 3:
            fam_req[fam] = (set(), set())
            continue
        sc = Counter(s for h in members for s in set(passports[h]["sections"]))
        kc = Counter(k for h in members for k in set(passports[h]["keys"]))
        fam_req[fam] = ({s for s, c in sc.items() if c * 2 > n and s != "descriptor"},
                        {k for k, c in kc.items() if c * 2 > n})
    drafts_in_pipeline = _pipeline_drafts(repo)
    for h, info in sorted(passports.items()):
        path = info["path"]
        # descriptor block
        cid = _cid("cast", h, "descriptor")
        if not info["descriptor"]:
            out.append(Check(SUITE, cid, path, "passport has a descriptor block", FAIL,
                             "no '## Descriptor' block with prose found"))
        else:
            words = len(info["descriptor"].split())
            note = f"{words} words" + ("" if info["verbatim_marked"] else "; heading does not say 'paste verbatim'")
            out.append(Check(SUITE, cid, path, "passport has a descriptor block", PASS, note))
        # structure vs family majority
        cid = _cid("cast", h, "structure")
        req_s, req_k = fam_req.get(info["family"], (set(), set()))
        if not req_s and not req_k:
            out.append(Check(SUITE, cid, path, "passport structure matches its format", PASS,
                             f"format '{info['family']}' has {len(fam_members[info['family']])} member(s); only the descriptor is required"))
        else:
            miss_s = sorted(req_s - set(info["sections"]))
            miss_k = sorted(req_k - set(info["keys"]))
            inherited = []
            parent = passports.get(info["variant_of"] or "")
            if parent:
                inherited = [k for k in miss_k if k in parent["keys"]]
                miss_k = [k for k in miss_k if k not in inherited]
            fam_name = {"at": "@handle passport", "character": "Character Passport"}.get(info["family"], info["family"])
            if miss_s or miss_k:
                parts = []
                if miss_s:
                    parts.append("missing sections: " + ", ".join(miss_s))
                if miss_k:
                    exs = []
                    for k in miss_k:
                        have = sorted(m for m in fam_members[info["family"]] if k in passports[m]["key_lines"])
                        if have:
                            ex = passports[have[0]]
                            exs.append(f"'- **{k.capitalize()}:** ...' as in {ex['path']} line {ex['key_lines'][k]}"
                                       f" ({len(have)} of {len(fam_members[info['family']])} {fam_name} files have it)")
                    parts.append("missing fields: " + ", ".join(miss_k) + ("; add " + "; ".join(exs) if exs else ""))
                out.append(Check(SUITE, cid, path, "passport structure matches its format", WARN,
                                 f"{'; '.join(parts)} (most {fam_name} files have these; the text is sai's call, "
                                 "so no patch)"))
            else:
                d = f"{fam_name} format"
                if inherited:
                    d += f"; inherits {', '.join(inherited)} from @{info['variant_of']}"
                out.append(Check(SUITE, cid, path, "passport structure matches its format", PASS, d))
        # status
        cid = _cid("cast", h, "status")
        st = info["status"]
        if st in ("locked", "approved"):
            out.append(Check(SUITE, cid, path, "passport status", PASS, st))
        elif st == "draft":
            out.append(Check(SUITE, cid, path, "passport status", WARN, "file marks itself draft: " + info["h1"].lstrip("# ")))
        elif st == "unused":
            out.append(Check(SUITE, cid, path, "passport status", WARN, "file marks itself NOT USED"))
        else:
            extra = (f"; studio/pipeline.md line {drafts_in_pipeline[h]} lists it among the draft passports"
                     if h in drafts_in_pipeline else "")
            out.append(Check(SUITE, cid, path, "passport status", WARN, "no LOCKED/draft/approved status in the file" + extra))
        # H1 handle matches folder (only the @ format names the handle)
        if info["family"] == "at":
            m = re.match(r"#\s+@([a-z][a-z0-9_]*)", info["h1"])
            cid = _cid("cast", h, "handle")
            if m and m.group(1) == h:
                out.append(Check(SUITE, cid, path, "H1 handle matches folder", PASS, "@" + h))
            else:
                out.append(Check(SUITE, cid, path, "H1 handle matches folder", FAIL,
                                 f"H1 names @{m.group(1) if m else '?'} but folder is {h}"))
    return out


# ---- shots.json chars -> passports ------------------------------------------------------------

def load_current_shots(repo: Path) -> dict[str, dict]:
    """relative dir -> {id: shot} for current (non-legacy) shots.json files with chars lists."""
    out = {}
    for p in _walk(repo, "shots.json"):
        r = rel(repo, p)
        if _is_legacy(r):
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            continue
        shots = data.get("shots") if isinstance(data, dict) else None
        if not isinstance(shots, list):
            continue
        out[r.rsplit("/", 1)[0]] = {str(s.get("id")): s for s in shots if isinstance(s, dict) and "id" in s}
    return out


def check_cast_coverage(repo: Path, passports: dict, shots_by_dir: dict) -> list[Check]:
    used: dict[str, list[str]] = defaultdict(list)
    for d, shots in sorted(shots_by_dir.items()):
        for sid, s in sorted(shots.items()):
            for c in s.get("chars") or []:
                if isinstance(c, str):
                    used[c.lstrip("@")].append(f"{d.replace('studio/episodes/', '')}#{sid}")
    out = []
    for h in sorted(used):
        refs = used[h]
        where = ", ".join(refs[:6]) + (f" (+{len(refs) - 6} more)" if len(refs) > 6 else "")
        cid = _cid("cast", h, "exists")
        target = f"{CAST_DIR}/{h}/passport.md"
        if h not in passports:
            out.append(Check(SUITE, cid, target, "every character in shots.json has a passport", FAIL,
                             f"@{h} used in {where} but {target} does not exist"))
        else:
            out.append(Check(SUITE, cid, target, "every character in shots.json has a passport", PASS,
                             f"used in {len(refs)} shot(s)"))
    return out


# ---- frame prompts ----------------------------------------------------------------------------

def parse_frame_prompts(text: str) -> list[dict]:
    """Sections: {id, dur, line (1-based heading line), body: [(lineno, text)] inside the fence}."""
    lines = text.splitlines()
    secs, cur, in_fence = [], None, False
    for i, ln in enumerate(lines, 1):
        m = PROMPT_HEAD.match(ln)
        if m and not in_fence:
            cur = {"id": m.group(1), "dur": float(m.group(2)) if m.group(2) else None, "line": i,
                   "body": [], "fenced": False}
            secs.append(cur)
            continue
        if cur is None:
            continue
        if ln.strip().startswith("```"):
            in_fence = not in_fence
            cur["fenced"] = True
            continue
        if in_fence:
            cur["body"].append((i, ln))
    return secs


def _paragraphs(body: list[tuple[int, str]]) -> list[tuple[int, str]]:
    paras, cur, start = [], [], None
    for ln_no, ln in body + [(None, "")]:
        if ln.strip():
            if not cur:
                start = ln_no
            cur.append(ln.strip())
        elif cur:
            paras.append((start, norm_ws(" ".join(cur))))
            cur = []
    return paras


def _display_names(passports: dict) -> dict[str, set[str]]:
    """First word of each descriptor (e.g. 'Karna') -> handles that carry it."""
    out = defaultdict(set)
    for h, info in passports.items():
        m = re.match(r"([A-Z][a-z]+)", info["descriptor"])
        if m:
            out[m.group(1)].add(h)
    return out


# A name followed by 's usually means a possession ("Karna's chariot"), not the person on screen; these
# nouns after the 's do put the person in frame ("Shalya's shape behind him").
ON_SCREEN_NOUNS = ("shape", "silhouette", "figure", "face", "faces", "hand", "hands", "arm", "arms", "eyes",
                   "back", "head", "body", "profile", "shadow", "outline", "feet", "shoulder", "shoulders")


def named_on_screen(text: str, names: dict[str, set[str]], known: set[str]) -> list[tuple[str, list[str]]]:
    """Display names (first word of a passport descriptor) that put a character on screen in `text`,
    skipping names whose handles are already in `known`. Returns [(name, sorted handles)]."""
    out = []
    nouns = "|".join(ON_SCREEN_NOUNS)
    for nm, hs in sorted(names.items()):
        if hs & known:
            continue
        pat = rf"\b{re.escape(nm)}\b(?:(?!['’]s\b)|['’]s\s+(?:{nouns})\b)"
        if re.search(pat, text):
            out.append((nm, sorted(hs)))
    return out


def _file_patch(relpath: str, lines: list[str], line_no: int, new: str, insert: bool) -> str:
    """Unified diff (3 lines of context) that replaces line `line_no` (1-based) with `new`, or
    inserts a blank line and `new` after it."""
    if insert:
        after = lines[:line_no] + ["", new] + lines[line_no:]
    else:
        after = lines[:line_no - 1] + [new] + lines[line_no:]
    return "\n".join(difflib.unified_diff(lines, after, f"a/{relpath}", f"b/{relpath}", n=3, lineterm="")) + "\n"


def check_frame_prompts(repo: Path, passports: dict, shots_by_dir: dict) -> list[Check]:
    out = []
    names = _display_names(passports)
    for p in _walk(repo, "frame_prompts.md"):
        relpath = rel(repo, p)
        folder = relpath.rsplit("/", 1)[0]
        key = folder.replace("studio/episodes/", "")
        if _is_legacy(relpath):
            out.append(Check(SUITE, _cid(key, "_file", "legacy"), relpath, "legacy frame prompts", SKIP,
                             "legacy folder; not validated"))
            continue
        text = p.read_text(encoding="utf-8")
        all_lines = text.splitlines()
        secs = parse_frame_prompts(text)
        shots = shots_by_dir.get(folder)
        if not secs:
            out.append(Check(SUITE, _cid(key, "_file", "sections"), relpath, "frame prompts parse", SKIP,
                             "no '## <SHOT> (<n> s)' sections found; convention not recognised"))
            continue
        # file-level: sections vs shots.json
        cid = _cid(key, "_file", "coverage")
        if shots is None:
            out.append(Check(SUITE, cid, relpath, "one prompt per shot in shots.json", SKIP,
                             "no sibling shots.json; cast taken from @handles in each prompt"))
        else:
            sec_ids = [s["id"] for s in secs]
            missing = sorted(set(shots) - set(sec_ids))
            extra = sorted(set(sec_ids) - set(shots))
            dups = sorted(i for i, c in Counter(sec_ids).items() if c > 1)
            bad_dur = sorted(f"{s['id']} ({s['dur']:g} s vs dur {shots[s['id']].get('dur')})" for s in secs
                             if s["id"] in shots and s["dur"] is not None
                             and isinstance(shots[s["id"]].get("dur"), (int, float))
                             and abs(s["dur"] - shots[s["id"]]["dur"]) > 1e-9)
            probs = []
            if missing:
                probs.append("no prompt for: " + ", ".join(missing))
            if extra:
                probs.append("prompt for unknown shot: " + ", ".join(extra))
            if dups:
                probs.append("duplicate sections: " + ", ".join(dups))
            if bad_dur:
                probs.append("heading length differs from shots.json: " + ", ".join(bad_dur))
            out.append(Check(SUITE, cid, relpath, "one prompt per shot in shots.json", WARN if probs else PASS,
                             "; ".join(probs) if probs else f"{len(secs)} prompts"))
        # the prompt should carry the shot's frame text from shots.json (drift between the two files)
        frame_checks = []
        if shots is not None:
            for s in secs:
                shot = shots.get(s["id"])
                if not s["fenced"] or not shot or not isinstance(shot.get("frame"), str) or not shot["frame"].strip():
                    continue
                want = norm_ws(shot["frame"])
                body = norm_ws(" ".join(t for _, t in s["body"]))
                cid = _cid(key, s["id"], "_frame")
                nm = "prompt carries the shots.json frame text"
                if want in body:
                    frame_checks.append(Check(SUITE, cid, f"{relpath}#{s['id']}", nm, PASS))
                    continue
                cands = [(token_ratio(t, want), n, t) for n, t in _paragraphs(s["body"]) if not DESC_LINE.match(t)]
                best = max(cands, default=(0.0, None, ""))
                patch = ""
                if best[1] is not None and best[0] >= 0.5 and "\n" not in shot["frame"]:
                    para_len = 1
                    while best[1] - 1 + para_len < len(all_lines) and all_lines[best[1] - 1 + para_len].strip():
                        para_len += 1
                    if para_len == 1:
                        patch = _file_patch(relpath, all_lines, best[1], want, insert=False)
                frame_checks.append(Check(SUITE, cid, f"{relpath}#{s['id']}", nm, WARN,
                                          f"frame text from {folder}/shots.json not found in the prompt "
                                          f"(closest paragraph similarity {best[0]:.2f})", patch))
        out += frame_checks
        # boilerplate paragraphs (shared by >= half the sections) are not scanned for name mentions
        para_count = Counter()
        sec_paras = {}
        for s in secs:
            ps = _paragraphs(s["body"])
            sec_paras[s["id"]] = ps
            para_count.update(set(t for _, t in ps))
        shared = {t for t, c in para_count.items() if c >= 2 and c * 2 >= len(secs)}
        seen_ids = Counter()
        for s in secs:
            seen_ids[s["id"]] += 1
            sid = s["id"] if seen_ids[s["id"]] == 1 else f"{s['id']}~{seen_ids[s['id']]}"
            target = f"{relpath}#{sid}"
            if not s["fenced"]:
                out.append(Check(SUITE, _cid(key, sid, "_prompt"), target, "prompt is fenced", SKIP,
                                 "no fenced prompt block in this section"))
                continue
            pasted = {}
            for ln_no, ln in s["body"]:
                m = DESC_LINE.match(ln.strip())
                if m:
                    pasted.setdefault(m.group(1), (ln_no, ln, norm_ws(m.group(2))))
            prose = [(n, t) for n, t in sec_paras[s["id"]] if not DESC_LINE.match(t) and t not in shared]
            prose_text = " ".join(t for _, t in prose)
            mentioned = set(HANDLE.findall(prose_text))
            shot = shots.get(s["id"]) if shots is not None else None
            if shot is not None:
                expected = {c.lstrip("@") for c in shot.get("chars") or [] if isinstance(c, str)}
                source = "shots.json chars"
            else:
                expected = set(pasted) | mentioned
                source = "@handles in the prompt"
            # Characters the shots.json frame text itself puts on screen without listing them in chars are
            # reported once, by suite a (a_shots/<key>/<shot>/chars, with the chars patch). Here they only
            # count as a note, so one omission is not counted twice.
            a_ref = f"a_shots/{key}/{s['id']}/chars"
            shot_frame = str(shot.get("frame") or "") if shot is not None else ""
            in_shot_frame = set(HANDLE.findall(shot_frame)) | {
                hs[0] for _, hs in named_on_screen(shot_frame, names, expected) if len(hs) == 1}
            # cast consistency
            probs, notes = [], []
            extra_pasted = sorted(set(pasted) - expected)
            if extra_pasted:
                probs.append("descriptor pasted but not in " + source + ": " + ", ".join("@" + h for h in extra_pasted))
            unlisted_mentions = sorted(mentioned - expected)
            own = [h for h in unlisted_mentions if h not in in_shot_frame]
            dup = [h for h in unlisted_mentions if h in in_shot_frame]
            if own:
                probs.append("@-mentioned in the prompt (so on screen) but not in " + source + ": "
                             + ", ".join("@" + h for h in own))
            named_hits = named_on_screen(prose_text, names, set(pasted) | expected | mentioned)
            named_own = [(nm, hs) for nm, hs in named_hits if not (len(hs) == 1 and hs[0] in in_shot_frame)]
            dup += [hs[0] for nm, hs in named_hits if len(hs) == 1 and hs[0] in in_shot_frame]
            if named_own:
                probs.append("named in the prompt without a pasted descriptor: "
                             + ", ".join(f"{nm} (@{'/@'.join(hs)})" for nm, hs in named_own))
            if dup:
                notes.append("on screen but not in shots.json chars: " + ", ".join("@" + h for h in sorted(set(dup)))
                             + f" (reported once, by {a_ref}; descriptor checked below)")
            cast_patch = ""
            if shot is not None and own:
                cur = [c for c in shot.get("chars") or [] if isinstance(c, str)]
                new_chars = cur + ["@" + h for h in own]
                cast_patch = (f"# {folder}/shots.json: shot {s['id']}\n"
                              f"-  \"chars\": {json.dumps(cur, ensure_ascii=False)},\n"
                              f"+  \"chars\": {json.dumps(new_chars, ensure_ascii=False)},")
            ok_text = ", ".join("@" + h for h in sorted(expected)) or "no characters"
            out.append(Check(SUITE, _cid(key, sid, "_cast"), target, "prompt cast matches the shot", WARN if probs else PASS,
                             "; ".join(probs + notes) if probs else "; ".join([ok_text] + notes), cast_patch))
            named_single = {hs[0] for _, hs in named_hits if len(hs) == 1}
            # verbatim descriptors: everyone in the cast, everyone @-mentioned (on screen), everyone pasted,
            # and (as WARN, since a plain name is a heuristic) everyone named in the prose
            for h in sorted(expected | mentioned | set(pasted) | named_single):
                cid = _cid(key, sid, h)
                name = "passport descriptor pasted verbatim"
                info = passports.get(h)
                if info is None:
                    out.append(Check(SUITE, cid, target, name, SKIP, f"no passport for @{h} (see cast/{h}/exists)"))
                    continue
                want = info["descriptor"]
                if not want:
                    out.append(Check(SUITE, cid, target, name, SKIP, f"{info['path']} has no descriptor block"))
                    continue
                want_line = f"@{h}: {want}"
                if h in pasted:
                    ln_no, raw, got = pasted[h]
                    if got == want:
                        out.append(Check(SUITE, cid, target, name, PASS, f"exact ({len(want.split())} words)"))
                        continue
                    r = token_ratio(got, want)
                    kind = "near-match" if r >= NEAR_MATCH else "different text"
                    out.append(Check(SUITE, cid, target, name, FAIL,
                                     f"{kind} to {info['path']} (token similarity {r:.2f}) at line {ln_no}",
                                     _file_patch(relpath, all_lines, ln_no, want_line, insert=False)))
                    continue
                # not on an @handle line: maybe pasted bare, or paraphrased in prose
                body_norm = norm_ws(" ".join(t for _, t in s["body"]))
                if want in body_norm:
                    out.append(Check(SUITE, cid, target, name, PASS, "exact, but without the '@handle:' prefix"))
                    continue
                best = max(((token_ratio(t, want), n, t) for n, t in sec_paras[s["id"]]), default=(0.0, None, ""))
                if best[0] >= NEAR_MATCH and best[1] is not None:
                    out.append(Check(SUITE, cid, target, name, FAIL,
                                     f"near-match without '@handle:' prefix (token similarity {best[0]:.2f}) at line {best[1]}",
                                     _file_patch(relpath, all_lines, best[1], want_line, insert=False)))
                    continue
                anchor_no = max((v[0] for v in pasted.values()), default=None)
                if anchor_no is None:
                    paras = sec_paras[s["id"]]
                    anchor_no = paras[0][0] if paras else (s["body"][0][0] if s["body"] else s["line"])
                    # anchor at the last line of the first paragraph
                    k = anchor_no
                    while k < len(all_lines) and all_lines[k].strip() and not all_lines[k].strip().startswith("```"):
                        k += 1
                    anchor_no = k
                if h in expected:
                    why, st = source, FAIL
                elif h in mentioned:
                    why, st = "the prompt text (@-mentioned, so on screen)", FAIL
                else:
                    nm = next(n for n, hs in named_hits if hs == [h])
                    why, st = f"the prompt text by name ('{nm}', so likely on screen)", WARN
                where = f"paste the line '@{h}: <descriptor>' after line {anchor_no} of {relpath}, text verbatim from {info['path']}"
                if info.get("desc_line"):
                    where += f" line {info['desc_line']}"
                out.append(Check(SUITE, cid, target, name, st,
                                 f"@{h} is in {why} but its {len(want.split())}-word descriptor is not in the prompt; {where}",
                                 _file_patch(relpath, all_lines, anchor_no, want_line, insert=True)))
    return out


def run(repo: Path = REPO) -> list[Check]:
    repo = Path(repo)
    out: list[Check] = []
    passports = load_passports(repo)
    for p in _walk(repo, "passport.md"):
        r = rel(repo, p)
        if not r.startswith(CAST_DIR + "/") or len(r.split("/")) != 4:
            reason = "legacy cast folder" if _is_legacy(r) else "outside studio/cast/<handle>/"
            out.append(Check(SUITE, _cid("legacy", r.rsplit("/", 1)[0].replace("/", "_")), r,
                             "legacy passport", SKIP, reason + "; not validated"))
    if not passports:
        out.append(Check(SUITE, _cid("cast", "_none"), CAST_DIR, "passports exist", SKIP,
                         f"no {CAST_DIR}/*/passport.md found"))
    out += check_passports(repo, passports)
    shots_by_dir = load_current_shots(repo)
    out += check_cast_coverage(repo, passports, shots_by_dir)
    out += check_frame_prompts(repo, passports, shots_by_dir)
    seen: dict[str, int] = {}
    for c in out:
        if c.id in seen:
            seen[c.id] += 1
            c.id = f"{c.id}~{seen[c.id]}"
        else:
            seen[c.id] = 0
    return sorted(out, key=lambda c: c.id)


if __name__ == "__main__":  # pragma: no cover
    res = run(REPO)
    print(counts(res))
    for c in res:
        if c.status in (FAIL, WARN, SKIP):
            print(f"{c.status.upper():4} {c.id}: {c.detail}")
