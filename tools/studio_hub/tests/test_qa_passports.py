import json
import subprocess
import sys
from pathlib import Path

import pytest

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import qa_passports  # noqa: E402
from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO  # noqa: E402

DESC = {
    "arjuna": "Arjuna, Indian warrior-prince and archer in his thirties, dark warm brown skin, lean build, "
              "a tall tiered gold crown with a red gem, a deep green silk sash over a white dhoti, the bow Gandiva.",
    "karna": "Karna, Indian warrior-king and archer in his forties, broad heavy chest, a rounded gold crown "
             "with a sun disc, a saffron-orange dhoti with black borders, the bow Vijaya.",
    "krishna": "Krishna as charioteer, youthful, soft lavender-blue skin, a tall gold crown with one peacock "
               "feather, a crimson and gold dhoti, black leather reins in both hands.",
}


def at_passport(h, status="LOCKED, approved", tell=True):
    keys = "- **Signature items:** x.\n" + ("- **Tell:** y.\n" if tell else "") + "- **Drift check:** z.\n"
    return (f"# @{h} · passport v1 · {status}\n\nIntro.\n\n## Descriptor (paste verbatim, never shorten)\n\n"
            f"{DESC[h]}\n\n{keys}\n## References\n\n- sheet.png\n")


def make_repo(tmp_path, passports=None, chars=None, prompts=None):
    passports = passports if passports is not None else {h: at_passport(h) for h in DESC}
    for h, text in passports.items():
        p = tmp_path / "studio/cast" / h / "passport.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    ep = tmp_path / "studio/episodes/ep_t"
    ep.mkdir(parents=True, exist_ok=True)
    chars = chars if chars is not None else {"A01": ["@arjuna", "@krishna"], "A02": ["@karna"]}
    shots = [{"id": sid, "dur": 4, "chars": c} for sid, c in chars.items()]
    (ep / "shots.json").write_text(json.dumps({"shots": shots}), encoding="utf-8")
    if prompts is None:
        prompts = {sid: [f"@{c.lstrip('@')}: {DESC[c.lstrip('@')]}" for c in cs] for sid, cs in chars.items()}
    body = ["# T: starting-frame prompts", "", "Each prompt = global style + passport descriptors verbatim.", ""]
    for sid, desc_lines in prompts.items():
        body += [f"## {sid} (4 s)", "", "```", "Oil painting style, no text.", ""]
        for d in desc_lines:
            body += [d, ""]
        body += ["Battlefield, late afternoon.", "", f"Frame for {sid}.", "", "No text, 16:9.", "```", ""]
    (ep / "frame_prompts.md").write_text("\n".join(body), encoding="utf-8")
    return tmp_path


def by_id(checks):
    return {c.id: c for c in checks}


def test_clean_repo_all_pass(tmp_path):
    res = qa_passports.run(make_repo(tmp_path))
    assert res and all(isinstance(c, Check) for c in res)
    assert {c.status for c in res} == {PASS}, [(c.id, c.status, c.detail) for c in res if c.status != PASS]
    ids = by_id(res)
    assert ids["b_passports/ep_t/A01/arjuna"].detail.startswith("exact")
    assert res == sorted(res, key=lambda c: c.id)


def test_parse_passport_descriptor_and_status():
    info = qa_passports.parse_passport(at_passport("karna", status="v1 (draft, S1E01)"))
    assert info["descriptor"] == DESC["karna"]
    assert info["status"] == "draft" and info["verbatim_marked"] and info["family"] == "at"
    assert "signature item" in info["keys"] and "references" in info["sections"]


def test_parse_passport_multiline_descriptor_whitespace():
    text = "# @x · passport\n\n## Descriptor\n\nLine one,\n  line   two.\n\n- **Tell:** t\n"
    assert qa_passports.parse_passport(text)["descriptor"] == "Line one, line two."


def test_parse_legacy_fenced_descriptor():
    text = "# @x · passport v1 · DRAFT\n\ndescriptor (paste verbatim, never shorten):\n\n```\nFenced text here.\n```\n"
    info = qa_passports.parse_passport(text)
    assert info["descriptor"] == "Fenced text here." and info["status"] == "draft"


