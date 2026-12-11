"""Round 2: per-phase smoothing, finger poses, root yaw on the root bone, foot IK snap, deform-only export."""
import json
import math
import pathlib

import numpy as np
import pytest

import moves_map as mm
import retarget_core as rc
import retarget_freemocap_10moves as R
import synth_mocap as sm
import synth_session as ss

REPO = pathlib.Path(__file__).resolve().parents[4]
ARJUNA = REPO / "studio" / "cast" / "arjuna" / "model" / "rig" / "arjuna_hero_v4.blend"
FS = 60.0


# ---- per-phase smoothing (numpy) ---------------------------------------------------------------------------------------------
def _fixed_vs_phased(move_id, take, seed):
    mv = mm.get(move_id)
    T = take()
    Y = sm.corrupt(T, seed=seed)
    Y, _ = rc.reject_outliers(Y, fs=FS)
    Y, _ = rc.fill_gaps(Y, 12, "cubic")
    base = mv["hints"]["cutoff_hz"]
    A = rc.smooth(Y, FS, base)
    sched = mm.filter_schedule(mv, A, FS)
    B, curve = rc.smooth_phased(Y, FS, base, [x[:3] for x in sched])
    ph = mm.find_phases(mv, T, FS)
    hs, he = ph["hold"]; rs, re_ = ph["release"]
    peak = lambda Z: rc.speed(Z, "hand_r", FS)[rs - 10:re_].max()

    def hold_jitter(Z):                                  # RMS 2nd difference of the string hand while it is held (mm)
        h = rc.point(Z, "hand_r")[hs + 6:he - 6]
        return 1000 * float(np.sqrt(np.mean(np.sum(np.diff(h, 2, axis=0) ** 2, 1))))
    return dict(truth=peak(T), fixed=peak(A), phased=peak(B), jit_fixed=hold_jitter(A), jit_phased=hold_jitter(B),
                sched=sched, curve=curve, hold=(hs, he))


