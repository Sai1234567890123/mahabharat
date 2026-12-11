"""retarget_core on synthetic takes with known ground truth (pure numpy, no bpy)."""
import math

import numpy as np
import pytest

import retarget_core as rc
import synth_mocap as sm

FS = 60.0


@pytest.fixture(scope="module")
def bow():
    return sm.bow_draw_take()


@pytest.fixture(scope="module")
def kneel():
    return sm.kneel_rise_take()


def clean_pipeline(noisy, fs=FS, cutoff=8.0):
    X, bad = rc.reject_outliers(noisy)
    X, filled = rc.fill_gaps(X, max_gap=12)
    return rc.smooth(X, fs, cutoff=cutoff), bad, filled


def angle_between(a, b):
    a = a / np.linalg.norm(a, axis=-1, keepdims=True); b = b / np.linalg.norm(b, axis=-1, keepdims=True)
    return np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))


# ---- gaps, outliers, smoothing --------------------------------------------------------------------------------------------
def test_fill_gaps_cubic_and_linear(bow):
    X = bow.copy()
    j = rc.IDX["right_wrist"]
    X[150:156, j] = np.nan                       # 6 frames: filled
    X[200:220, j] = np.nan                       # 20 frames: too long for max_gap=12
    Y, filled = rc.fill_gaps(X, max_gap=12, method="cubic")
    err = np.linalg.norm(Y[150:156, j] - bow[150:156, j], axis=1)
    assert filled[150:156, j].all() and err.max() < 0.003          # < 3 mm on a smooth arc
    assert np.isnan(Y[200:220, j]).all() and not filled[200:220, j].any()
    Yl, _ = rc.fill_gaps(X, max_gap=12, method="linear")
    assert np.linalg.norm(Yl[150:156, j] - bow[150:156, j], axis=1).max() < 0.01
    E = bow.copy(); E[:4, 0] = np.nan; E[-3:, 0] = np.nan       # gaps at the ends are held
    Ye, fe = rc.fill_gaps(E, max_gap=12)
    assert np.allclose(Ye[:4, 0], bow[4, 0]) and np.allclose(Ye[-3:, 0], bow[-4, 0]) and fe[:4, 0].all()


def test_reject_outliers_finds_spikes_not_fast_motion(bow):
    pre, _ = sm.clap_prefix(bow)
    clean = np.concatenate([pre, bow])                               # includes the fast clap and the release snap
    _, bad = rc.reject_outliers(clean)
    assert bad.sum() == 0                                            # no false alarms on clean fast motion
    noisy = sm.corrupt(clean, noise_mm=0.0, gaps=())
    _, bad = rc.reject_outliers(noisy)
    for f, name in ((90, "right_wrist"), (160, "left_ankle"), (250, "nose")):
        assert bad[f, rc.IDX[name]]
    assert bad.sum() <= 6


def test_velocity_zscore_outliers(bow):
    noisy = sm.corrupt(bow, noise_mm=3.0, gaps=())
    _, bad = rc.reject_outliers(noisy, method="velocity")
    for f, name in ((90, "right_wrist"), (160, "left_ankle"), (250, "nose")):
        assert bad[f, rc.IDX[name]], name
    assert bad.sum() <= 6
    pre, _ = sm.clap_prefix(bow)
    _, bad = rc.reject_outliers(np.concatenate([pre, bow]), method="velocity")
    assert bad.sum() == 0                                            # the clap and the release are real, fast motion


def test_aim_directions_are_unit_segments(bow):
    A = rc.aim_directions(bow)
    assert np.allclose(np.linalg.norm(A["forearm_fk.R"], axis=1), 1)
    d = rc.point(bow, "right_wrist") - rc.point(bow, "right_elbow")
    assert np.allclose(A["forearm_fk.R"], d / np.linalg.norm(d, axis=1, keepdims=True))


def test_cli_numpy_only(tmp_path):
    """the command line without Blender: reports, captured data and moves_captured.py"""
    import json
    import retarget_freemocap_10moves as R
    clips = tmp_path / "clips"
    X = sm.bow_draw_take(); pre, _ = sm.clap_prefix(X)
    od = clips / "move02_full_draw" / "output_data"; od.mkdir(parents=True)
    np.save(od / "mediapipe_body_3d_xyz.npy", sm.to_freemocap_frame(sm.corrupt(np.concatenate([pre, X]))))
    summary = R.main(["--clips", str(clips), "--moves", "2,3", "--out", str(tmp_path / "out"), "--no-blender"])
    assert [s["status"] for s in summary] == ["pass", "missing"]
    rep = json.loads((tmp_path / "out" / "reports" / "move02_full_draw.json").read_text())
    assert "bake" not in rep and rep["checks_passed"] == rep["checks_total"]
    gen = (tmp_path / "out" / "moves_captured.py").read_text()
    assert "def move02_full_draw(h, t):" in gen
    data = json.loads((tmp_path / "out" / "captured" / "move02_full_draw.json").read_text())
    assert len(data["aim"]["forearm_fk.R"]) == data["frames"]


