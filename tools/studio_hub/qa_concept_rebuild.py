"""QA validator (g): static checks on studio/tools/blender/concept_rebuild/ (targets + specs).

Read-only and deterministic. Exposes SUITE, TITLE and run(repo) -> list[Check].

Nothing here imports or executes targets.py or a spec: both need Blender (bpy, mathutils) and
the Task 1 team edits the folder today. Files are parsed with ast; CHECKLIST / VISUAL /
TARGET_CELL are evaluated only when they are literals (dict(...) calls with literal keyword
arguments count as literals).

Conventions, from AGENT_BRIEF.md and targets.py (Dec 2026):

  targets      every row of 03_concepts.csv (CON-xxxx, 16:9) then every row of
               07_deep_style_matrix.csv (REF-xxxx, 9:16), as targets.build_targets() reads them;
               the brief states the totals ("722 targets: 392 concepts ... and 330 reels").
  agents       AGENTS = 5 in targets.py; target i of n in each kind goes to agent i*AGENTS//n + 1.
  specs/ID.py  TITLE, TARGET_CELL = (row, col), CHECKLIST of 5-8 dict items, each with "item" and
               "src" (description, camera, lighting, vfx, animation, assets, style, palette; "a / b"
               names two) and one way to judge it: tags + min (+ where), cam, or visual=True;
               VISUAL = {index: "pass|partial|fail: reason"} for every visual item (0-based);
               def build(k).
  specs/_agentN.py  helpers for agent N; a spec should import only its own agent's helper.
"""
from __future__ import annotations

import ast
import csv
import re
from collections import Counter
from pathlib import Path

try:
    from .qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel
except ImportError:  # pragma: no cover
    from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO, rel

SUITE = "g_concept_rebuild"
TITLE = "concept rebuild targets + specs (static ast checks)"

ROOT = "studio/tools/blender/concept_rebuild"
LIB = "studio/refs/library"
DEFAULT_SRC = {"description", "camera", "lighting", "vfx", "animation", "assets", "style", "palette"}
DEFAULT_TOTALS = (722, 392, 330)
ID_RE = re.compile(r"(CON|REF)-\d{4}")
VISUAL_RE = re.compile(r"^(pass|partial|fail)\s*:\s*\S")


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


class NotLiteral(ValueError):
    pass