@pytest.mark.parametrize("move_id,take", [("move02", sm.bow_draw_take), ("move04", ss.ear_draw_take)])
def test_phase_filter_keeps_release_snap_and_calms_hold(move_id, take, record_property):
    rows = [_fixed_vs_phased(move_id, take, seed) for seed in range(4)]
    for r in rows:
        names = {n for *_, n in r["sched"]}
        assert {"hold", "release"} <= names
        assert abs(r["phased"] / r["truth"] - 1) < 0.08, r                  # release peak velocity within 8 %
        assert r["fixed"] < r["phased"]                                    # one cutoff for the take blunts it
        assert r["jit_phased"] < 0.6 * r["jit_fixed"], r                   # hold jitter falls by over 40 %
        hs, he = r["hold"]
        assert r["curve"][(hs + he) // 2] == pytest.approx(3.0)
    record_property("release_peak_err_pct_fixed", round(100 * np.mean([r["fixed"] / r["truth"] - 1 for r in rows]), 1))
    record_property("release_peak_err_pct_phased", round(100 * np.mean([r["phased"] / r["truth"] - 1 for r in rows]), 1))
    record_property("hold_jitter_mm_fixed_phased", [round(np.mean([r["jit_fixed"] for r in rows]), 2),
                                                    round(np.mean([r["jit_phased"] for r in rows]), 2)])


def test_smooth_phased_matches_plain_filter_without_segments():
    X = sm.corrupt(sm.bow_draw_take(), seed=1)
    X, _ = rc.fill_gaps(X, 12, "cubic"); X, _ = rc.fill_gaps(X, 10 ** 9, "linear")
    a, c = rc.smooth_phased(X, FS, 6.0, [])
    assert np.allclose(a, rc.smooth(X, FS, 6.0)) and np.all(c == 6.0)
    b, c = rc.smooth_phased(X, FS, 6.0, [(100, 160, 3.0)])
    assert np.allclose(b[:80], a[:80]) and c[130] == 3.0 and 3.0 < c[96] < 6.0     # ramps in, untouched far away


def test_cli_phase_filter_off_is_one_cutoff(tmp_path):
    clips = tmp_path / "clips"
    ss.write_session(clips, moves="2")
    R.main(["--clips", str(clips), "--moves", "2", "--out", str(tmp_path / "on"), "--no-blender"])
    R.main(["--clips", str(clips), "--moves", "2", "--out", str(tmp_path / "off"), "--no-blender", "--phase-filter", "off"])
    on = json.loads((tmp_path / "on" / "reports" / "move02_full_draw.json").read_text())
    off = json.loads((tmp_path / "off" / "reports" / "move02_full_draw.json").read_text())
    assert "per phase" in on["clean"]["smoothing"] and on["clean"]["filter_phases"]
    assert "per phase" not in off["clean"]["smoothing"] and not off["clean"]["filter_phases"]
    assert on["status"] == off["status"] == "pass"


# ---- finger poses (numpy) ----------------------------------------------------------------------------------------------------
def _processed(move_id, seed=0):
    _, raw, _ = ss.take_with_damage(move_id, seed=seed)
    return R.process_take(raw, mm.get(move_id), rc.HeroSkeleton())


def test_finger_keys_follow_the_releases():
    res = _processed("move02")
    k = res["report"]["fingers"]
    assert k["L"] == [[0, "grip"]]
    assert [p for _, p in k["R"]][:5] == ["draw", "draw", "open", "open", "relaxed"]
    rel = mm.release_frames(res["X_out"], 24)
    assert len(rel) == 1
    ph = res["report"]["phases"]["release"][0] * 24 / FS                    # hold end, at 24 fps
    assert abs(rel[0] - ph) <= 3
    fg = res["fingers"]
    r = rel[0]
    assert fg["f_index.02.R"][r - 3] == pytest.approx(68) and fg["f_index.02.R"][r + 2] == pytest.approx(3)
    assert np.allclose(fg["f_middle.02.L"], 86)                             # bow grip held all through
    v3 = _processed("move03")
    assert len(mm.release_frames(v3["X_out"], 24)) == 3                       # three loosings in the volley
    assert [p for _, p in v3["report"]["fingers"]["R"]].count("open") == 6
    palm = _processed("move08")["fingers"]
    assert palm["f_index.02.R"][-1] == 0.0 and palm["f_index.02.R"][0] > 10
    fist = _processed("move09")["fingers"]
    assert fist["f_ring.02.L"][0] == fist["f_ring.02.R"][-1] == 92


# ---- Blender -----------------------------------------------------------------------------------------------------------------
def _fresh():
    bpy = pytest.importorskip("bpy", exc_type=ImportError)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.setup_scene(24)
    return bpy


def _turning_take(deg=90.0):
    """a wait-palm take whose whole body turns `deg` about the hips (his left) during 0.6-2.4 s"""
    X = ss.wait_palm_take(seconds=3.2)
    t = np.arange(len(X)) / FS
    out = X.copy()
    for i, tt in enumerate(t):
        a = math.radians(deg * sm._ease(tt, 0.6, 2.4))
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        c = rc.point(X[i:i + 1], "hip_c")[0] * [1, 1, 0]
        out[i] = (X[i] - c) @ Rz.T + c
    pre, _ = sm.clap_prefix(out)
    return sm.to_freemocap_frame(sm.corrupt(np.concatenate([pre, out]), seed=2))


def _yaw_of(M):
    x = M.to_3x3().col[0]
    return math.degrees(math.atan2(x[1], x[0]))


def test_root_yaw_goes_on_the_root_bone(record_property):
    bpy = _fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    res = R.process_take(_turning_take(90.0), mm.get(5), skel)
    b = R.bake_action(rig, res, "MOV_turn", root_motion="root", root_yaw=True)
    assert b["bake_fidelity_deg_max"] < 0.5                                # every FK bone keeps its world rotation
    assert 80 < b["root_yaw_deg_range"][1] < 100
    want = rc.root_yaw(res["X_out"])
    pb = rig.pose.bones
    err, torso_twist = [], []
    for f in range(0, len(want), 4):
        bpy.context.scene.frame_set(1 + f)
        rr = pb["root"].matrix @ rig.data.bones["root"].matrix_local.inverted()
        err.append(abs(_yaw_of(rr) - want[f]))
        local = rr.inverted() @ pb["torso"].matrix @ rig.data.bones["torso"].matrix_local.inverted()
        torso_twist.append(abs(_yaw_of(local)))
    record_property("root_yaw_err_deg_max", max(err))
    record_property("torso_twist_left_deg_max", max(torso_twist))
    assert max(err) < 0.5, max(err)
    assert max(torso_twist) < 8.0, max(torso_twist)                         # the turn is on the root, not the torso
    b2 = R.bake_action(rig, res, "MOV_turn_noyaw", root_motion="root", root_yaw=False)
    assert "root_yaw_deg_range" not in b2


def test_foot_ik_keys_follow_fk_and_hold_planted_feet():
    bpy = _fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    res = _processed("move06", seed=1)
    b = R.bake_action(rig, res, "MOV_ik", root_motion="root", foot_ik="key")
    st = b["foot_ik"]
    assert st["mode"] == "key" and st["L"]["planted_runs"] >= 1 and st["R"]["planted_runs"] >= 1
    pb = rig.pose.bones
    X = res["X_out"]
    floor = float(np.nanpercentile(rc.foot_heights(X), 2.0))
    for S in "LR":
        con = rc.detect_contacts(X, 24, S, floor_z=floor, min_frames=2)
        ik, fk = [], []
        for f in range(len(X)):
            bpy.context.scene.frame_set(1 + f)
            ik.append(np.array(pb[f"foot_ik.{S}"].head)); fk.append(np.array(pb[f"foot_fk.{S}"].head))
        ik, fk = np.array(ik), np.array(fk)
        free = ~con
        assert np.abs(ik[free] - fk[free]).max() < 1e-4                    # off the floor: exactly on the FK foot
        for s, e in rc._runs(con):
            assert np.abs(ik[s:e] - ik[s]).max() < 1e-5                    # planted: held still
            assert np.linalg.norm(ik[s:e] - fk[s:e], axis=1).max() < 0.03  # and within 3 cm of the FK foot


@pytest.mark.skipif(not ARJUNA.exists(), reason="hero rig not in this checkout")
def test_foot_ik_on_real_arjuna_rig_removes_planted_slide(record_property):
    bpy = _fresh()
    rig = R.load_hero_rig(ARJUNA, "arjuna")
    skel = R.skeleton_from_rig(rig, "arjuna")
    _, raw, _ = ss.take_with_damage("move06", seed=1)
    res = R.process_take(raw, mm.get(6), skel)
    pb = rig.pose.bones

    def feet(mode):
        b = R.bake_action(rig, res, f"MOV_{mode}", root_motion="root", foot_ik=mode, fingers=res["fingers"])
        P = {S: [] for S in "LR"}
        for f in range(b["frame_start"], b["frame_end"] + 1):
            bpy.context.scene.frame_set(f)
            for S in "LR":
                P[S].append(np.array(rig.matrix_world @ pb[f"DEF-foot.{S}"].head))
        return {S: np.array(v) for S, v in P.items()}
    fk, ik = feet("key"), feet("ik")
    assert pb["thigh_parent.L"]["IK_FK"] == 0.0 and bool(pb["thigh_parent.L"]["pole_vector"])
    X = res["X_out"]
    floor = float(np.nanpercentile(rc.foot_heights(X), 2.0))
    slide = {"fk": 0.0, "ik": 0.0}
    for S in "LR":
        con = rc.detect_contacts(X, 24, S, floor_z=floor, min_frames=2)
        for s, e in rc._runs(con):
            slide["fk"] = max(slide["fk"], float(np.linalg.norm(fk[S][s:e, :2] - fk[S][s, :2], axis=1).max()))
            slide["ik"] = max(slide["ik"], float(np.linalg.norm(ik[S][s:e, :2] - ik[S][s, :2], axis=1).max()))
        assert np.linalg.norm(ik[S] - fk[S], axis=1).mean() < 0.02          # IK legs land where the FK legs were
    record_property("arjuna_planted_slide_cm_fk_ik", [round(100 * slide["fk"], 3), round(100 * slide["ik"], 3)])
    assert slide["ik"] < 0.001 and slide["ik"] < slide["fk"]


def test_fingers_keyed_on_standin():
    bpy = _fresh()
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    for fn in mm.FINGERS:
        for k in ("01", "02", "03"):
            assert f"{fn}.{k}.L" in rig.data.bones and f"{fn}.{k}.R" in rig.data.bones
    res = _processed("move02")
    b = R.bake_action(rig, res, "MOV_fingers", fingers=res["fingers"])
    assert b["fingers"]["bones"] == 30
    r = mm.release_frames(res["X_out"], 24)[0]
    pb = rig.pose.bones

    def curl(name, f):
        bpy.context.scene.frame_set(1 + f)
        q = pb[name].rotation_quaternion
        return math.degrees(2 * math.atan2(q.x, q.w))
    assert curl("f_index.02.R", r - 4) == pytest.approx(68, abs=0.1)     # hooked on the string
    assert curl("f_index.02.R", r + 2) == pytest.approx(3, abs=0.1)      # open on the loose
    assert curl("f_pinky.02.L", 5) == pytest.approx(90, abs=0.1)          # bow grip
    assert curl("f_pinky.02.L", r + 2) == pytest.approx(90, abs=0.1)


def test_deform_only_export_on_standin(tmp_path):
    bpy = _fresh()
    import export_validator as ev
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    res = _processed("move07", seed=2)
    b = R.bake_action(rig, res, "MOV_move07_jump_wheel_heave", root_motion="root", root_yaw=True, foot_ik="key")
    hip = res["hip_offset"]
    travel = float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0)))
    rep = ev.export_and_validate(rig, b["action"], tmp_path, fps=24, height=skel.height, root_travel=travel,
                                 deform_only=True)
    assert rep["passed"], json.dumps({"fbx": rep["fbx"]["checks"], "glb": rep["glb"]["checks"]}, default=str)[:2000]
    assert "foot_ik.L" not in rep["export"]["bones"] and "root" in rep["export"]["bones"]
    assert rep["deform_only"]["head_error_m_max"] < 1e-4
    assert rep["fbx"]["facts"]["root_travel_m"] >= 0.8 * travel - 0.01
    assert {c["id"] for c in rep["glb"]["checks"]} >= {"deform_only"}
    assert (tmp_path / "MOV_move07_jump_wheel_heave.fbx").exists()
    assert not any(o.name.endswith("_DEF") for o in bpy.data.objects)        # the copy is cleaned up
    assert bpy.data.actions["MOV_move07_jump_wheel_heave"].users >= 1


