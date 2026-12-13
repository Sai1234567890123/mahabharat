"""bvh_adapter: parser, forward kinematics against known joint angles, rotation orders, Mixamo names, Blender's own
BVH importer as an independent reference, and the repo pipeline (numpy, then the Blender bake on the stand-in).

    python3 -m pytest studio/choreography/mocap/tests -q
"""
import json
import pathlib
import subprocess
import sys

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
MOCAP = HERE.parent
for p in (MOCAP, HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import bvh_adapter as A          # noqa: E402
import synth_bvh as S            # noqa: E402

IDX = A.IDX


@pytest.fixture(scope="module")
def tmp(tmp_path_factory):
    return tmp_path_factory.mktemp("bvh")


@pytest.fixture(scope="module")
def cmu_bvh(tmp):
    return S.write_bvh(str(tmp / "swing_cmu.bvh"))


def chain_world(t, joints):
    """independent FK from the generator's own angles (no adapter code): world position (cm, file axes) of the last
    joint in `joints`, a root-to-leaf list of CMU names"""
    a, root = S.angles(t)
    off = {n: np.array(o, float) for n, _, o in S.CMU}
    G = S.local_matrix(a["Hips"]); P = np.array(root, float)
    for n in joints[1:]:
        P = P + G @ off[n]
        G = G @ S.local_matrix(a.get(n, (0, 0, 0)))
    return P


def test_parse_counts_and_rest(cmu_bvh):
    b = A.load_bvh(cmu_bvh)
    assert abs(b.fps - 30) < 1e-6
    assert len(b.motion) == int(round(S.DUR * S.FPS)) + 1
    assert len(b.names) == len(S.CMU) + len(S.END)            # End Sites become leaf joints
    P = A.rest_positions(b)
    assert np.allclose(P[b.index("LeftHand")], [3 + 14 + 28 + 26, 95 + 8 + 22 + 18, 0])
    assert np.allclose(P[b.index("Head_End")], [0, 95 + 8 + 22 + 22 + 8 + 20, 0])


@pytest.mark.parametrize("t", [0.0, 0.5, S.PEAK_S, 1.3, 2.2, 2.6])
def test_fk_matches_known_angles(cmu_bvh, t):
    b = A.load_bvh(cmu_bvh)
    _, GP = A.forward_kinematics(b)
    f = int(round(t * S.FPS))
    for chain in (["Hips", "Spine", "Spine1", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"],
                  ["Hips", "Spine", "Spine1", "RightShoulder", "RightArm", "RightForeArm", "RightHand"],
                  ["Hips", "LeftUpLeg", "LeftLeg", "LeftFoot"], ["Hips", "Spine", "Spine1", "Neck", "Head"]):
        want = chain_world(f / S.FPS, chain)
        got = GP[f, b.index(chain[-1])]
        assert np.abs(got - want).max() < 1e-3, (chain[-1], got, want)   # cm; the file keeps 6 decimals


@pytest.mark.parametrize("order", ["XYZ", "YXZ", "ZYX"])
def test_rotation_orders_agree(tmp, cmu_bvh, order):
    ref = A.forward_kinematics(A.load_bvh(cmu_bvh))[1]
    other = A.forward_kinematics(A.load_bvh(S.write_bvh(str(tmp / f"swing_{order}.bvh"), order=order)))[1]
    assert np.abs(ref - other).max() < 1e-3


def test_mixamo_names_give_same_landmarks(tmp, cmu_bvh):
    L1, i1 = A.bvh_to_landmarks(A.load_bvh(cmu_bvh))
    L2, i2 = A.bvh_to_landmarks(A.load_bvh(S.write_bvh(str(tmp / "swing_mixamo.bvh"), mixamo=True)))
    assert i2["roles"]["hand.L"] == "mixamorig:LeftHand"
    assert np.abs(L1 - L2).max() < 1e-5


def test_landmarks_units_axes(cmu_bvh):
    L, info = A.bvh_to_landmarks(A.load_bvh(cmu_bvh))
    assert info["units"] == "cm" and info["up_axis_file"] == [0.0, 1.0, 0.0]
    assert np.isfinite(L).all() and L.shape[1:] == (33, 3)
    r = L[0]
    assert r[IDX["left_shoulder"], 0] > 0 > r[IDX["right_shoulder"], 0]            # his left is +X
    assert r[IDX["nose"], 1] < r[IDX["left_ear"], 1]                               # face to the front (-Y)
    assert r[IDX["left_foot_index"], 1] < r[IDX["left_heel"], 1]
    assert abs(r[IDX["left_foot_index"], 2]) < 0.01                                # toes on the floor (cm file)
    assert r[IDX["left_ear"], 2] > r[IDX["left_shoulder"], 2] > r[IDX["left_hip"], 2] > r[IDX["left_knee"], 2]
    # the known positions, metres, hero axes: wrist at the peak frame
    b = A.load_bvh(cmu_bvh)
    f = int(S.PEAK_S * S.FPS)
    w = chain_world(f / S.FPS, ["Hips", "Spine", "Spine1", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"])
    want = np.array([w[0], -w[2], w[1]]) * 0.01
    assert np.abs(L[f, IDX["left_wrist"]] - want).max() < 1e-5


def test_cli_convert_and_pipeline_reads_it(tmp, cmu_bvh):
    out = tmp / "mace_swing"
    r = subprocess.run([sys.executable, str(MOCAP / "bvh_adapter.py"), cmu_bvh, "--out", str(out), "--fps", "24"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    import freemocap_io as fio
    X = fio.load_body_3d(out)
    assert X.shape == (int(S.DUR * 24) + 1, 33, 3)
    Y, info = fio.to_hero_frame(X)
    assert info["units"] == "mm" and info.get("up_axis") == "z"
    take = json.loads((out / "take.json").read_text())
    assert take["start_s"] == 0 and take["mirror"] is False


def _swing_metrics(X, fs):
    w = 0.5 * (X[:, IDX["left_wrist"]] + X[:, IDX["right_wrist"]])
    ear = 0.5 * (X[:, IDX["left_ear"]] + X[:, IDX["right_ear"]])
    k = int(np.argmax(w[:, 2]))
    return k / fs, w[k, 2] - ear[k, 2], w, float(np.linalg.norm(w[k, :2] - ear[k, :2]))


def test_pipeline_numpy_bhima(tmp, cmu_bvh, record_property):
    out = tmp / "mace_swing_np"
    A.convert(cmu_bvh, out, fps=24)
    res, skel, _ = A.retarget_clip(out, height=1.98, fps=24, hero="bhima")
    rep = res["report"]
    assert rep["frames_out"] == int(S.DUR * 24) + 1
    assert abs(skel.height - 1.98) < 1e-6
    Xo = res["X_out"]
    # segment directions on the hero follow the adapter's landmarks (same hero frame)
    import freemocap_io as fio
    Xa, _ = fio.to_hero_frame(np.load(out / "output_data" / "mediapipe_body_3d_xyz.npy"))
    worst = 0.0
    for a_, b_ in [("left_shoulder", "left_elbow"), ("left_elbow", "left_wrist"), ("right_shoulder", "right_elbow"),
                   ("right_elbow", "right_wrist"), ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
                   ("right_hip", "right_knee"), ("right_knee", "right_ankle")]:
        u = Xa[:, IDX[b_]] - Xa[:, IDX[a_]]; v = Xo[:, IDX[b_]] - Xo[:, IDX[a_]]
        c = (u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1)
        worst = max(worst, float(np.degrees(np.arccos(np.clip(c, -1, 1)))[2:-2].max()))
    record_property("segment_dir_err_deg_max", round(worst, 3))
    assert worst < 4.0, worst                         # 8 Hz smoothing and the foot lock bend a few degrees at most
    # bone lengths are the hero's (Bhima 1.98 m)
    ua = np.linalg.norm(Xo[:, IDX["left_elbow"]] - Xo[:, IDX["left_shoulder"]], axis=1)
    assert np.ptp(ua) < 1e-6 and abs(ua[0] - skel.length("left_shoulder", "left_elbow")) < 1e-6
    # the swing's wrist path peaks overhead, near the wind-up's top
    t_peak, above, w, horiz = _swing_metrics(Xo, 24)
    record_property("wrist_peak_s", round(t_peak, 3)); record_property("wrist_above_ear_m", round(float(above), 3))
    record_property("wrist_peak_horiz_from_head_m", round(horiz, 3))
    assert 0.6 <= t_peak <= 1.3, t_peak                         # inside the wind-up (arms pass overhead twice)
    assert above > 0.05, above                                  # above the head ...
    assert horiz < 0.35, horiz                                  # ... and over it, not out to the side
    ta, above_a, _, _ = _swing_metrics(Xa, 24)                  # the source take peaks in the same window
    assert 0.6 <= ta <= 1.3 and above_a > 0.2
    assert w[int(1.45 * 24), 2] < w[0, 2] + 0.15                  # the strike comes back down in front
    assert w[int(1.45 * 24), 1] < -0.3                            # ... and in front of him (-Y)
    # the side-step: hips travel ~0.40 m scaled by the leg ratio, to his left (+X)
    hip = res["hip_offset"]
    travel = hip[-1, :2] - hip[0, :2]
    record_property("side_step_m", [round(float(v), 3) for v in travel])
    assert 0.35 < np.linalg.norm(travel) < 0.65 and travel[0] > 0.3


bpy = None
try:
    import bpy  # noqa: F811
except Exception:
    pass
needs_bpy = pytest.mark.skipif(bpy is None, reason="bpy not importable")


@needs_bpy
def test_blender_importer_agrees(cmu_bvh):
    """Blender's own BVH importer (independent code) puts the bones where the adapter's FK puts the joints"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_anim.bvh(filepath=cmu_bvh, global_scale=0.01, rotate_mode="NATIVE", axis_forward="-Z", axis_up="Y",
                            use_fps_scale=False, update_scene_duration=True, frame_start=1)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    b = A.load_bvh(cmu_bvh)
    _, GP = A.forward_kinematics(b)
    worst = 0.0
    for f in range(0, len(GP), 6):
        bpy.context.scene.frame_set(f + 1)
        for name in ("LeftHand", "RightHand", "LeftFoot", "Head", "LeftForeArm", "RightLeg"):
            h = np.array(rig.matrix_world @ rig.pose.bones[name].head)
            p = GP[f, b.index(name)] * 0.01
            want = np.array([p[0], -p[2], p[1]])
            worst = max(worst, float(np.abs(h - want).max()))
    assert worst < 1e-4, worst


@needs_bpy
def test_blender_bake_on_standin(tmp, cmu_bvh, record_property):
    out = tmp / "mace_swing_bpy"
    A.convert(cmu_bvh, out, fps=24)
    blend = tmp / "bhima_bvh_mace_swing.blend"
    rig, res, skel, rep = A.retarget_to_blend(out, blend, height=1.98, fps=24, hero="bhima")
    assert blend.exists()
    assert rep["bake"]["bake_fidelity_deg_max"] < 0.5
    record_property("bake_fidelity_deg", rep["bake"]["bake_fidelity_deg_max"])
    sc = bpy.context.scene
    Xo = res["X_out"]
    worst, worst_dir = 0.0, 0.0
    hip0 = res["hip_offset"]
    for f in range(0, len(Xo), 4):
        sc.frame_set(f + 1)
        for bone, a_, b_ in (("upper_arm_fk.L", "left_shoulder", "left_elbow"), ("forearm_fk.R", "right_elbow", "right_wrist"),
                             ("thigh_fk.L", "left_hip", "left_knee"), ("shin_fk.R", "right_knee", "right_ankle")):
            pb = rig.pose.bones[bone]
            d = np.array((rig.matrix_world @ pb.tail) - (rig.matrix_world @ pb.head))
            v = Xo[f, IDX[b_]] - Xo[f, IDX[a_]]
            ang = np.degrees(np.arccos(np.clip(d @ v / np.linalg.norm(d) / np.linalg.norm(v), -1, 1)))
            worst_dir = max(worst_dir, float(ang))
        hw = np.array(rig.matrix_world @ rig.pose.bones["hand_fk.L"].head)
        worst = max(worst, float(np.linalg.norm(hw - Xo[f, IDX["left_wrist"]])))
    record_property("rig_wrist_err_m", round(worst, 4)); record_property("rig_dir_err_deg", round(worst_dir, 3))
    assert worst_dir < 1.0, worst_dir
    assert worst < 0.03, worst
