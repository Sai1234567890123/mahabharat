"""End to end: a synthetic FreeMoCap session of all 10 moves (synth_session.py) through the CLI, numpy only, on the
stand-in rig (Blender) and on Arjuna v4's real Rigify rig when it is in the checkout. Every move must pass its own
acceptance checks from moves_map.py, and the session report (JSON + markdown table) must say so."""
import json
import pathlib

import pytest

import moves_map as mm
import retarget_freemocap_10moves as R
import synth_session as ss

REPO = pathlib.Path(__file__).resolve().parents[4]
ARJUNA = REPO / "studio" / "cast" / "arjuna" / "model" / "rig" / "arjuna_hero_v4.blend"
FOLDERS = [m["folder"] for m in mm.MOVES]


@pytest.fixture(scope="module")
def session(tmp_path_factory):
    root = tmp_path_factory.mktemp("session")
    truth = ss.write_session(root)
    return root, truth


def check_value(rep, cid):
    return next(c for c in rep["checks"] if c["id"] == cid)


def test_session_layout(session):
    root, truth = session
    assert sorted(truth["moves"]) == sorted(FOLDERS)
    for folder in FOLDERS:
        body = R.fio.find_body_file(root / folder)
        assert body is not None and body.parent.name == "output_data", folder
        assert body.suffix == (".csv" if truth["moves"][folder]["format"] == "csv" else ".npy")
        two_d = R.fio.load_2d(root / folder)
        assert two_d.shape[0] == 2 and two_d.shape[2] == 33
        assert (body.parent.parent / "synchronized_videos").is_dir()
    assert json.loads((root / "session_truth.json").read_text())["fps"] == 60.0


@pytest.fixture(scope="module")
def numpy_run(session, tmp_path_factory):
    root, truth = session
    out = tmp_path_factory.mktemp("out_np")
    summary = R.main(["--clips", str(root), "--moves", "all", "--out", str(out), "--no-blender"])
    return out, summary, truth


def test_every_move_passes_its_checks(numpy_run, record_property):
    out, summary, _ = numpy_run
    assert [s["move"] for s in summary] == FOLDERS
    bad = {s["move"]: s for s in summary if s["status"] != "pass"}
    assert not bad, bad
    passed = 0
    for folder in FOLDERS:
        rep = json.loads((out / "reports" / f"{folder}.json").read_text())
        assert rep["checks_passed"] == rep["checks_total"], [c for c in rep["checks"] if not c["passed"]]
        assert rep["clean"]["gaps_filled_pct"] == 100.0 and rep["clean"]["outliers_rejected"] >= 1
        passed += rep["checks_passed"]
    record_property("session_checks_passed", passed)


def test_key_acceptance_values(numpy_run):
    """the checks the shots depend on, with their values (not only pass/fail)"""
    out, _, _ = numpy_run
    r = {f: json.loads((out / "reports" / f"{f}.json").read_text()) for f in FOLDERS}
    assert check_value(r["move01_salute"], "bow_to_forehead")["value"] <= 0.22
    assert check_value(r["move02_full_draw"], "anchor_at_cheek")["value"] <= 0.12       # draw hand at the cheek
    assert check_value(r["move02_full_draw"], "hold_2s")["value"] >= 1.5
    assert check_value(r["move02_full_draw"], "release_snap")["value"] >= 1.2
    assert check_value(r["move03_volley"], "three_releases")["value"] >= 3
    assert check_value(r["move04_ear_draw"], "anchor_at_ear")["value"] <= 0.12
    assert check_value(r["move05_head_hit_kneel"], "knee_down")["value"] <= 0.12          # kneel depth
    assert check_value(r["move05_head_hit_kneel"], "hips_low")["value"] <= 0.75
    assert check_value(r["move06_rise_hair_bow"], "starts_kneeling")["value"] <= 0.15
    assert check_value(r["move06_rise_hair_bow"], "ends_standing")["value"] >= 0.85
    assert check_value(r["move07_jump_wheel_heave"], "starts_on_step")["value"] >= 0.15    # the jump starts high
    assert check_value(r["move07_jump_wheel_heave"], "grab_low")["value"] <= 0.55
    assert check_value(r["move07_jump_wheel_heave"], "heave_up")["value"] >= 0.75
    assert check_value(r["move08_wait_palm"], "palm_raised")["value"] >= -0.15
    assert check_value(r["move09_charioteer_reins"], "stamp")["value"] <= -0.4
    assert check_value(r["move10_lower_bow"], "stands_still")["value"] >= 1.0
    for f in ("move05_head_hit_kneel", "move06_rise_hair_bow", "move07_jump_wheel_heave"):
        assert R.mm.get(f)["hints"]["root_motion"] == "root"