def test_whitespace_only_difference_passes(tmp_path):
    d = DESC["karna"].replace(", ", ",   ")
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}", f"@krishna: {DESC['krishna']}"],
                                 "A02": [f"@karna:  {d}"]})
    assert by_id(qa_passports.run(tmp_path))["b_passports/ep_t/A02/karna"].status == PASS


def test_near_match_fails_with_diff(tmp_path):
    drifted = DESC["karna"].replace("forties", "late thirties")
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}", f"@krishna: {DESC['krishna']}"],
                                 "A02": [f"@karna: {drifted}"]})
    c = by_id(qa_passports.run(tmp_path))["b_passports/ep_t/A02/karna"]
    assert c.status == FAIL and "near-match" in c.detail
    assert "-@karna: " in c.patch and "+@karna: " + DESC["karna"] in c.patch


def test_wrong_descriptor_fails(tmp_path):
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}", f"@krishna: {DESC['krishna']}"],
                                 "A02": ["@karna: a man in a hat."]})
    c = by_id(qa_passports.run(tmp_path))["b_passports/ep_t/A02/karna"]
    assert c.status == FAIL and "different text" in c.detail


def test_missing_descriptor_fails_and_patch_applies(tmp_path):
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}"], "A02": [f"@karna: {DESC['karna']}"]})
    res = qa_passports.run(tmp_path)
    c = by_id(res)["b_passports/ep_t/A01/krishna"]
    assert c.status == FAIL and "not in the prompt" in c.detail
    patch_file = tmp_path / "fix.diff"
    patch_file.write_text(c.patch, encoding="utf-8")
    try:
        r = subprocess.run(["patch", "-p1", "-i", str(patch_file)], cwd=tmp_path, capture_output=True, text=True)
    except FileNotFoundError:
        pytest.skip("patch(1) not installed")
    assert r.returncode == 0, r.stdout + r.stderr
    patch_file.unlink()
    after = by_id(qa_passports.run(tmp_path))
    assert after["b_passports/ep_t/A01/krishna"].status == PASS


def test_missing_descriptor_in_prompt_with_no_descriptors(tmp_path):
    make_repo(tmp_path, prompts={"A01": [], "A02": [f"@karna: {DESC['karna']}"]})
    c = by_id(qa_passports.run(tmp_path))["b_passports/ep_t/A01/arjuna"]
    assert c.status == FAIL and c.patch.count("\n+@arjuna: ") == 1


def test_at_mention_in_prose_requires_descriptor(tmp_path):
    make_repo(tmp_path)
    fp = tmp_path / "studio/episodes/ep_t/frame_prompts.md"
    fp.write_text(fp.read_text(encoding="utf-8").replace("Frame for A02.", "Frame for A02, @krishna watching."),
                  encoding="utf-8")
    ids = by_id(qa_passports.run(tmp_path))
    assert ids["b_passports/ep_t/A02/krishna"].status == FAIL
    cast = ids["b_passports/ep_t/A02/_cast"]
    assert cast.status == WARN and '"@krishna"' in cast.patch


def test_extra_pasted_and_bare_name_warn(tmp_path):
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}", f"@krishna: {DESC['krishna']}"],
                                 "A02": [f"@karna: {DESC['karna']}", f"@arjuna: {DESC['arjuna']}"]})
    fp = tmp_path / "studio/episodes/ep_t/frame_prompts.md"
    fp.write_text(fp.read_text(encoding="utf-8").replace("Frame for A01.", "Frame for A01, Karna far away. Karna's banner."),
                  encoding="utf-8")
    ids = by_id(qa_passports.run(tmp_path))
    assert ids["b_passports/ep_t/A02/_cast"].status == WARN and "@arjuna" in ids["b_passports/ep_t/A02/_cast"].detail
    assert ids["b_passports/ep_t/A02/arjuna"].status == PASS  # still verbatim
    assert ids["b_passports/ep_t/A01/_cast"].status == WARN and "Karna" in ids["b_passports/ep_t/A01/_cast"].detail


def test_shared_boilerplate_names_ignored(tmp_path):
    make_repo(tmp_path)
    fp = tmp_path / "studio/episodes/ep_t/frame_prompts.md"
    fp.write_text(fp.read_text(encoding="utf-8").replace("Battlefield, late afternoon.",
                                                         "Battlefield. Screen direction: Karna on the right."),
                  encoding="utf-8")
    assert by_id(qa_passports.run(tmp_path))["b_passports/ep_t/A01/_cast"].status == PASS


