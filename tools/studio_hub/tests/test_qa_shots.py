import json
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HUB))

import qa_shots  # noqa: E402
from qa_common import Check, PASS, FAIL, WARN, SKIP, REPO  # noqa: E402


def shot(sid, **kw):
    base = {"id": sid, "dur": 4, "chars": [], "beat": "setup", "panel": "p", "camera": "Wide, 24mm",
            "action": "Dust drifts.", "sound": "Wind.", "frame": "Wide plain under a low sun.",
            "motion": ["0-4s: dust drifts."], "ref": "", "grade": "B",
            "canon": {"lines": "-", "verdict": "added"}, "route": "3d"}
    base.update(kw)
    return base


def write_shots(repo, rel, shots, **top):
    data = {"episode": "t", "title": "T", "runtime_s": sum(s.get("dur", 0) for s in shots
                                                           if isinstance(s.get("dur"), (int, float))),
            "aspect": "16:9", "source": "x",
            "acts": [{"name": "I", "from": shots[0]["id"], "to": shots[-1]["id"]}], "shots": shots}
    data.update(top)
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return p


def by_id(checks):
    return {c.id: c for c in checks}


EP = "studio/episodes/ep_t/shots.json"


def test_clean_file_passes(tmp_path):
    write_shots(tmp_path, EP, [shot("A01"), shot("A02", camera="Medium close-up, 85mm", chars=["@hero"])])
    res = qa_shots.run(tmp_path)
    assert all(isinstance(c, Check) for c in res)
    assert {c.status for c in res} == {PASS}, [(c.id, c.detail) for c in res if c.status != PASS]
    assert res == sorted(res, key=lambda c: c.id)


def test_invalid_json_fails(tmp_path):
    p = tmp_path / EP
    p.parent.mkdir(parents=True)
    p.write_text("{not json", encoding="utf-8")
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/_file/json"]
    assert c.status == FAIL


def test_missing_keys_bad_dur_bad_grade_dup_ids(tmp_path):
    s1 = shot("A01")
    del s1["camera"]
    write_shots(tmp_path, EP, [s1, shot("A02", dur=0, grade="D"), shot("A02")])
    res = qa_shots.run(tmp_path)
    ids = by_id(res)
    assert ids["a_shots/ep_t/A01/schema"].status == FAIL and "camera" in ids["a_shots/ep_t/A01/schema"].detail
    assert ids["a_shots/ep_t/A02/dur"].status == FAIL
    assert ids["a_shots/ep_t/A02/grade"].status == FAIL
    assert ids["a_shots/ep_t/_file/unique_ids"].status == FAIL
    # duplicate check ids are disambiguated, never dropped
    assert len({c.id for c in res}) == len(res)


def test_runtime_mismatch_warns_with_patch(tmp_path):
    write_shots(tmp_path, EP, [shot("A01"), shot("A02")], runtime_s=20)
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/_file/runtime"]
    assert c.status == WARN and '"runtime_s": 8' in c.patch


def test_act_range_unknown_id_fails(tmp_path):
    write_shots(tmp_path, EP, [shot("A01"), shot("A02")],
                acts=[{"name": "I", "from": "A01", "to": "A01"}, {"name": "II", "from": "A02", "to": "A09"}])
    ids = by_id(qa_shots.run(tmp_path))
    assert ids["a_shots/ep_t/_acts/01"].status == PASS
    assert ids["a_shots/ep_t/_acts/02"].status == FAIL and "A09" in ids["a_shots/ep_t/_acts/02"].detail


def test_act_gap_warns(tmp_path):
    write_shots(tmp_path, EP, [shot("A01"), shot("A02"), shot("A03")],
                acts=[{"name": "I", "from": "A01", "to": "A01"}, {"name": "II", "from": "A03", "to": "A03"}])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/_file/act_coverage"]
    assert c.status == WARN and "A02" in c.detail


def test_route_ai_on_hero_closeup_fails(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Medium close-up, 85mm", chars=["@arjuna"],
                                     route_note="from our render")])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"]
    assert c.status == FAIL and '"route": "3d"' in c.patch


def test_route_ai_with_hero_action_fails(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Wide, 24mm", chars=["@karna"],
                                     action="Karna looses a fan of seven arrows.", route_note="render")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == FAIL