def test_camera_offsets_found_in_every_move(numpy_run):
    out, _, truth = numpy_run
    errs = []
    for f in FOLDERS:
        rep = json.loads((out / "reports" / f"{f}.json").read_text())
        got = rep["cameras"]["offsets"][1]["offset_frames"]
        errs.append(abs(got - truth["moves"][f]["camera_offset_frames"]))
        if abs(truth["moves"][f]["camera_offset_frames"]) >= 1:
            assert rep["cameras"]["ffmpeg_trim"], f
    assert max(errs) < 1.0, errs


def test_session_report_files(numpy_run):
    out, _, _ = numpy_run
    sr = json.loads((out / "session_report.json").read_text())
    assert sr["counts"] == {"pass": 10, "warn": 0, "fail": 0, "missing": 0}
    assert sr["all_checks_passed"] == sr["all_checks_total"] == sum(len(m["checks"]) + 1 for m in mm.MOVES)
    md = (out / "session_report.md").read_text()
    assert md.count("| pass |") == 10 and "## Acceptance checks" in md
    assert "| move05_head_hit_kneel | knee_down |" in md and "FAIL" not in md


def test_missing_move_is_reported(session, tmp_path):
    root, _ = session
    sr = R.main(["--clips", str(root), "--moves", "2", "--out", str(tmp_path), "--no-blender"])
    assert sr[0]["status"] == "pass"
    empty = tmp_path / "empty"; empty.mkdir()
    R.main(["--clips", str(empty), "--moves", "1,2", "--out", str(tmp_path / "o2"), "--no-blender"])
    rep = json.loads((tmp_path / "o2" / "session_report.json").read_text())
    assert rep["counts"]["missing"] == 2 and "| missing |" in (tmp_path / "o2" / "session_report.md").read_text()


# ---- Blender: the stand-in rig and the real hero -----------------------------------------------------------------------------
def _bpy():
    return pytest.importorskip("bpy", exc_type=ImportError)


@pytest.fixture(scope="module")
def standin_run(session, tmp_path_factory):
    _bpy()
    root, _ = session
    out = tmp_path_factory.mktemp("out_standin")
    summary = R.main(["--clips", str(root), "--moves", "all", "--out", str(out), "--export", "--deform-only",
                      "--foot-ik", "key"])
    return out, summary


def test_standin_session_bakes_and_exports(standin_run):
    out, summary = standin_run
    assert all(s["status"] == "pass" for s in summary), summary
    sr = json.loads((out / "session_report.json").read_text())
    for m in sr["moves"]:
        assert m["export_passed"] is True, m["folder"]
        assert m["bake_fidelity_deg"] < 0.5
        assert m["fingers"]["bones"] == 30                                # 5 fingers x 3 joints x 2 hands
        assert m["foot_ik"]["mode"] == "key"
        if mm.get(m["folder"])["hints"]["root_motion"] == "root":
            assert m["root_yaw_deg"] is not None
    for f in FOLDERS:
        assert (out / "exports" / f"MOV_{f}.fbx").exists() and (out / "exports" / f"MOV_{f}.glb").exists()
    gen = (out / "moves_captured.py").read_text()
    assert all(f"def {f}(h, t):" in gen for f in FOLDERS)
    data = json.loads((out / "captured" / "move02_full_draw.json").read_text())
    assert "f_index.02.R" in data["finger_deg"] and len(data["finger_deg"]["f_index.02.R"]) == data["frames"]


@pytest.mark.skipif(not ARJUNA.exists(), reason="hero rig not in this checkout")
def test_real_arjuna_full_session(session, tmp_path_factory, record_property):
    _bpy()
    root, _ = session
    out = tmp_path_factory.mktemp("out_arjuna")
    summary = R.main(["--clips", str(root), "--hero", "arjuna", "--blend", str(ARJUNA), "--moves", "all",
                      "--out", str(out), "--export", "--deform-only"])
    assert all(s["status"] == "pass" for s in summary), summary
    sr = json.loads((out / "session_report.json").read_text())
    assert sr["all_checks_passed"] == sr["all_checks_total"]
    worst = 0.0
    for f in FOLDERS:
        rep = json.loads((out / "reports" / f"{f}.json").read_text())
        assert rep["export"]["passed"], (f, rep["export"])
        d = rep["export"]["deform_only"]
        assert d["bones"] < d["source_bones"] and d["head_error_m_max"] < 1e-4
        chk = json.loads((out / "exports" / f"MOV_{f}.export_check.json").read_text())
        assert all(not n.startswith(("MCH-", "ORG-")) for n in chk["export"]["bones"])
        assert {c["id"] for c in chk["fbx"]["checks"]} >= {"deform_only", "scale", "bone_names"}
        worst = max(worst, rep["bake"]["bake_fidelity_deg_max"])
    record_property("arjuna_session_bake_fidelity_deg_max", worst)
    record_property("arjuna_deform_only_bones", d["bones"])
    assert worst < 0.5
    assert (out / "arjuna_moves_captured.blend").exists()