def test_missing_passport_fails_and_prompt_check_skips(tmp_path):
    passports = {h: at_passport(h) for h in ("arjuna", "krishna")}
    make_repo(tmp_path, passports=passports)
    ids = by_id(qa_passports.run(tmp_path))
    assert ids["b_passports/cast/karna/exists"].status == FAIL
    assert ids["b_passports/ep_t/A02/karna"].status == SKIP


def test_draft_and_unmarked_status_warn(tmp_path):
    passports = {"arjuna": at_passport("arjuna", status="v1 (draft, S1E01)"),
                 "krishna": at_passport("krishna"),
                 "karna": at_passport("karna", status="v1")}
    ids = by_id(qa_passports.run(make_repo(tmp_path, passports=passports)))
    assert ids["b_passports/cast/arjuna/status"].status == WARN
    assert ids["b_passports/cast/krishna/status"].status == PASS
    assert ids["b_passports/cast/karna/status"].status == WARN


def test_structure_majority_and_missing_descriptor(tmp_path):
    passports = {"arjuna": at_passport("arjuna", tell=False), "krishna": at_passport("krishna"),
                 "karna": ("# @karna · passport · LOCKED\n\n- **Signature items:** x.\n- **Tell:** y.\n"
                           "- **Drift check:** z.\n\n## References\n\n- x\n")}
    ids = by_id(qa_passports.run(make_repo(tmp_path, passports=passports)))
    s = ids["b_passports/cast/arjuna/structure"]
    assert s.status == WARN and "tell" in s.detail
    assert ids["b_passports/cast/karna/descriptor"].status == FAIL
    assert ids["b_passports/ep_t/A02/karna"].status == SKIP


def test_variant_inherits_fields(tmp_path):
    passports = {h: at_passport(h) for h in DESC}
    passports["arjuna_bare"] = ("# @arjuna_bare · passport v3 · variant of @arjuna · LOCKED\n\n"
                                "## Descriptor (paste verbatim, never shorten)\n\nArjuna, bare head.\n\n"
                                "- **Drift check:** no crown.\n\n## References\n\n- x\n")
    ids = by_id(qa_passports.run(make_repo(tmp_path, passports=passports)))
    s = ids["b_passports/cast/arjuna_bare/structure"]
    assert s.status == PASS and "inherits" in s.detail


def test_handle_mismatch_fails(tmp_path):
    passports = {h: at_passport(h) for h in DESC}
    passports["karna"] = passports["karna"].replace("# @karna", "# @radheya")
    ids = by_id(qa_passports.run(make_repo(tmp_path, passports=passports)))
    assert ids["b_passports/cast/karna/handle"].status == FAIL


def test_prompt_coverage_warns(tmp_path):
    make_repo(tmp_path, prompts={"A01": [f"@arjuna: {DESC['arjuna']}", f"@krishna: {DESC['krishna']}"]})
    c = by_id(qa_passports.run(tmp_path))["b_passports/ep_t/_file/coverage"]
    assert c.status == WARN and "A02" in c.detail


def test_legacy_passports_skipped(tmp_path):
    make_repo(tmp_path)
    p = tmp_path / "archive/cut/cast/arjuna/passport.md"
    p.parent.mkdir(parents=True)
    p.write_text("# @arjuna · passport v1 · DRAFT\n", encoding="utf-8")
    res = qa_passports.run(tmp_path)
    legacy = [c for c in res if c.target.startswith("archive/")]
    assert len(legacy) == 1 and legacy[0].status == SKIP


def test_no_cast_skips(tmp_path):
    res = qa_passports.run(tmp_path)
    assert [c.status for c in res] == [SKIP]


def test_real_repo_smoke():
    res = qa_passports.run(REPO)
    assert res and all(isinstance(c, Check) and c.suite == "b_passports" for c in res)
    assert all(c.status in (PASS, FAIL, WARN, SKIP) for c in res)
    assert len({c.id for c in res}) == len(res)
    assert [c.to_dict() for c in res] == [c.to_dict() for c in qa_passports.run(REPO)]


