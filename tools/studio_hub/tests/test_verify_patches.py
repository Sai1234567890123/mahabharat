"""Tests for verify_patches.py (patch appliers, outcome classification) and run_qa's verification section."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import run_qa  # noqa: E402
import verify_patches as vp  # noqa: E402
from qa_common import FAIL, PASS, Check  # noqa: E402


# --------------------------------------------------------------------------- fixtures

DIFF = """--- a/docs/a.md
+++ b/docs/a.md
@@ -3,3 +3,4 @@
 line three
 line four
+inserted
 line five
# a note for a person
"""


def _repo(tmp: Path) -> Path:
    r = tmp / "repo"
    (r / "docs").mkdir(parents=True)
    (r / "docs" / "a.md").write_text("one\ntwo\nline three\nline four\nline five\nsix\n", encoding="utf-8")
    (r / "ep").mkdir()
    (r / "ep" / "shots.json").write_text(json.dumps({"title": "t", "shots": [{"id": "S01"}, {"id": "S02"}]}, indent=1) + "\n")
    (r / "lib").mkdir()
    (r / "lib" / "tags.csv").write_bytes("﻿tag_group,tag,meaning\nCAT,A,first\n".encode("utf-8"))
    (r / "lib" / "refs.csv").write_text("id,cat\n1,A\n2,B\n", encoding="utf-8")
    (r / "src.md").write_text("Source: B08-karna.txt\n", encoding="utf-8")
    (r / "CREDITS.md").write_text("# Credits\n\n## Models, 1\n\n| Title | Author | Source | Licence |\n|---|---|---|---|\n"
                                  "| X | Y | u | CC |\n\n## No credit required\n\nnone\n", encoding="utf-8")
    (r / "big.png").write_bytes(b"\x89PNG" + b"\0" * 100)
    return r


def _suite(tmp_root_checks):
    """A fake QA suite: each rule is (id, predicate(repo) -> bool, patch)."""
    def run(repo: Path):
        out = []
        for cid, ok, patch, target, name in tmp_root_checks:
            good = ok(Path(repo))
            out.append(Check("x", cid, target, name, PASS if good else FAIL, "" if good else "bad", "" if good else patch))
        return out
    return SimpleNamespace(SUITE="x", TITLE="fake", run=run)


def _rules():
    rd = lambda p: (lambda repo: (repo / p).read_text(encoding="utf-8-sig"))  # noqa: E731
    shots = lambda repo: json.loads((repo / "ep/shots.json").read_text())["shots"]  # noqa: E731
    return [
        ("x/diff", lambda repo: "inserted" in rd("docs/a.md")(repo), DIFF, "docs/a.md", "diff rule"),
        ("x/route", lambda repo: shots(repo)[1].get("route") == "3d",
         '# ep/shots.json: add these two keys to shot S02 (see patches)\n{\n "route": "3d",\n "route_note": "n"\n}',
         "ep/shots.json#S02", "route"),
        ("x/still", lambda repo: "never" in rd("src.md")(repo), "src.md:1: replace B08-karna.txt with B01-adi.txt",
         "src.md", "source"),
        ("x/noapply", lambda repo: False, "src.md:1: replace NOT-THERE.txt with B01-adi.txt", "src.md", "bad replace"),
        ("x/prose", lambda repo: False, "add 'white_horse' to HST in build_register.py", "lib", "prose"),
        ("x/tags", lambda repo: "CAT,B," in rd("lib/tags.csv")(repo),
         "CAT,B,<meaning: add if B is real, else retag>", "lib/refs.csv", "'cat' values are CAT tags in tags.csv"),
        ("x/widths", lambda repo: all(len(l.split(",")) == 3 for l in rd("lib/tags.csv")(repo).splitlines()),
         "", "lib/tags.csv", "widths"),
    ]


# --------------------------------------------------------------------------- parsing

def test_parse_kinds():
    assert [o.kind for o in vp.parse_patch(DIFF).ops] == ["diff"]
    assert vp.parse_patch(DIFF).manual == ["a note for a person"]
    p = vp.parse_patch('# a/shots.json: add these two keys to shot S01 (x)\n{"route": "ai"}')
    assert p.ops[0].kind == "shot_merge" and p.ops[0].data == {"S01": {"route": "ai"}}
    p = vp.parse_patch("a/shots.md:7: replace B08-karna.txt with B01-adi.txt\nb.md:2: replace x with y")
    assert [(o.kind, o.path, o.data) for o in p.ops] == [("replace", "a/shots.md", (7, "B08-karna.txt", "B01-adi.txt")),
                                                         ("replace", "b.md", (2, "x", "y"))]
    p = vp.parse_patch("G,T,<m>", {"name": "'c' values are G tags in 06_tag_dictionary.csv", "target": "lib/01.csv"})
    assert p.ops[0].kind == "csv_rows" and p.ops[0].path == "lib/06_tag_dictionary.csv"
    p = vp.parse_patch("# C.md: add a '## Fab assets' table (Title | Author) with:\n| a | b |\n# other.py: change it")
    assert p.ops[0].kind == "md_rows" and p.ops[0].data == {"section": "Fab assets", "rows": ["| a | b |"]}
    assert p.manual == ["other.py: change it"]
    p = vp.parse_patch("add register row HST-x or fix the path")
    assert not p.ops and p.manual
    p = vp.parse_patch('# a/shots.json: add these two keys to shot S01\n{not json')
    assert p.ops[0].kind == "bad"


# --------------------------------------------------------------------------- appliers

def test_diff_with_offset_and_unnumbered_header(tmp_path):
    r = _repo(tmp_path)
    shifted = DIFF.replace("@@ -3,3 +3,4 @@", "@@ -9,3 +9,4 @@")       # wrong line numbers: offset search
    vp.apply_ops(r, vp.parse_patch(shifted).ops)
    assert (r / "docs/a.md").read_text() == "one\ntwo\nline three\nline four\ninserted\nline five\nsix\n"
    r2 = _repo(tmp_path / "b")
    vp.apply_ops(r2, vp.parse_patch(DIFF.replace("@@ -3,3 +3,4 @@", "@@ section 4 @@")).ops)
    assert "inserted" in (r2 / "docs/a.md").read_text()


def test_diff_context_missing_fails(tmp_path):
    r = _repo(tmp_path)
    try:
        vp.apply_ops(r, vp.parse_patch(DIFF.replace(" line four", " line FOUR")).ops)
    except vp.PatchError as e:
        assert "context not found" in str(e)
    else:
        raise AssertionError("expected PatchError")


def test_md_rows_existing_and_new_section(tmp_path):
    r = _repo(tmp_path)
    vp.apply_ops(r, [vp.Op("md_rows", "CREDITS.md", {"section": "Models", "rows": ["| Z | W | v | CC |"]})])
    t = (r / "CREDITS.md").read_text()
    assert "## Models, 2" in t and "| X | Y | u | CC |\n| Z | W | v | CC |" in t
    vp.apply_ops(r, [vp.Op("md_rows", "CREDITS.md", {"section": "Fab", "rows": ["| F | G | f | CC |"]})])
    t = (r / "CREDITS.md").read_text()
    assert t.index("## Fab, 1") < t.index("## No credit required") and "| F | G | f | CC |" in t


def test_csv_rows_keep_bom_and_register_ids(tmp_path):
    r = _repo(tmp_path)
    vp.apply_ops(r, [vp.Op("csv_rows", "lib/tags.csv", ["CAT,B,second"])])
    raw = (r / "lib/tags.csv").read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf") and raw.endswith(b"CAT,B,second\n")
    (r / "reg.csv").write_text("id,name\nA,a1\nA,a2\nA,a3\nB,b\n")
    vp.apply_ops(r, [vp.Op("register_ids", "reg.csv", [("id", "A", "A2"), ("id", "A", "A3")])])
    assert (r / "reg.csv").read_text() == "id,name\nA,a1\nA2,a2\nA3,a3\nB,b\n"
    try:
        vp.apply_ops(r, [vp.Op("register_ids", "reg.csv", [("id", "B", "B2")])])
    except vp.PatchError as e:
        assert "no duplicate" in str(e)
    else:
        raise AssertionError("expected PatchError")


def test_path_escape_refused(tmp_path):
    r = _repo(tmp_path)
    try:
        vp.apply_ops(r, [vp.Op("csv_rows", "../evil.csv", ["a"])])
    except vp.PatchError:
        pass
    else:
        raise AssertionError("expected PatchError")


# --------------------------------------------------------------------------- end to end

def test_verify_outcomes_and_regressions(tmp_path):
    repo = _repo(tmp_path)
    before = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
    suites = [_suite(_rules())]
    res = vp.verify_repo(repo, suites)
    # the real tree is untouched (also the hard-linked binary)
    assert {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()} == before
    out = {e["id"]: e for e in res["patches"]}
    assert out["x/diff"]["outcome"] == vp.FIXED and out["x/diff"]["manual"] == ["a note for a person"]
    assert out["x/route"]["outcome"] == vp.FIXED
    assert out["x/still"]["outcome"] == vp.STILL and out["x/still"]["applied"]
    assert out["x/noapply"]["outcome"] == vp.NOAPPLY and "not on that line" in out["x/noapply"]["error"]
    assert out["x/prose"]["outcome"] == vp.NA
    assert out["x/tags"]["outcome"] == vp.FIXED and out["x/tags"]["regressions"] == ["x/widths"]
    assert res["counts"] == {"fixed": 3, "still_failing": 1, "failed_to_apply": 1, "not_applicable": 1,
                             "regressions": 1, "patches": 6}
    cb = res["combined"]   # only the patches that applied alone go into the combined run
    assert cb["applied"] and cb["fixed"] == ["x/diff", "x/route", "x/tags"] and cb["still_failing"] == ["x/still"]
    assert cb["regressions"] == ["x/widths"]
    # deterministic, no scratch paths
    again = vp.render(vp.verify_repo(repo, suites))
    assert again == vp.render(res) and "verify_patches_" not in again


def test_combined_run_and_bulk_routes(tmp_path):
    repo = _repo(tmp_path)
    rules = [r for r in _rules() if r[0] in ("x/diff", "x/route", "x/tags", "x/widths")]
    (repo / vp.PATCH_DIR_REL).mkdir(parents=True)
    (repo / vp.PATCH_DIR_REL / "shot_routes.json").write_text(json.dumps(
        {"files": {"ep/shots.json": {"S02": {"route": "3d", "route_note": "n"}}}}))
    vp.BULK_TARGETS["shot_routes.json"] = "x"
    try:
        res = vp.verify_repo(repo, [_suite(rules)])
    finally:
        vp.BULK_TARGETS["shot_routes.json"] = "a_shots"
    cb = res["combined"]
    assert cb["applied"] and cb["fixed"] == ["x/diff", "x/route", "x/tags"] and cb["regressions"] == ["x/widths"]
    (bulk,) = res["bulk"]
    assert bulk["outcome"] == vp.STILL and bulk["fixed"] == ["x/route"] and bulk["regressions"] == []


def test_suite_crash_counts_as_regression(tmp_path):
    repo = _repo(tmp_path)

    def run(r):
        if "inserted" in (Path(r) / "docs/a.md").read_text():
            raise ValueError("boom")
        return [Check("y", "y/diff", "docs/a.md", "n", FAIL, "bad", DIFF)]
    res = vp.verify_repo(repo, [SimpleNamespace(SUITE="y", TITLE="t", run=run)])
    (e,) = res["patches"]
    assert e["regressions"] == ["y/_crash"] and e["outcome"] == vp.FIXED   # check vanished with the crash


# --------------------------------------------------------------------------- run_qa report section

def test_run_qa_report_section():
    checks = [Check("a_shots", "a/1", "f", "n", FAIL, "d", "p1"), Check("a_shots", "a/2", "f", "n", FAIL, "d", "p2"),
              Check("a_shots", "a/3", "f", "n", FAIL, "d", "p3"), Check("a_shots", "a/4", "f", "n", PASS)]
    v = {"patches": [{"id": "a/1", "outcome": "fixed", "regressions": []},
                     {"id": "a/2", "outcome": "still_failing", "regressions": ["z/9"], "manual": ["do x"],
                      "detail_after": "still bad"},
                     {"id": "old/gone", "outcome": "fixed"}],
         "bulk": [{"file": "tools/studio_hub/patches/shot_routes.json", "outcome": "fixed", "fixed": ["a/1"],
                   "still_failing": [], "regressions": []}]}
    plain = run_qa.render_report(checks)
    assert "## Patch verification" not in plain and plain == run_qa.render_report(checks, None)
    rep = run_qa.render_report(checks, v)
    sec = rep[rep.index("## Patch verification"):rep.index("## Fix patches")]
    assert "| Fixes its check | 1 |" in sec and "| Applies, check still fails | 1 |" in sec
    assert "| Not verified yet (newer than the verification file) | 1 |" in sec
    assert "regressions): 1: `z/9`" in sec and "needs a manual step: do x" in sec and "still bad" in sec
    assert "`tools/studio_hub/patches/shot_routes.json` | fixed | 1 | 0 | 0 |" in sec
    assert rep == run_qa.render_report(checks, json.loads(json.dumps(v)))


def test_load_verification(tmp_path):
    assert run_qa.load_verification(tmp_path) is None
    p = tmp_path / run_qa.VERIFY_REL
    p.parent.mkdir(parents=True)
    p.write_text("{not json")
    assert run_qa.load_verification(tmp_path) is None
    p.write_text(json.dumps({"patches": []}))
    assert run_qa.load_verification(tmp_path) == {"patches": []}
