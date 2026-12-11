"""Blender layer: bake onto a Rigify-like rig, the CLI end to end, the generated moves_captured.py, the real hero rig.
Skipped when bpy is not importable (pip install bpy==5.3.0, or run pytest inside Blender's Python)."""
import importlib
import json
import pathlib
import py_compile
import sys

import numpy as np
import pytest

bpy = pytest.importorskip("bpy", exc_type=ImportError)

import moves_map as mm                       # noqa: E402
import retarget_core as rc                   # noqa: E402
import retarget_freemocap_10moves as R      # noqa: E402
import synth_mocap as sm                     # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[4]
ARJUNA = REPO / "studio" / "cast" / "arjuna" / "model" / "rig" / "arjuna_hero_v4.blend"
BLENDER_TOOLS = REPO / "studio" / "tools" / "blender"


def fresh(fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.setup_scene(fps)


def capture(take="bow", seed=0):
    X = sm.bow_draw_take() if take == "bow" else sm.kneel_rise_take()
    pre, _ = sm.clap_prefix(X)
    return sm.to_freemocap_frame(sm.corrupt(np.concatenate([pre, X]), seed=seed))


def world_dir(rig, bone):
    m = rig.pose.bones[bone].matrix.to_3x3()
    y = np.array(m.col[1]); return y / np.linalg.norm(y)


def ang(a, b):
    return float(np.degrees(np.arccos(np.clip(np.dot(a / np.linalg.norm(a), b / np.linalg.norm(b)), -1, 1))))


def test_bpy_is_blender_53():
    assert bpy.app.version[:2] >= (5, 3), bpy.app.version_string


def test_standin_rig_has_rigify_fk_names():
    fresh()
    rig = R.build_standin_rig(rc.HeroSkeleton(), "ARJUNA_rig")
    names = set(rig.data.bones.keys())
    assert set(rc.BONES) <= names
    assert {"root", "hips", "f_middle.01.L", "foot_ik.R", "toe_fk.L"} <= names
    assert any(o.type == "MESH" and o.parent is rig for o in bpy.data.objects)


def test_bake_full_draw_on_standin(record_property):
    fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    res = R.process_take(capture("bow"), mm.get(2), skel)
    assert res["report"]["status"] == "pass", res["report"]["checks"]
    b = R.bake_action(rig, res, "MOV_move02_full_draw")
    act = bpy.data.actions["MOV_move02_full_draw"]
    F = res["report"]["frames_out"]
    assert b["frame_start"] == 1 and b["frame_end"] == F
    assert [int(x) for x in act.frame_range] == [1, F]
    fcs = R.action_fcurves(act)
    paths = {}
    for fc in fcs:
        paths.setdefault(fc.data_path, set()).add(fc.array_index)
        assert len(fc.keyframe_points) == F
        co = np.empty(2 * F); fc.keyframe_points.foreach_get("co", co); assert np.isfinite(co).all()
    for bone in rc.BONES:
        assert paths[f'pose.bones["{bone}"].rotation_quaternion'] == {0, 1, 2, 3}, bone
    assert paths['pose.bones["torso"].location'] == {0, 1, 2}
    assert b["bake_fidelity_deg_max"] < 0.5
    record_property("bake_fidelity_deg", b["bake_fidelity_deg_max"])
    # the evaluated rig (from the F-curves, not the bake loop) points each FK bone along its captured segment
    Xo = res["X_out"]
    worst = 0.0
    for f in range(0, F, 7):
        bpy.context.scene.frame_set(1 + f)
        for bone, a, c in (("upper_arm_fk.R", "right_shoulder", "right_elbow"), ("forearm_fk.R", "right_elbow", "right_wrist"),
                           ("upper_arm_fk.L", "left_shoulder", "left_elbow"), ("shin_fk.L", "left_knee", "left_ankle"),
                           ("thigh_fk.R", "right_hip", "right_knee")):
            worst = max(worst, ang(world_dir(rig, bone), rc.point(Xo[f:f + 1], c)[0] - rc.point(Xo[f:f + 1], a)[0]))
    assert worst < 1.0, worst
    record_property("fcurve_direction_error_deg_max", worst)


def test_elbow_angles_on_baked_rig_match_ground_truth(record_property):
    fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    res = R.process_take(capture("kneel", seed=5), mm.get(6), skel)
    R.bake_action(rig, res, "MOV_move06_rise_hair_bow", root_motion="root")
    truth = rc.resample(sm.kneel_rise_take(), 60, 24)
    start = res["report"]["sync"]["trim_start_frame"] - 72          # frames of the clap prefix left in the take
    errs = []
    for f in range(0, len(res["X_out"]), 3):
        tf = f + start * 24 / 60
        i = int(round(tf))
        if not 0 <= i < len(truth):
            continue
        bpy.context.scene.frame_set(1 + f)
        for up, lo, a, b, c in (("thigh_fk.L", "shin_fk.L", "left_hip", "left_knee", "left_ankle"),
                                ("thigh_fk.R", "shin_fk.R", "right_hip", "right_knee", "right_ankle"),
                                ("upper_arm_fk.L", "forearm_fk.L", "left_shoulder", "left_elbow", "left_wrist")):
            rig_angle = 180 - ang(world_dir(rig, up), world_dir(rig, lo))
            errs.append(abs(rig_angle - rc.joint_angle(truth[i:i + 1], a, b, c)[0]))
    errs = np.array(errs)
    record_property("knee_elbow_angle_err_mean_deg", float(errs.mean()))
    assert errs.mean() < 4.0 and np.percentile(errs, 90) < 9.0, (errs.mean(), np.percentile(errs, 90))


def write_session(folder, X, csv=False):
    od = folder / "recording" / "output_data"; od.mkdir(parents=True)
    if csv:
        head = ",".join(f"{n}_{a}" for n in rc.MP33 for a in "xyz")
        od.joinpath("mediapipe_body_3d_xyz.csv").write_text(
            head + "\n" + "\n".join(",".join("" if not np.isfinite(v) else f"{v:.3f}" for v in f.ravel()) for f in X))
    else:
        np.save(od / "mediapipe_body_3d_xyz.npy", X)


@pytest.fixture(scope="module")
def cli_run(tmp_path_factory):
    clips = tmp_path_factory.mktemp("clips"); out = tmp_path_factory.mktemp("out")
    write_session(clips / "move02_full_draw", capture("bow"))
    write_session(clips / "move06_rise_hair_bow", capture("kneel", seed=2), csv=True)
    (clips / "move06_rise_hair_bow" / "take.json").write_text(json.dumps({"notes": "take 2", "mirror": False}))
    summary = R.main(["--clips", str(clips), "--hero", "arjuna", "--moves", "2,6,7", "--out", str(out), "--export"])
    return clips, out, summary


def test_cli_end_to_end(cli_run):
    clips, out, summary = cli_run
    by = {s["move"]: s for s in summary}
    assert by["move02_full_draw"]["status"] == "pass" and by["move06_rise_hair_bow"]["status"] == "pass", summary
    assert by["move07_jump_wheel_heave"]["status"] == "missing"
    rep = json.loads((out / "reports" / "move02_full_draw.json").read_text())
    for k in ("sync", "clean", "bone_length_cv_pct", "feet", "checks", "bake", "retarget_primary_error_deg_max"):
        assert k in rep
    assert rep["bake"]["action"] == "MOV_move02_full_draw" and rep["bake"]["bake_fidelity_deg_max"] < 0.5
    assert rep["clean"]["jitter_rms_mm_clean"] < 0.2 * rep["clean"]["jitter_rms_mm_raw"]
    assert rep["clean"]["gaps_filled_pct"] == 100.0
    assert rep["export"]["passed"], rep["export"]
    assert (out / "exports" / "MOV_move02_full_draw.fbx").exists() and (out / "exports" / "MOV_move06_rise_hair_bow.glb").exists()
    rep6 = json.loads((out / "reports" / "move06_rise_hair_bow.json").read_text())
    assert rep6["bake"]["root_motion"] == "root" and rep6["export"]["passed"]
    gen = out / "moves_captured.py"
    py_compile.compile(str(gen), doraise=True)
    txt = gen.read_text()
    assert "def move02_full_draw(h, t):" in txt and "def move06_rise_hair_bow(h, t):" in txt
    data = json.loads((out / "captured" / "move02_full_draw.json").read_text())
    assert set(data["bones"]) == set(rc.BONES) and len(data["hip_offset"]) == data["frames"] == rep["frames_out"]
    blend = out / "arjuna_moves_captured.blend"
    assert blend.exists()
    with bpy.data.libraries.load(str(blend)) as (src, _):
        assert {"MOV_move02_full_draw", "MOV_move06_rise_hair_bow"} <= set(src.actions)


def test_generated_function_plays_like_the_bake(cli_run):
    clips, out, _ = cli_run
    fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    for p in (str(BLENDER_TOOLS), str(out)):
        if p not in sys.path:
            sys.path.insert(0, p)
    anim_lib = importlib.import_module("anim_lib")
    gen = importlib.import_module("moves_captured")
    gen = importlib.reload(gen)
    h = anim_lib.Hero(rig, None, None, {})
    d = json.loads((out / "captured" / "move02_full_draw.json").read_text())
    worst = 0.0
    for k in (0, 30, 60, 100):
        h.touched = set()
        dur = gen.move02_full_draw(h, k / d["fps"])
        bpy.context.view_layer.update()
        for bone in ("upper_arm_fk.R", "forearm_fk.R", "hand_fk.L", "shin_fk.R", "head"):
            want = rc.quat_to_mat(np.array(d["bones"][bone][k])) @ np.array(rig.data.bones[bone].matrix_local.to_3x3())
            got = np.array(rig.pose.bones[bone].matrix.to_3x3())
            worst = max(worst, float(rc.rot_angle(got.T @ want)))
    assert abs(dur - (d["frames"] - 1) / d["fps"]) < 1e-9
    assert worst < 0.5, worst


@pytest.mark.skipif(not ARJUNA.exists(), reason="hero rig not in this checkout")
def test_real_arjuna_rig(record_property):
    fresh()
    rig = R.load_hero_rig(ARJUNA, "arjuna")
    skel = R.skeleton_from_rig(rig, "arjuna")
    assert abs(skel.p("left_shoulder")[2] - 1.319) < 0.01 and abs(skel.p("left_ankle")[2] - 0.088) < 0.01
    res = R.process_take(capture("bow", seed=9), mm.get(2), skel)
    assert res["report"]["status"] == "pass", res["report"]["checks"]
    b = R.bake_action(rig, res, "MOV_move02_full_draw")
    assert b["bake_fidelity_deg_max"] < 0.5
    assert rig.pose.bones["upper_arm_parent.R"]["IK_FK"] == 1.0
    Xo = res["X_out"]
    worst = 0.0
    for f in range(0, len(Xo), 9):
        bpy.context.scene.frame_set(1 + f)
        for bone, a, c in (("DEF-forearm.R", "right_elbow", "right_wrist"), ("DEF-upper_arm.L", "left_shoulder", "left_elbow"),
                           ("DEF-shin.L", "left_knee", "left_ankle"), ("DEF-thigh.R", "right_hip", "right_knee")):
            worst = max(worst, ang(world_dir(rig, bone), rc.point(Xo[f:f + 1], c)[0] - rc.point(Xo[f:f + 1], a)[0]))
    record_property("arjuna_def_bone_direction_err_deg_max", worst)
    print("arjuna DEF bone direction error, max deg:", round(worst, 3))
    assert worst < 3.0, worst


@pytest.mark.skipif(not ARJUNA.exists(), reason="hero rig not in this checkout")
def test_real_arjuna_export_for_unreal(tmp_path):
    import export_validator as ev
    fresh()
    rig = R.load_hero_rig(ARJUNA, "arjuna")
    skel = R.skeleton_from_rig(rig, "arjuna")
    res = R.process_take(capture("kneel", seed=1), mm.get(6), skel)
    b = R.bake_action(rig, res, "MOV_move06_rise_hair_bow", root_motion="root")
    hip = res["hip_offset"]
    travel = float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0)))
    rep = ev.export_and_validate(rig, b["action"], tmp_path, fps=24, height=1.85, root_travel=travel)
    assert rep["passed"], json.dumps({"fbx": rep["fbx"]["checks"], "glb": rep["glb"]["checks"]}, default=str)[:2000]
    assert not rig.data.bones["root"].use_deform                     # the export-only deform flag is undone
    assert any(n.startswith("DEF-") for n in rep["export"]["bones"]) and "root" in rep["export"]["bones"]
    print("arjuna export bones:", len(rep["export"]["bones"]), "non-deform parents:", rep["export"]["notes"]["non_deform_parents"])