def test_route_ai_hero_tagged_in_frame_text_counts(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Close-up, 85mm", chars=[],
                                     frame="@vyasa in close-up by the fire.", route_note="render")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == FAIL


def test_route_ai_on_sky_wide_passes(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Wide, 24mm, crane up",
                                     frame="The sky fills with arrows over the armies.",
                                     route_note="Sky plate driven from our locked key frame.")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == PASS


def test_route_ai_extreme_wide_with_tiny_heroes_passes(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Extreme wide, 24mm, slow push-in",
                                     chars=["@arjuna"], action="Two chariots face each other.",
                                     frame="Extreme wide of the field, halted armies.",
                                     route_note="Drive from our layout render.")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == PASS


def test_route_ai_without_render_note_warns(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Wide, 24mm", frame="Wide river at dawn.")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == WARN


def test_route_ai_not_establishing_warns(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="ai", camera="Locked off, 50mm", frame="A lamp on a mat.",
                                     route_note="render")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == WARN


def test_route_3d_on_pure_sky_wide_warns(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", camera="Wide, 24mm, crane up", frame="Empty dusk sky and clouds.",
                                     action="The light fades.")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == WARN


def test_route_3d_arrow_sky_action_not_warned(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", camera="Wide, 24mm, whip-pan", frame="Wide sky split by fire.",
                                     action="The snake arrow tears across the sky.")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == PASS


def test_missing_route_fails_with_proposal(tmp_path):
    s1 = shot("A01", camera="Medium close-up, 85mm", chars=["@vyasa"])
    s2 = shot("A02", camera="Wide, 24mm, crane up", frame="River and sky at dawn.")
    del s1["route"], s2["route"]
    write_shots(tmp_path, EP, [s1, s2])
    ids = by_id(qa_shots.run(tmp_path))
    c1, c2 = ids["a_shots/ep_t/A01/route"], ids["a_shots/ep_t/A02/route"]
    assert c1.status == FAIL and '"route": "3d"' in c1.patch
    assert c2.status == FAIL and '"route": "ai"' in c2.patch
    json.loads(c2.patch.split("\n", 1)[1])  # the snippet is valid JSON


def test_bad_route_value_fails(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", route="2d")])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/route"].status == FAIL


def test_legacy_files_skipped(tmp_path):
    for rel in ("archive/x/shots.json", "preproduction/data/shots.json"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True)
        p.write_text(json.dumps({"shots": [{"id": "S1", "duration": 3}]}), encoding="utf-8")
    res = qa_shots.run(tmp_path)
    assert len(res) == 2 and {c.status for c in res} == {SKIP}


def test_legacy_schema_outside_legacy_dir_skipped(tmp_path):
    p = tmp_path / "studio/episodes/old/shots.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps({"shots": [{"id": "S1", "cut_s": 3}]}), encoding="utf-8")
    statuses = {c.id: c.status for c in qa_shots.run(tmp_path)}
    assert statuses["a_shots/old/_file/legacy"] == SKIP


def _teaser(tmp_path, ai_ids, status="approved"):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/NEXT_TASKS.md").write_text(
        "| 5 | Mark each teaser shot `route: 3d` or `route: ai` in `shots.json`. Proposed 9 Dec: `ai` for "
        "A02 (armies wide), A08 (arrow sky plate); the other 1 `3d` | sai approves | — |\n", encoding="utf-8")
    shots = []
    for sid in ("A01", "A02", "A08"):
        if sid in ai_ids:
            shots.append(shot(sid, route="ai", camera="Wide, 24mm", frame="Armies under the sky.",
                              route_note="from our render"))
        else:
            shots.append(shot(sid))
    write_shots(tmp_path, "studio/episodes/ep01_arjuna_vs_karna/shots.json", shots, route_status=status)


def test_teaser_set_matches(tmp_path):
    _teaser(tmp_path, {"A02", "A08"})
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep01_arjuna_vs_karna/_file/teaser_ai_set"]
    assert c.status == PASS


def test_teaser_set_still_proposed_warns(tmp_path):
    _teaser(tmp_path, {"A02", "A08"}, status="proposed 2026-12-09")
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep01_arjuna_vs_karna/_file/teaser_ai_set"]
    assert c.status == WARN


