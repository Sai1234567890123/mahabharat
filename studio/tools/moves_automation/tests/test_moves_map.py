"""moves_map: the 10 moves match NEXT_TASKS and shots.json; acceptance checks pass good takes and fail bad ones."""
import json
import pathlib
import re

import numpy as np
import pytest

import moves_map as mm
import retarget_core as rc
import synth_mocap as sm

REPO = pathlib.Path(__file__).resolve().parents[4]
NEXT = REPO / "docs" / "NEXT_TASKS.md"
SHOTS = REPO / "studio" / "episodes" / "ep01_arjuna_vs_karna" / "shots.json"


def test_ten_moves_well_formed():
    assert [m["id"] for m in mm.MOVES] == [f"move{i:02d}" for i in range(1, 11)]
    assert mm.MOVES[0]["folder"] == "move01_salute"                       # the one name NEXT_TASKS spells out
    names = set()
    for m in mm.MOVES:
        assert re.fullmatch(rf"{m['id']}_[a-z_]+", m["folder"]), m["folder"]
        assert m["name"] not in names; names.add(m["name"])
        lo, hi = m["expected_s"]; assert 0 < lo < hi <= 8
        assert m["checks"] and all({"id", "metric", "op", "value", "what"} <= set(c) for c in m["checks"])
        for c in m["checks"]:
            assert c["metric"] in {"dist", "angle", "height", "height_rel", "speed", "vz", "dir", "phase_len", "peaks", "duration"}
            assert c.get("phase", "all") in {"all", "start", "end"} | set(m["phases"]), (m["id"], c["id"])
            for p in c.get("points", []):
                for q in p.split("|"):
                    assert q in rc.IDX or q in rc.DERIVED, q
        for side, ref in m["hints"].get("anchors", []):
            assert side in "LR" and (ref in rc.IDX or ref in rc.DERIVED)
        for ph in m["phases"].values():
            assert ph["kind"] in {"first", "last", "still", "argmin", "argmax", "after", "before"}
        for what, s0, s1 in m["plants"]:
            assert re.fullmatch(r"(foot|knee)_[LR]", what) and s0 >= 0 and (s1 is None or s1 > s0)
        assert m["hints"]["root_motion"] in {"root", "in_place"} and m["hints"]["foot_lock"] in {"both", "detect", "none"}


def test_shots_match_next_tasks_table():
    rows = {}
    for line in NEXT.read_text().splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|(.+?)\|\s*([A0-9, ]+)\s*\|\s*$", line)
        if m and m.group(1).isdigit() and 1 <= int(m.group(1)) <= 10 and "A" in m.group(3):
            rows[int(m.group(1))] = [s.strip() for s in m.group(3).split(",")]
    assert len(rows) == 10
    for i, shots in rows.items():
        assert mm.get(i)["shots"] == shots, i


def test_shots_exist_and_are_3d():
    data = json.loads(SHOTS.read_text())
    by = {s["id"]: s for s in data["shots"]}
    for m in mm.MOVES:
        for s in m["shots"]:
            assert s in by and by[s]["route"] == "3d", s
            assert mm.TEASER_SHOT_SECONDS[s] == by[s]["dur"]


def test_select_and_get():
    assert len(mm.select("all")) == 10
    assert [m["id"] for m in mm.select("2,move05_head_hit_kneel, full_draw")] == ["move02", "move05", "move02"]
    assert mm.get(10)["folder"] == "move10_lower_bow" and mm.get("move3")["id"] == "move03"
    with pytest.raises(KeyError):
        mm.get("move11")


def test_find_move_folder(tmp_path):
    (tmp_path / "move01_salute").mkdir(); (tmp_path / "Move02_FullDraw_take2").mkdir()
    assert mm.find_move_folder(tmp_path, mm.get(1)).name == "move01_salute"
    assert mm.find_move_folder(tmp_path, mm.get(2)).name == "Move02_FullDraw_take2"
    assert mm.find_move_folder(tmp_path, mm.get(3)) is None


def _hero(X):
    skel = rc.HeroSkeleton()
    Y, _ = rc.normalize_bone_lengths(X, skel)
    Y, shift = rc.floor_align(Y)
    Xc = X.copy(); Xc[..., 2] += shift
    for side, ref in mm.get(2)["hints"]["anchors"]:
        Y, _ = rc.anchor_ik(Y, Xc, side, ref)
    return Y


def test_good_full_draw_passes_all_checks():
    X = sm.bow_draw_take()
    res, phases = mm.evaluate_checks(mm.get(2), _hero(X), 60)
    assert all(r["passed"] for r in res), [(r["id"], r["value"]) for r in res if not r["passed"]]
    s, e = phases["hold"]
    assert abs(s / 60 - 1.5) < 0.2 and abs(e / 60 - 3.5) < 0.2          # the 2 s hold is found where it was performed


def test_bad_full_draw_fails():
    X = sm.bow_draw_take()
    bad = X.copy()
    bad[:, rc.IDX["left_wrist"], 2] -= 0.25                              # bow hand far below the shoulder line
    res, _ = mm.evaluate_checks(mm.get(2), bad, 60)
    failed = {r["id"] for r in res if not r["passed"]}
    assert "bow_at_shoulder_height" in failed
    short = X[:150]                                                      # released early, take cut short
    res, _ = mm.evaluate_checks(mm.get(2), short, 60)
    assert not all(r["passed"] for r in res)


def test_kneel_rise_passes_move06_and_reverse_passes_move05_kneel():
    K = sm.kneel_rise_take()
    res, _ = mm.evaluate_checks(mm.get(6), K, 60)
    assert all(r["passed"] for r in res), [(r["id"], r["value"]) for r in res if not r["passed"]]
    res5, _ = mm.evaluate_checks(mm.get(5), K[::-1].copy(), 60)        # played backwards it ends on one knee
    got = {r["id"]: r["passed"] for r in res5}
    assert got["knee_down"] and got["hips_low"]


def test_plant_report():
    K = sm.kneel_rise_take()
    rep = {p["what"]: p for p in mm.plant_report(mm.get(6), K, 60)}
    assert rep["knee_R"]["found_pct"] > 80 and rep["foot_L"]["found_pct"] > 60


def test_draw_hand_detects_left_handed_take():
    X = sm.bow_draw_take()
    assert mm.draw_hand(X) == "R"
    assert mm.draw_hand(rc.mirror(X)) == "L"


def test_missing_phase_reported_not_crashing():
    X = np.repeat(sm.bow_draw_take()[:1], 30, 0)
    X = X + np.linspace(0, 1, 30)[:, None, None] * [0.5, 0, 0]          # moving fast, never still: no hold
    res, phases = mm.evaluate_checks(mm.get(8), X, 60)
    assert "hold" not in phases
    assert any(r.get("note", "").startswith("phase 'hold'") for r in res)