def test_butter2_matches_reference_coefficients():
    b, a = rc.butter2(6.0, 60.0)                                     # scipy.signal.butter(2, 0.2)
    assert np.allclose(b, [0.06745527, 0.13491055, 0.06745527], atol=1e-7)
    assert np.allclose(a, [1.0, -1.1429805, 0.4128016], atol=1e-7)
    const = np.full((40, 3), 2.5)
    assert np.allclose(rc.smooth(const, 60.0), 2.5)                 # no edge transient


@pytest.mark.parametrize("method", ["butter", "savgol", "one_euro"])
def test_smoothing_reduces_jitter_and_error(bow, method):
    noisy = sm.corrupt(bow, noise_mm=8.0, gaps=(), spikes=())
    sm_ = rc.smooth(noisy, FS, cutoff=6.0, method=method)
    j_noisy, j_sm = rc.jitter_rms(noisy), rc.jitter_rms(sm_)
    e_noisy = np.sqrt(np.mean(np.sum((noisy - bow) ** 2, -1)))
    e_sm = np.sqrt(np.mean(np.sum((sm_ - bow) ** 2, -1)))
    assert j_sm < 0.35 * j_noisy
    assert e_sm < 0.8 * e_noisy


def test_resample_60_to_24(bow):
    Y = rc.resample(bow, 60, 24)
    assert len(Y) == int((len(bow) - 1) / 60 * 24) + 1
    assert np.allclose(Y[5], bow[int(5 * 60 / 24)] * 0.5 + bow[int(5 * 60 / 24) + 1] * 0.5)


# ---- skeleton, floor, feet ------------------------------------------------------------------------------------------------
def test_normalize_bone_lengths_gives_hero_lengths_and_keeps_directions(bow):
    skel = rc.HeroSkeleton()
    Y, k = rc.normalize_bone_lengths(bow, skel)
    for a, b in rc.REPORT_SEGMENTS:
        L = np.linalg.norm(rc.point(Y, a) - rc.point(Y, b), axis=1)
        assert np.allclose(L, skel.length(a, b), atol=1e-9), (a, b)
    for a, b in (("left_shoulder", "left_elbow"), ("right_elbow", "right_wrist"), ("left_knee", "left_ankle")):
        assert angle_between(rc.point(Y, b) - rc.point(Y, a), rc.point(bow, b) - rc.point(bow, a)).max() < 1e-4
    leg_p = sm.THIGH + sm.SHIN
    assert abs(k - (skel.length("left_hip", "left_knee") + skel.length("left_knee", "left_ankle")) / leg_p) < 1e-3


def test_floor_align(kneel):
    lifted = kneel + np.array([0, 0, 0.37])
    Y, shift = rc.floor_align(lifted)
    assert abs(shift + 0.37) < 0.01
    assert abs(np.percentile(rc.foot_heights(Y), 2)) < 1e-9


def test_contacts_and_foot_lock_remove_slide(bow):
    X = bow.copy()
    j = [rc.IDX[n] for n in rc.FOOT_POINTS["L"]]
    drift = np.zeros((len(X), 3)); drift[:, 0] = np.linspace(0, 0.03, len(X))   # 3 cm slow slide of the planted foot
    X[:, j] += drift[:, None]
    con = rc.detect_contacts(X, FS, "L")
    assert con.mean() > 0.9
    before, _ = rc.foot_slide(X, con, "L")
    Y = rc.foot_lock(X, con, "L")
    after, _ = rc.foot_slide(Y, con, "L")
    assert before > 0.025 and after < 0.002
    for a, b in (("left_hip", "left_knee"), ("left_knee", "left_ankle")):          # IK keeps the leg rigid
        L0 = np.linalg.norm(rc.point(X, a) - rc.point(X, b), axis=1)
        L1 = np.linalg.norm(rc.point(Y, a) - rc.point(Y, b), axis=1)
        assert np.abs(L1 - L0).max() < 1e-6