def test_frame_text_drift_warns(tmp_path):
    make_repo(tmp_path)
    sj = tmp_path / "studio/episodes/ep_t/shots.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    data["shots"][0]["frame"] = "Frame for A01."
    data["shots"][1]["frame"] = "Frame for A02 at dusk."
    sj.write_text(json.dumps(data), encoding="utf-8")
    ids = by_id(qa_passports.run(tmp_path))
    assert ids["b_passports/ep_t/A01/_frame"].status == PASS
    c = ids["b_passports/ep_t/A02/_frame"]
    assert c.status == WARN and "+Frame for A02 at dusk." in c.patch


# ---- round 2 regressions (accuracy audit, 11 Dec 2026) ----------------------------------------

def _set_frames(repo, frames):
    p = repo / "studio/episodes/ep_t/shots.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    for s in data["shots"]:
        if s["id"] in frames:
            s["frame"] = frames[s["id"]]
    p.write_text(json.dumps(data), encoding="utf-8")


def test_chars_gap_counted_once_when_shots_frame_has_it(tmp_path):
    # S1E01 V14: shots.json frame and the prompt both @-mention @krishna (here) without chars listing him.
    # Round 1 reported it three times (a/chars, b/_cast, b/<handle>). Now: a/chars reports the gap,
    # b/_cast refers to it as a pass, b/<handle> still fails because the descriptor paste is a separate fix.
    repo = make_repo(tmp_path, chars={"A01": ["@arjuna"]},
                     prompts={"A01": [f"@arjuna: {DESC['arjuna']}", "@arjuna draws; @krishna holds the reins."]})
    _set_frames(repo, {"A01": "@arjuna draws; @krishna holds the reins."})
    r = by_id(qa_passports.run(repo))
    cast = r["b_passports/ep_t/A01/_cast"]
    assert cast.status == PASS and "a_shots/ep_t/A01/chars" in cast.detail and "@krishna" in cast.detail
    assert r["b_passports/ep_t/A01/krishna"].status == FAIL
    assert "@krishna: " + DESC["krishna"] in r["b_passports/ep_t/A01/krishna"].patch


def test_prompt_only_mention_still_warns_in_b(tmp_path):
    # when shots.json's frame does not have the character, suite a cannot see it: b keeps the WARN
    repo = make_repo(tmp_path, chars={"A01": ["@arjuna"]},
                     prompts={"A01": [f"@arjuna: {DESC['arjuna']}", "@arjuna draws; @krishna holds the reins."]})
    _set_frames(repo, {"A01": "@arjuna draws."})
    cast = by_id(qa_passports.run(repo))["b_passports/ep_t/A01/_cast"]
    assert cast.status == WARN and "@krishna" in cast.detail and '"@arjuna", "@krishna"' in cast.patch


def test_named_character_gets_descriptor_warn_with_paste_patch(tmp_path):
    # teaser A03 ("grey-bearded Shalya soft in the foreground") and A11 ("Shalya's shape behind him"):
    # on screen by name; round 1 only flagged A03 (as a vague _cast warn, no paste text) and missed A11.
    for frame in ("@karna aims, Krishna soft in the foreground.", "@karna aims, Krishna's shape behind him."):
        repo = make_repo(tmp_path, chars={"A02": ["@karna"]}, prompts={"A02": [f"@karna: {DESC['karna']}", frame]})
        _set_frames(repo, {"A02": frame})
        c = by_id(qa_passports.run(repo))["b_passports/ep_t/A02/krishna"]
        assert c.status == WARN and "by name ('Krishna'" in c.detail, c.detail
        assert "+@krishna: " + DESC["krishna"] in c.patch


def test_possessive_object_is_not_on_screen():
    names = {"Karna": {"karna"}}
    assert qa_passports.named_on_screen("the banner on Karna's chariot", names, set()) == []
    assert qa_passports.named_on_screen("Karna's face in shadow", names, set()) == [("Karna", ["karna"])]


def test_structure_warn_names_an_example_line(tmp_path):
    ps = {h: at_passport(h) for h in DESC}
    ps["krishna"] = at_passport("krishna", tell=False)
    r = by_id(qa_passports.run(make_repo(tmp_path, passports=ps)))
    c = r["b_passports/cast/krishna/structure"]
    assert c.status == WARN and "studio/cast/arjuna/passport.md line" in c.detail
