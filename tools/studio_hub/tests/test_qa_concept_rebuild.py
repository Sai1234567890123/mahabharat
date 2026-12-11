import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import qa_concept_rebuild as q  # noqa: E402
from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO  # noqa: E402

ROOT = "studio/tools/blender/concept_rebuild"
LIB = "studio/refs/library"

TARGETS_PY = '''AGENTS = 2
def _rows(n):
    return n
def build_targets():
    a = _rows("03_concepts.csv"); b = _rows("07_deep_style_matrix.csv")
    research = ("original_shot_description", "story_purpose", "start_beats")
'''
BRIEF = ("Goal: 4 targets: 2 concepts (CON-xxxx) and 2 reels (REF-xxxx).\n"
         "- `CHECKLIST`: 5 to 8 items, each one thing the research asks for, with `src` naming the field\n"
         "  (description, camera, lighting, vfx, animation, assets, style, palette).\n")


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def items(n=5, visual_at=(3, 4), src="description"):
    out = []
    for i in range(n):
        if i in visual_at:
            out.append(f'    dict(item="look {i}", src="lighting", visual=True),')
        elif i == 1:
            out.append(f'    dict(item="cam {i}", src="camera", cam=dict(lens_max=20)),')
        else:
            out.append(f'    dict(item="thing {i}", src="{src}", tags=["t{i}"], min=0.01, where="left"),')
    return "\n".join(out)


def spec(n=5, visual=None, extra="", cell="(1, 2)", build="def build(k):\n    k.camera()\n", src="description"):
    vis = visual if visual is not None else '{3: "pass: ok", 4: "partial: dim"}'
    return (f'"""spec"""\nimport math\n{extra}TITLE = "A frame"\nCHECKLIST = [\n{items(n, src=src)}\n]\n'
            f"TARGET_CELL = {cell}\nVISUAL = {vis}\n\n\n{build}")


def make(repo):
    write(repo, f"{LIB}/03_concepts.csv", "\ufeffconcept_id,concept_title\nCON-0001,One\nCON-0002,Two\n")
    write(repo, f"{LIB}/07_deep_style_matrix.csv", "reference_id,shortcode\nREF-0001,a\nREF-0002,b\n")
    write(repo, f"{ROOT}/targets.py", TARGETS_PY)
    write(repo, f"{ROOT}/AGENT_BRIEF.md", BRIEF)
    write(repo, f"{ROOT}/specs/CON-0001.py", spec())
    write(repo, f"{ROOT}/specs/_agent1.py", "def helper():\n    pass\n")


def by_id(checks):
    return {c.id: c for c in checks}


def test_clean_folder_passes(tmp_path):
    make(tmp_path)
    res = q.run(tmp_path)
    assert all(isinstance(c, Check) for c in res)
    assert {c.status for c in res} == {PASS}, [(c.id, c.detail) for c in res if c.status != PASS]
    ids = by_id(res)
    assert "4 targets: 2 CON + 2 REF" in ids["g_concept_rebuild/targets/totals"].detail
    assert "agent 1" in ids["g_concept_rebuild/spec/CON-0001/known"].detail
    assert "1 specs written" in ids["g_concept_rebuild/agents/agent1"].detail
    assert res == sorted(res, key=lambda c: c.id)


def test_specs_are_never_executed(tmp_path):
    make(tmp_path)
    write(tmp_path, f"{ROOT}/specs/CON-0002.py", spec(extra="raise SystemExit('executed!')\nimport bpy\n"))
    write(tmp_path, f"{ROOT}/targets.py", TARGETS_PY + "raise SystemExit('executed!')\n")
    ids = by_id(q.run(tmp_path))
    assert ids["g_concept_rebuild/spec/CON-0002/shape"].status == PASS


def test_bad_spec_shapes(tmp_path):
    make(tmp_path)
    write(tmp_path, f"{ROOT}/specs/CON-0002.py", spec(n=9, cell="'x'", build="def build():\n    pass\n",
                                                      visual='{0: "great", 3: "pass: ok", 4: "fail: dark"}'))
    write(tmp_path, f"{ROOT}/specs/REF-0001.py", 'TITLE = "x"\nCHECKLIST = [dict(item="a", src="camera")]\n')
    write(tmp_path, f"{ROOT}/specs/REF-0009.py", spec())
    write(tmp_path, f"{ROOT}/specs/REF-0002.py", "def build(k:\n")
    ids = by_id(q.run(tmp_path))
    d = ids["g_concept_rebuild/spec/CON-0002/shape"].detail
    assert ids["g_concept_rebuild/spec/CON-0002/shape"].status == FAIL
    for frag in ("9 items", "TARGET_CELL", "build takes 0", "VISUAL keys [0]"):
        assert frag in d, (frag, d)
    d = ids["g_concept_rebuild/spec/REF-0001/shape"].detail
    for frag in ("TARGET_CELL missing", "no def build", "VISUAL missing", "no way to judge"):
        assert frag in d, (frag, d)
    assert ids["g_concept_rebuild/spec/REF-0009/known"].status == FAIL
    assert ids["g_concept_rebuild/spec/REF-0002/parse"].status == FAIL


def test_pending_visual_and_foreign_helper_warn(tmp_path):
    make(tmp_path)
    write(tmp_path, f"{ROOT}/specs/CON-0001.py", spec(visual='{3: "pending"}', extra="import _agent2\n", src="story / bogus"))
    c = by_id(q.run(tmp_path))["g_concept_rebuild/spec/CON-0001/advice"]
    assert c.status == WARN
    assert "[3, 4]" in c.detail and "_agent2" in c.detail and "bogus" in c.detail
    assert "story," not in c.detail  # story -> story_purpose, a research column named in targets.py


def test_total_mismatch_and_duplicate_ids(tmp_path):
    make(tmp_path)
    write(tmp_path, f"{LIB}/07_deep_style_matrix.csv", "reference_id,shortcode\nREF-0001,a\nREF-0001,b\nREF-0003,c\n")
    ids = by_id(q.run(tmp_path))
    assert ids["g_concept_rebuild/targets/totals"].status == FAIL
    assert ids["g_concept_rebuild/targets/ids"].status == FAIL


def test_tolerates_any_number_of_specs(tmp_path):
    make(tmp_path)
    (tmp_path / ROOT / "specs/CON-0001.py").unlink()
    res = q.run(tmp_path)
    assert by_id(res)["g_concept_rebuild/agents/coverage"].status == PASS
    assert not [c for c in res if c.status == FAIL]


def test_missing_folder_skips(tmp_path):
    assert [c.status for c in q.run(tmp_path)] == [SKIP]


def test_real_repo_smoke():
    res = q.run(REPO)
    assert res and all(c.suite == "g_concept_rebuild" for c in res)
    assert len({c.id for c in res}) == len(res)
    ids = by_id(res)
    if "g_concept_rebuild/targets/totals" in ids:
        assert "722" in ids["g_concept_rebuild/targets/totals"].name
    assert [c.to_dict() for c in res] == [c.to_dict() for c in q.run(REPO)]