def test_teaser_set_differs_fails(tmp_path):
    _teaser(tmp_path, {"A02"})
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep01_arjuna_vs_karna/_file/teaser_ai_set"]
    assert c.status == FAIL and "A08" in c.detail


def test_classify_examples():
    assert qa_shots.classify(shot("X", camera="Over-the-shoulder, 50mm", chars=["@a"]))["proposed"] == "3d"
    assert qa_shots.classify(shot("X", camera="ECU, 100mm"))["close"] == ["ECU"]
    assert qa_shots.classify(shot("X", camera="Aerial establishing", frame="sea"))["proposed"] == "ai"
    # "sacred fire" is a noun, not an action beat
    k = qa_shots.classify(shot("X", camera="Extreme wide", chars=["@v"], action="He sits before the sacred fire."))
    assert k["action"] == [] and k["proposed"] == "ai"


def test_empty_repo_skips(tmp_path):
    res = qa_shots.run(tmp_path)
    assert len(res) == 1 and res[0].status == SKIP


def test_real_repo_smoke():
    res = qa_shots.run(REPO)
    assert res and all(isinstance(c, Check) and c.suite == "a_shots" for c in res)
    assert all(c.status in (PASS, FAIL, WARN, SKIP) for c in res)
    assert len({c.id for c in res}) == len(res)
    assert [c.to_dict() for c in res] == [c.to_dict() for c in qa_shots.run(REPO)]  # deterministic


def test_frame_handle_missing_from_chars_warns(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", chars=["@a"], frame="Wide: @a and @b at the door.")])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/chars"]
    assert c.status == WARN and "@b" in c.detail and '"@a", "@b"' in c.patch


# ---- round 2 regressions (accuracy audit, 11 Dec 2026) ----------------------------------------

def _passport(repo, handle, descriptor):
    p = repo / "studio" / "cast" / handle / "passport.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"# @{handle} · passport v1 (draft)\n\n## Descriptor\n\n{descriptor}\n", encoding="utf-8")


def test_extreme_wide_army_with_riding_hero_proposes_ai():
    # S1E01 H01: the hero "rides" at the head of an army in an extreme wide. Round 1 read "rides" as an
    # action beat and proposed 3d; decision A's crowd case (teaser A02 precedent) is ai + 3D hero composite.
    h01 = shot("H01", chars=["@dushmanta"], camera="Extreme wide, 24mm, low angle, slow pull-back as army flows past",
               action="King @dushmanta rides at the head of a vast royal army sweeping into a forest.",
               frame="Low wide frame: @dushmanta stands in a golden chariot at center. Ranks of chariots and elephants.")
    k = qa_shots.classify(h01)
    assert k["proposed"] == "ai" and "composite" in k["reason"]
    # a hero riding in a non-extreme framing stays 3d (S1E01 V08, the boy on the lion)
    v08 = shot("V08", chars=["@bharata_boy"], camera="Low wide, 24mm, handheld energy tracking shot",
               action="A fearless boy rides a full-grown lion around the hermitage.", frame="The boy rides a lion.")
    assert qa_shots.classify(v08)["proposed"] == "3d"


def test_route_ai_on_crowd_wide_with_hero_action_is_not_failed(tmp_path):
    h01 = shot("H01", chars=["@dushmanta"], camera="Extreme wide, 24mm, slow pull-back", route="ai",
               action="King @dushmanta rides at the head of a vast army.", frame="Ranks of chariots, army to the horizon.",
               route_note="Driven from our own layout render; hero composited.")
    write_shots(tmp_path, EP, [h01])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/H01/route"]
    assert c.status == PASS, c.detail


def test_missing_route_patch_note_satisfies_decision_a(tmp_path):
    # the proposed route_note for an ai shot must itself pass the 'driven by our own render' rule once applied
    s = shot("S01", chars=["@sage"], camera="Extreme wide, 24mm, slow push-in", frame="Wide establishing frame by a river.")
    del s["route"]
    write_shots(tmp_path, EP, [s])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/S01/route"]
    assert c.status == FAIL and "'ai'" in c.detail
    doc = qa_shots.routes_patch(tmp_path)
    assert doc[EP]["S01"]["route"] == "ai"
    body = json.loads(c.patch.split("\n", 1)[1])
    assert body == doc[EP]["S01"]
    s.update(body)
    write_shots(tmp_path, EP, [s])
    assert by_id(qa_shots.run(tmp_path))["a_shots/ep_t/S01/route"].status == PASS