@pytest.mark.skipif(not ARJUNA.exists(), reason="hero rig not in this checkout")
def test_deform_only_catches_helpers(tmp_path):
    """the full Rigify export keeps MCH-/ORG- parents; the deform-only check must flag them"""
    _fresh()
    import export_validator as ev
    rig = R.load_hero_rig(ARJUNA, "arjuna")
    skel = R.skeleton_from_rig(rig, "arjuna")
    res = R.process_take(ss.take_with_damage("move02", seed=0)[1], mm.get(2), skel)
    b = R.bake_action(rig, res, "MOV_move02_full_draw")
    ex = ev.export_fbx_glb(rig, b["action"], tmp_path / "full", fps=24)
    assert any(n.startswith(("MCH-", "ORG-")) for n in ex["bones"])
    ok, checks, _ = ev.check_fbx_in_blender(ex["fbx"], fps=24, expect_bones=ex["bones"], frame_range=ex["frame_range"],
                                            segment_sum=ex["segment_sum_m"], connected=ex["connected_bones"],
                                            forbid_prefixes=ev.DEFORM_FORBID)
    assert not ok and {c["id"] for c in checks if not c["passed"]} == {"deform_only"}
    rep = ev.export_and_validate(rig, b["action"], tmp_path / "def", fps=24, height=1.85, deform_only=True)
    assert rep["passed"] and len(rep["export"]["bones"]) < len(ex["bones"])