def test_two_bone_ik_reaches_and_keeps_lengths():
    rng = np.random.default_rng(3)
    a = rng.normal(0, 0.1, (50, 3)); b = a + [0, 0, -0.44]; c = b + [0, -0.05, -0.42]
    t = a + rng.normal(0, 0.25, (50, 3)) * [1, 1, 0] + [0, 0, -0.6]
    b2, c2 = rc.two_bone_ik(a, b, c, t)
    assert np.allclose(np.linalg.norm(b2 - a, axis=1), 0.44)
    assert np.allclose(np.linalg.norm(c2 - b2, axis=1), np.linalg.norm(c - b, axis=1))
    reach = np.linalg.norm(t - a, axis=1) < 0.44 + np.linalg.norm(c - b, axis=1) - 1e-3
    assert np.linalg.norm(c2 - t, axis=1)[reach].max() < 1e-6


# ---- rotations ---------------------------------------------------------------------------------------------------------------
def test_quaternion_round_trip():
    rng = np.random.default_rng(1)
    q = rng.normal(size=(20, 4)); q /= np.linalg.norm(q, axis=1, keepdims=True)
    R = rc.quat_to_mat(q)
    q2 = rc.mat_to_quat(R)
    assert np.allclose(rc.quat_to_mat(q2), R, atol=1e-9)
    assert all(np.dot(q2[i], q2[i - 1]) >= 0 for i in range(1, len(q2)))        # hemisphere continuity


def test_triad_exact_primary_and_plane():
    rng = np.random.default_rng(2)
    a0, b0, a1, b1 = (rng.normal(size=(30, 3)) for _ in range(4))
    Q = rc.triad(a0, b0, a1, b1)
    assert np.allclose(Q @ np.swapaxes(Q, -1, -2), np.eye(3), atol=1e-9)
    assert np.allclose(np.linalg.det(Q), 1)
    got = np.einsum("fij,fj->fi", Q, a0 / np.linalg.norm(a0, axis=1, keepdims=True))
    assert np.allclose(got, a1 / np.linalg.norm(a1, axis=1, keepdims=True), atol=1e-9)
    n0 = np.cross(a0, b0); n1 = np.cross(a1, b1)
    assert angle_between(np.einsum("fij,fj->fi", Q, n0), n1).max() < 1e-4


def recovered_dirs(X, skel, bone, a, b):
    Q = rc.bone_rotations(X, skel, [bone])[bone]
    d0 = skel.p(b) - skel.p(a)
    return np.einsum("fij,j->fi", Q, d0 / np.linalg.norm(d0))


@pytest.mark.parametrize("take", ["bow", "kneel"])
def test_recovered_angles_within_tolerance(take, bow, kneel, request):
    """the full clean-up on a corrupted take recovers limb directions and elbow/knee angles of the ground truth"""
    truth = bow if take == "bow" else kneel
    noisy = sm.corrupt(truth, seed=7)
    clean, _, _ = clean_pipeline(noisy)
    skel = rc.HeroSkeleton()
    Y, _ = rc.normalize_bone_lengths(clean, skel)
    errs = {}
    for bone, a, b in (("upper_arm_fk.L", "left_shoulder", "left_elbow"), ("forearm_fk.L", "left_elbow", "left_wrist"),
                       ("upper_arm_fk.R", "right_shoulder", "right_elbow"), ("forearm_fk.R", "right_elbow", "right_wrist"),
                       ("thigh_fk.L", "left_hip", "left_knee"), ("shin_fk.L", "left_knee", "left_ankle"),
                       ("thigh_fk.R", "right_hip", "right_knee"), ("shin_fk.R", "right_knee", "right_ankle")):
        d = recovered_dirs(Y, skel, bone, a, b)
        errs[bone] = angle_between(d, rc.point(truth, b) - rc.point(truth, a))
    allerr = np.concatenate(list(errs.values()))
    assert np.mean(allerr) < 3.0 and np.percentile(allerr, 95) < 7.0, {k: float(v.mean()) for k, v in errs.items()}
    # joint angles from the recovered bone directions
    for (up, lo, a, b, c) in (("upper_arm_fk.R", "forearm_fk.R", "right_shoulder", "right_elbow", "right_wrist"),
                              ("thigh_fk.R", "shin_fk.R", "right_hip", "right_knee", "right_ankle"),
                              ("thigh_fk.L", "shin_fk.L", "left_hip", "left_knee", "left_ankle")):
        du = recovered_dirs(Y, skel, up, a, b); dl = recovered_dirs(Y, skel, lo, b, c)
        rec = 180 - angle_between(du, dl)
        tru = rc.joint_angle(truth, a, b, c)
        assert np.mean(np.abs(rec - tru)) < 3.0 and np.percentile(np.abs(rec - tru), 95) < 8.0, (b, np.mean(np.abs(rec - tru)))
    request.node.user_properties.append(("mean_dir_err_deg", float(np.mean(allerr))))