def lit(node):
    """ast.literal_eval plus dict(k=v) calls and set()/tuple() of literals."""
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict" and not node.args:
        out = {}
        for kw in node.keywords:
            if kw.arg is None:
                raise NotLiteral("**kwargs")
            out[kw.arg] = lit(kw.value)
        return out
    if isinstance(node, ast.List):
        return [lit(e) for e in node.elts]
    if isinstance(node, ast.Tuple):
        return tuple(lit(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        if any(k is None for k in node.keys):
            raise NotLiteral("** in dict")
        return {lit(k): lit(v) for k, v in zip(node.keys, node.values)}
    try:
        return ast.literal_eval(node)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError) as e:
        raise NotLiteral(type(node).__name__) from e


def module_info(text: str) -> dict:
    """Top-level assignments (as ast nodes), functions (name -> ast.FunctionDef), imports."""
    tree = ast.parse(text)
    assigns, funcs, imports = {}, {}, set()
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    assigns[t.id] = n.value
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            assigns[n.target.id] = n.value
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs[n.name] = n
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imports.update(a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            imports.add(n.module.split(".")[0])
    return {"assigns": assigns, "funcs": funcs, "imports": imports, "doc": ast.get_docstring(tree) or ""}


def _csv_col(path: Path, col: str):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return [r.get(col, "") for r in csv.DictReader(f)]
    except (OSError, UnicodeDecodeError, csv.Error):
        return None


def brief_rules(brief: str) -> dict:
    """Totals and allowed src fields as the brief states them (defaults when it does not)."""
    out = {"totals": None, "src": set(DEFAULT_SRC), "src_from_brief": False, "items": (5, 8)}
    m = re.search(r"(\d+)\s+targets:\s*(\d+)\s+concepts.*?(\d+)\s+reels", brief, re.S)
    if m:
        out["totals"] = tuple(int(x) for x in m.groups())
    m = re.search(r"`src`\s+naming the field\s*\(([^)]*)\)", brief, re.S)
    if m:
        words = {w.strip() for w in m.group(1).replace("\n", " ").split(",") if w.strip()}
        if words:
            out["src"], out["src_from_brief"] = words, True
    m = re.search(r"CHECKLIST`?:\s*(\d+)\s+to\s+(\d+)\s+items", brief)
    if m:
        out["items"] = (int(m.group(1)), int(m.group(2)))
    return out


def targets_model(repo: Path, root: Path, checks: list):
    """Rebuild the target list the way targets.build_targets() does, from the CSVs it names."""
    tp = root / "targets.py"
    target = rel(repo, tp) if tp.exists() else f"{ROOT}/targets.py"
    if not tp.exists():
        checks.append(Check(SUITE, _cid("targets", "parse"), target, "targets.py present and parses", SKIP,
                            "targets.py not found; target checks not run"))
        return None, None
    try:
        info = module_info(_read(tp))
    except SyntaxError as e:
        checks.append(Check(SUITE, _cid("targets", "parse"), target, "targets.py present and parses", FAIL,
                            f"SyntaxError line {e.lineno}: {e.msg}"))
        return None, None
    checks.append(Check(SUITE, _cid("targets", "parse"), target, "targets.py present and parses", PASS,
                        f"{len(info['funcs'])} functions"))
    agents = None
    try:
        agents = lit(info["assigns"]["AGENTS"]) if "AGENTS" in info["assigns"] else None
    except NotLiteral:
        agents = None
    if not isinstance(agents, int) or agents < 1:
        checks.append(Check(SUITE, _cid("targets", "agents"), target, "AGENTS is a literal positive int", WARN,
                            "AGENTS is not a literal int; agent split not checked"))
        agents = None
    strings = {n.value for n in ast.walk(ast.parse(_read(tp))) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    checks_fields = {x.lower() for x in strings if re.fullmatch(r"[a-z][a-z0-9_]*", x)}
    targets_model.fields = checks_fields
    src03, src07 = "03_concepts.csv" in strings, "07_deep_style_matrix.csv" in strings
    if not (src03 and src07):
        checks.append(Check(SUITE, _cid("targets", "sources"), target, "targets come from 03_concepts.csv + 07_deep_style_matrix.csv",
                            SKIP, "targets.py no longer names both CSVs; cannot rebuild the target list statically"))
        return None, agents
    cons = _csv_col(repo / LIB / "03_concepts.csv", "concept_id")
    reels = _csv_col(repo / LIB / "07_deep_style_matrix.csv", "reference_id")
    if cons is None or reels is None:
        checks.append(Check(SUITE, _cid("targets", "sources"), target, "target CSVs readable", SKIP,
                            "03_concepts.csv or 07_deep_style_matrix.csv missing/unreadable"))
        return None, agents
    tl = [("CON", c) for c in cons] + [("REF", r) for r in reels]
    return tl, agents


def check_targets(repo, root, tl, agents, rules, checks):
    target = f"{ROOT}/targets.py"
    ids = [i for _, i in tl]
    n_con = sum(1 for k, _ in tl if k == "CON")
    n_ref = len(tl) - n_con
    want = rules["totals"] or DEFAULT_TOTALS
    st = PASS if (len(tl), n_con, n_ref) == tuple(want) else FAIL
    checks.append(Check(SUITE, _cid("targets", "totals"), target, f"{want[0]} targets = {want[1]} CON + {want[2]} REF "
                        + ("(AGENT_BRIEF.md)" if rules["totals"] else "(default; brief states no totals)"), st,
                        f"03 + 07 give {len(tl)} targets: {n_con} CON + {n_ref} REF"))
    bad_kind = [i for k, i in tl if not (ID_RE.fullmatch(i) and i.startswith(k))]
    dups = sorted(i for i, n in Counter(ids).items() if n > 1)
    if bad_kind or dups:
        checks.append(Check(SUITE, _cid("targets", "ids"), target, "target ids unique and CON-/REF-dddd", FAIL,
                            (f"malformed: {_sample(bad_kind)}. " if bad_kind else "") + (f"duplicated: {_sample(dups)}" if dups else "")))
    else:
        checks.append(Check(SUITE, _cid("targets", "ids"), target, "target ids unique and CON-/REF-dddd", PASS,
                            f"{len(ids)} unique ids"))


def assign_agents(tl, agents):
    out = {}
    if not agents:
        return out
    for kind in ("CON", "REF"):
        mine = [i for k, i in tl if k == kind]
        for j, i in enumerate(mine):
            out.setdefault(i, j * agents // len(mine) + 1)
    return out


def _items_ok(cl, rules, warns: list) -> list[str]:
    probs = []
    lo, hi = rules["items"]
    if not isinstance(cl, list):
        return [f"CHECKLIST is a {type(cl).__name__}, not a list"]
    if not (lo <= len(cl) <= hi):
        probs.append(f"{len(cl)} items (brief: {lo} to {hi})")
    for i, it in enumerate(cl):
        if not isinstance(it, dict):
            probs.append(f"item {i} is not a dict")
            continue
        if not isinstance(it.get("item"), str) or not it.get("item").strip():
            probs.append(f"item {i}: no 'item' text")
        src = it.get("src")
        if not isinstance(src, str) or not src.strip():
            probs.append(f"item {i}: no 'src'")
        else:
            odd = []
            for tok in re.split(r"[/,+]", re.sub(r"\(.*?\)", "", src)):
                tok = tok.strip().lower()
                if not tok:
                    continue
                first = re.split(r"[\s_]+", tok)[0]
                fields = rules.get("fields", set())
                if first in rules["src"] or tok.replace(" ", "_") in fields or any(f.startswith(first + "_") for f in fields):
                    continue
                odd.append(tok)
            if odd:
                warns.append(f"item {i}: src {src!r} names {', '.join(odd)}, not a brief field "
                             f"({', '.join(sorted(rules['src']))}) or a research column")
        judged = []
        if it.get("visual") is True:
            judged.append("visual")
        if "cam" in it:
            if isinstance(it["cam"], dict) and it["cam"]:
                judged.append("cam")
            else:
                probs.append(f"item {i}: cam is not a non-empty dict")
        if "tags" in it:
            tags = it["tags"]
            if not (isinstance(tags, (list, tuple)) and tags and all(isinstance(t, str) and t for t in tags)):
                probs.append(f"item {i}: tags is not a non-empty list of names")
            elif not isinstance(it.get("min"), (int, float)) or isinstance(it.get("min"), bool):
                probs.append(f"item {i}: tags without a numeric 'min'")
            else:
                judged.append("tags")
        if "where" in it and "tags" not in it:
            probs.append(f"item {i}: 'where' without tags")
        if not judged:
            probs.append(f"item {i}: no way to judge it (tags+min, cam or visual=True)")
    return probs


def check_spec(repo, p: Path, known: set | None, titles: dict, owner: dict, rules, checks) -> dict:
    sid = p.stem
    target = rel(repo, p)
    base = _cid("spec", sid)
    res = {"id": sid, "ok": False}
    try:
        info = module_info(_read(p))
    except SyntaxError as e:
        checks.append(Check(SUITE, base + "/parse", target, "spec parses", FAIL, f"SyntaxError line {e.lineno}: {e.msg}"))
        return res
    if known is None:
        checks.append(Check(SUITE, base + "/known", target, "spec id is a rebuild target", SKIP, "target list unavailable"))
    elif sid not in known:
        checks.append(Check(SUITE, base + "/known", target, "spec id is a rebuild target", FAIL,
                            f"{sid} is not a CON id in 03_concepts.csv or a REF id in 07_deep_style_matrix.csv"))
    else:
        checks.append(Check(SUITE, base + "/known", target, "spec id is a rebuild target", PASS,
                            f"agent {owner.get(sid, '?')}"))
    A = info["assigns"]
    probs, warns = [], []
    # TITLE
    try:
        title = lit(A["TITLE"]) if "TITLE" in A else None
    except NotLiteral:
        title = None
    if not isinstance(title, str) or not title.strip():
        probs.append("TITLE missing or not a literal string")
    # TITLE is the agent's name for the frame; 03 concept_title is a research description, so they are not compared.
    # TARGET_CELL
    try:
        cell = lit(A["TARGET_CELL"]) if "TARGET_CELL" in A else None
    except NotLiteral:
        cell = "?"
    if cell is None:
        probs.append("TARGET_CELL missing")
    elif cell != "?" and not (isinstance(cell, tuple) and len(cell) == 2 and all(isinstance(x, int) and x >= 0 for x in cell)):
        probs.append(f"TARGET_CELL {cell!r} is not (row, col)")
    # build
    b = info["funcs"].get("build")
    if b is None:
        probs.append("no def build(k)")
    else:
        npos = len(b.args.posonlyargs) + len(b.args.args)
        nreq = npos - len(b.args.defaults)
        if not (npos >= 1 and nreq <= 1):
            probs.append(f"build takes {npos} positional args ({nreq} required); build.py calls build(k)")
    # CHECKLIST
    cl = None
    if "CHECKLIST" not in A:
        probs.append("CHECKLIST missing")
    else:
        try:
            cl = lit(A["CHECKLIST"])
        except NotLiteral as e:
            warns.append(f"CHECKLIST is not a literal ({e}); items not checked")
    if cl is not None:
        probs += _items_ok(cl, rules, warns)
    # VISUAL
    if "VISUAL" not in A:
        probs.append("VISUAL missing")
    elif isinstance(cl, list):
        try:
            vis = lit(A["VISUAL"])
        except NotLiteral:
            vis = None
            warns.append("VISUAL is not a literal; not checked")
        if vis is not None:
            if not isinstance(vis, dict):
                probs.append("VISUAL is not a dict")
            else:
                vidx = {i for i, it in enumerate(cl) if isinstance(it, dict) and it.get("visual") is True}
                miss = sorted(vidx - set(vis))
                extra = sorted(k for k in vis if k not in vidx)
                pend = sorted(k for k, v in vis.items() if isinstance(v, str) and v.strip().lower().startswith("pending"))
                miss = sorted(set(miss) | (set(pend) & vidx))
                badv = sorted(k for k, v in vis.items() if k not in pend
                              and not (isinstance(v, str) and VISUAL_RE.match(v.strip().lower())))
                if miss:
                    warns.append(f"visual item(s) {miss} have no VISUAL verdict yet")
                if extra:
                    probs.append(f"VISUAL keys {extra} are not visual=True checklist items (0-based)")
                if badv:
                    probs.append(f"VISUAL {badv} not 'pass|partial|fail: reason'")
    # helper imports
    helpers = sorted(m for m in info["imports"] if re.fullmatch(r"_agent\d+", m))
    own = owner.get(sid)
    foreign = [h for h in helpers if own and h != f"_agent{own}"]
    if foreign:
        warns.append(f"imports {', '.join(foreign)}; the brief puts agent {own}'s helpers in _agent{own}.py")
    name = "spec has TITLE, TARGET_CELL, CHECKLIST (brief's item keys), VISUAL and build(k)"
    if probs:
        checks.append(Check(SUITE, base + "/shape", target, name, FAIL, "; ".join(probs)))
    else:
        checks.append(Check(SUITE, base + "/shape", target, name, PASS,
                            f"{len(cl) if isinstance(cl, list) else '?'} checklist items"))
        res["ok"] = True
    if warns:
        checks.append(Check(SUITE, base + "/advice", target, "spec matches its target and the brief's conventions", WARN,
                            "; ".join(warns)))
    return res


def run(repo: Path = REPO) -> list[Check]:
    repo = Path(repo)
    root = repo / ROOT
    checks: list[Check] = []
    if not root.is_dir():
        return [Check(SUITE, _cid("folder"), ROOT, "concept_rebuild folder present", SKIP, f"{ROOT}/ not found")]
    brief = _read(root / "AGENT_BRIEF.md")
    rules = brief_rules(brief)
    if not brief:
        checks.append(Check(SUITE, _cid("brief"), f"{ROOT}/AGENT_BRIEF.md", "AGENT_BRIEF.md present", WARN,
                            "no brief; default spec rules used"))
    elif not rules["src_from_brief"]:
        checks.append(Check(SUITE, _cid("brief"), f"{ROOT}/AGENT_BRIEF.md", "brief names the checklist src fields", WARN,
                            "src field list not found in the brief; defaults used"))
    targets_model.fields = set()
    tl, agents = targets_model(repo, root, checks)
    rules["fields"] = set(targets_model.fields)
    known = None
    owner = {}
    if tl is not None:
        check_targets(repo, root, tl, agents, rules, checks)
        known = {i for _, i in tl}
        owner = assign_agents(tl, agents)
    titles = {}
    tp = repo / LIB / "03_concepts.csv"
    if tp.exists():
        ids = _csv_col(tp, "concept_id") or []
        tt = _csv_col(tp, "concept_title") or []
        titles = dict(zip(ids, tt))
    specs_dir = root / "specs"
    specs = sorted(p for p in specs_dir.glob("*.py") if not p.stem.startswith("_")) if specs_dir.is_dir() else []
    odd_names = [p.name for p in specs if not ID_RE.fullmatch(p.stem)]
    specs = [p for p in specs if ID_RE.fullmatch(p.stem)]
    if odd_names:
        checks.append(Check(SUITE, _cid("specs", "names"), f"{ROOT}/specs", "spec files are named <target id>.py", WARN,
                            f"not a target id (ignored): {_sample(odd_names)}"))
    results = [check_spec(repo, p, known, titles, owner, rules, checks) for p in specs]
    done = {r["id"] for r in results}
    # agent coverage: who owns which targets and how many specs each has
    if tl is not None and agents:
        for a in range(1, agents + 1):
            mine = [i for _, i in tl if owner.get(i) == a]
            have = [i for i in mine if i in done]
            helper = (specs_dir / f"_agent{a}.py").exists()
            con = sum(1 for i in mine if i.startswith("CON"))
            checks.append(Check(SUITE, _cid("agents", f"agent{a}"), f"{ROOT}/targets.py",
                                f"agent {a}: targets assigned and specs written", PASS,
                                f"{len(mine)} targets ({con} CON {mine[0] if mine else ''}..., {len(mine) - con} REF); "
                                f"{len(have)} specs written; helper _agent{a}.py {'present' if helper else 'absent'}"))
        stray_helpers = sorted(p.name for p in specs_dir.glob("_agent*.py")
                               if not re.fullmatch(r"_agent(\d+)", p.stem) or int(p.stem[6:]) > agents) if specs_dir.is_dir() else []
        if stray_helpers:
            checks.append(Check(SUITE, _cid("agents", "helpers"), f"{ROOT}/specs", "helper files belong to agents 1..AGENTS",
                                WARN, f"no such agent: {', '.join(stray_helpers)}"))
        checks.append(Check(SUITE, _cid("agents", "coverage"), f"{ROOT}/specs", "every target has an owning agent",
                            PASS if len(owner) == len(tl) else FAIL,
                            f"{len(owner)}/{len(tl)} targets assigned to agents 1..{agents}; {len(done)} specs written "
                            f"({sum(r['ok'] for r in results)} pass the shape check)"))
    return sorted(checks, key=lambda c: c.id)


if __name__ == "__main__":  # pragma: no cover
    from qa_common import counts
    cs = run(REPO)
    print(counts(cs))
    for c in cs:
        if c.status != PASS or "/agents/" in c.id or "/targets/" in c.id:
            print(c.status.upper(), c.id, "|", c.detail[:300])