def test_painted_panels_reason():
    h09 = shot("H09", camera="Painterly flash series: three painted panels, 2.4s each",
               frame="Three separate painted still panels dissolving between.", action="Painted flashback.")
    k = qa_shots.classify(h09)
    assert k["proposed"] == "3d" and "painted" in k["reason"]


def test_chars_catches_names_not_only_handles(tmp_path):
    # teaser A03/A11 and S1E01 V12 put Shalya / Bharata on screen by name, not by @handle
    _passport(tmp_path, "shalya", "Shalya, Karna's charioteer, an older king.")
    _passport(tmp_path, "karna", "Karna, archer.")
    write_shots(tmp_path, EP, [
        shot("A03", chars=["@karna"], frame="@karna on his chariot, grey-bearded Shalya soft in the foreground."),
        shot("A11", chars=["@karna"], frame="Low angle on @karna, Shalya's shape behind him shaking his head."),
        shot("A18", chars=[], frame="The gold banner on Karna's chariot against the sun."),
        shot("A19", chars=["@karna"], frame="@karna alone."),
    ])
    r = by_id(qa_shots.run(tmp_path))
    for sid in ("A03", "A11"):
        c = r[f"a_shots/ep_t/{sid}/chars"]
        assert c.status == WARN and "Shalya (@shalya)" in c.detail, c.detail
        assert '"@karna", "@shalya"' in c.patch
    assert r["a_shots/ep_t/A18/chars"].status == PASS   # a possession, not the person
    assert r["a_shots/ep_t/A19/chars"].status == PASS


def test_runtime_detail_cites_shots_md(tmp_path):
    p = write_shots(tmp_path, EP, [shot("A01", dur=4), shot("A02", dur=6)], runtime_s=12)
    (p.parent / "shots.md").write_text("# T: shot cards (12 s, 2 shots)\n\nTotal: 10 s.\n", encoding="utf-8")
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/_file/runtime"]
    assert c.status == WARN
    assert "heading says 12 s" in c.detail and "'Total:' line 3 says 10 s" in c.detail and "stale" in c.detail
    assert '+  "runtime_s": 10,' in c.patch and "shots.md" in c.patch


def test_layout_keys_accepted(tmp_path):
    lay = dict(scene="01", shot_type="establishing_wide", lens_mm=24, camera_move="push_in", dialogue=None,
               blockout={"set": "hermitage", "at": "altar", "cam": [0, -7, 2], "target": [0, 2, 1]})
    write_shots(tmp_path, EP, [shot("A01", **lay), shot("A02", **dict(lay, lens_mm=50.5, dialogue=["@hero: Go."]))],
                layout_status="v1", scenes=[{"id": "01"}], screen_direction="hero left")
    res = qa_shots.run(tmp_path)
    assert {c.status for c in res} == {PASS}, [(c.id, c.detail) for c in res if c.status != PASS]
    ids = by_id(res)
    assert "unknown" not in ids["a_shots/ep_t/_file/schema"].detail


def test_layout_keys_bad_types_fail(tmp_path):
    write_shots(tmp_path, EP, [shot("A01", lens_mm="24mm", blockout="altar", scene=1)])
    c = by_id(qa_shots.run(tmp_path))["a_shots/ep_t/A01/schema"]
    assert c.status == FAIL
    assert "lens_mm" in c.detail and "blockout" in c.detail and "scene" in c.detail


def test_real_layout_scene_has_no_unknown_keys():
    rel = "studio/episodes/s1e01_the_scribe/sc01/shots.json"
    if not (REPO / rel).exists():
        return
    res = [c for c in qa_shots.check_file(REPO, REPO / rel) if c.id.endswith("/schema")]
    assert res and not [c for c in res if c.status != PASS], [(c.id, c.detail) for c in res if c.status != PASS]