def test_twist_follows_bend_plane(bow):
    """the full rotation (with twist) of a bent forearm recovered from a noisy take matches the clean one"""
    skel = rc.HeroSkeleton()
    Qt = rc.bone_rotations(bow, skel, ["forearm_fk.R", "upper_arm_fk.R"])
    clean, _, _ = clean_pipeline(sm.corrupt(bow, seed=3))
    Qn = rc.bone_rotations(clean, skel, ["forearm_fk.R", "upper_arm_fk.R"])
    for b in Qt:
        ang = rc.rot_angle(np.swapaxes(Qt[b], -1, -2) @ Qn[b])
        assert np.median(ang) < 4.0, (b, np.median(ang))


def test_hero_rest_pose_gives_identity():
    skel = rc.HeroSkeleton()
    Q = rc.bone_rotations(np.repeat(skel.rest[None], 3, 0), skel)
    for b, R in Q.items():
        assert rc.rot_angle(R).max() < 1e-6, b


def test_anchor_ik_keeps_hand_at_cheek(bow):
    skel = rc.HeroSkeleton()
    Y, _ = rc.normalize_bone_lengths(bow, skel)                     # hero arms are shorter: the hand misses the cheek
    d_before = np.linalg.norm(rc.point(Y, "hand_r") - rc.point(Y, "mouth_right"), axis=1)
    Z, w = rc.anchor_ik(Y, bow, "R", "mouth_right")
    d_after = np.linalg.norm(rc.point(Z, "hand_r") - rc.point(Z, "mouth_right"), axis=1)
    d_truth = np.linalg.norm(rc.point(bow, "hand_r") - rc.point(bow, "mouth_right"), axis=1)
    hold = slice(100, 200)
    assert (w[hold] > 0.99).all()
    assert d_before[hold].mean() > 0.10
    assert np.abs(d_after[hold] - d_truth[hold]).max() < 0.005
    for a, b in (("right_shoulder", "right_elbow"), ("right_elbow", "right_wrist")):
        assert np.allclose(np.linalg.norm(rc.point(Z, a) - rc.point(Z, b), axis=1), skel.length(a, b), atol=1e-6)


def test_mirror(bow):
    M = rc.mirror(bow)
    assert np.allclose(rc.mirror(M), bow)
    assert np.allclose(M[:, rc.IDX["left_wrist"]], bow[:, rc.IDX["right_wrist"]] * [-1, 1, 1])
    assert np.allclose(M[:, rc.IDX["nose"]], bow[:, rc.IDX["nose"]] * [-1, 1, 1])


def test_quality_metrics(bow):
    noisy = sm.corrupt(bow, noise_mm=5.0, gaps=(), spikes=())
    assert rc.jitter_rms(noisy) > 5 * rc.jitter_rms(bow)
    cv = rc.bone_length_cv(bow)
    assert max(cv.values()) < 1e-6
    cvn = rc.bone_length_cv(noisy)
    assert 0.5 < max(cvn.values()) < 20
    h = rc.heading(bow)
    assert np.abs(h[:5]).max() < 1.0                                # synthetic performer faces -Y


def test_process_take_mirrors_a_left_handed_draw_and_survives_missing_heels():
    import moves_map as mm
    import retarget_freemocap_10moves as R
    X = sm.bow_draw_take(); pre, _ = sm.clap_prefix(X)
    left = rc.mirror(np.concatenate([pre, X]))                     # performer drew with the left hand
    left[:, [rc.IDX["left_heel"], rc.IDX["right_heel"]]] = np.nan    # and the tracker lost both heels
    res = R.process_take(sm.to_freemocap_frame(sm.corrupt(left, gaps=())), mm.get(2), rc.HeroSkeleton())
    rep = res["report"]
    assert rep["mirrored"] is True
    assert set(rep["clean"]["substituted_landmarks"]) == {"left_heel", "right_heel"}
    assert rep["checks_passed"] == rep["checks_total"] and rep["status"] == "warn"
    assert all(np.isfinite(Q).all() for Q in res["Q"].values())
