"""freemocap_io: file layouts, units and axes, clap sync and camera offsets (pure numpy, synthetic data)."""
import numpy as np
import pytest

import freemocap_io as fio
import retarget_core as rc
import synth_mocap as sm

FS = 60.0


@pytest.fixture(scope="module")
def take():
    X = sm.bow_draw_take()
    pre, clap = sm.clap_prefix(X)
    return np.concatenate([pre, X]), clap


def write_csv(path, X):
    head = ",".join(f"{n}_{a}" for n in rc.MP33 for a in "xyz")
    rows = [",".join("" if not np.isfinite(v) else f"{v:.4f}" for v in f.ravel()) for f in X]
    path.write_text(head + "\n" + "\n".join(rows) + "\n")


def test_load_npy_csv_and_namings(tmp_path, take):
    X = sm.to_freemocap_frame(take[0])
    X[10, 3] = np.nan
    s1 = tmp_path / "move02_full_draw" / "recording_10_00_00" / "output_data"; s1.mkdir(parents=True)
    np.save(s1 / "mediapipe_body_3d_xyz.npy", X)
    assert fio.find_body_file(tmp_path / "move02_full_draw").name == "mediapipe_body_3d_xyz.npy"
    a = fio.load_body_3d(tmp_path / "move02_full_draw")
    assert a.shape == X.shape and np.allclose(a, X, equal_nan=True)
    s2 = tmp_path / "csv" / "output_data"; s2.mkdir(parents=True)
    write_csv(s2 / "mediapipe_body_3d_xyz.csv", X)
    b = fio.load_body_3d(tmp_path / "csv")
    assert np.allclose(b, X, atol=1e-3, equal_nan=True) and np.isnan(b[10, 3]).all()
    s3 = tmp_path / "new" / "output_data"; s3.mkdir(parents=True)
    np.save(s3 / "rtmpose_body_3d_xyz.npy", X)                    # newer <tracker>_body_3d_xyz.npy naming
    assert np.allclose(fio.load_body_3d(tmp_path / "new"), X, equal_nan=True)
    s4 = tmp_path / "old" / "output_data"; s4.mkdir(parents=True)
    big = np.concatenate([X, np.zeros((len(X), 510, 3))], 1)       # 0.x layout: body + hands + face
    np.save(s4 / "mediapipe3dData_numFrames_numTrackedPoints_spatialXYZ.npy", big)
    assert np.allclose(fio.load_body_3d(tmp_path / "old"), X, equal_nan=True)
    with pytest.raises(FileNotFoundError):
        fio.load_body_3d(tmp_path / "empty_dir_that_is_missing")


def test_to_hero_frame_recovers_axes_units_and_facing(take):
    X = take[0]
    for yaw in (35.0, -120.0, 179.0):
        fm = sm.to_freemocap_frame(X, yaw_deg=yaw)
        Y, info = fio.to_hero_frame(fm)
        assert info["units"] == "mm" and info["up_axis"] == "y"
        assert abs(abs(info["yaw_removed_deg"]) - abs(((yaw + 180) % 360) - 180)) < 1.0
        ref = X - rc.point(X, "hip_c")[0] * [1, 1, 0]
        dz = np.median(Y[..., 2] - ref[..., 2])                       # height offset: floor_align's job, later
        assert np.abs(Y - ref - [0, 0, dz]).max() < 0.002             # metres, Z up, facing -Y, hips at the origin
    Ym, info = fio.to_hero_frame(X * 1.0)                           # already metres and Z up
    assert info["units"] == "m" and info["up_axis"] == "z"


def test_explicit_up_axis(take):
    fm = sm.to_freemocap_frame(take[0], yaw_deg=0.0)
    Y, info = fio.to_hero_frame(fm, up="y", face_front=False, center=False)
    # FreeMoCap-like (x, z, -y) * 1000 + (812, -240, 55) mm, turned back about X: the offset becomes (0.812, -0.055, -0.240)
    assert np.allclose(Y, take[0] + np.array([0.812, -0.055, -0.240]), atol=1e-9)
    assert info["up_axis"] == "y" and "yaw_removed_deg" not in info


def test_clap_frame_found_with_noise(take):
    X, clap = take
    noisy = sm.corrupt(X, seed=4, gaps=(), spikes=())
    c, score = fio.clap_frame(noisy, FS)
    assert c is not None and abs(c - clap) <= 1.5 and score > 1.0
    c2, _ = fio.clap_frame(sm.to_freemocap_frame(noisy), FS)        # millimetres work too
    assert abs(c2 - clap) <= 1.5
    still = np.repeat(X[100:101], 200, 0)
    assert fio.clap_frame(still, FS)[0] is None


@pytest.mark.parametrize("delay", [7.4, -12.0])
def test_camera_offsets_from_2d_tracks(take, delay):
    X, clap = take
    A = sm.project(X, (0.0, -4.0, 1.2))                            # front camera
    B = sm.project(sm.delay(X, delay), (4.0, -0.3, 1.2))            # side camera, 90 degrees round, started later
    rng = np.random.default_rng(0)
    A = A + rng.normal(0, 1.5, A.shape); B = B + rng.normal(0, 1.5, B.shape)
    offs = fio.camera_offsets(np.stack([A, B]), FS)
    assert offs[1]["method"] == "xcorr" and offs[1]["confidence"] > 0.6
    assert abs(offs[1]["offset_frames"] + delay) < 1.0               # events come `delay` frames earlier in cam B
    o3 = fio.camera_offsets(np.stack([X, sm.delay(X, delay)]), FS)  # 3-D tracks: the clap itself
    assert o3[1]["method"] == "clap" and abs(o3[1]["offset_frames"] + delay) < 0.6
    hint = fio.ffmpeg_trim_hint(offs, FS, ["front.mp4", "side.mp4"])
    assert len(hint) == 1 and ("front.mp4" in hint[0]) == (delay > 0)


def test_trim_after_clap_starts_after_the_clap(take):
    import retarget_freemocap_10moves as R
    X, clap = take
    s0, c = R.trim_after_clap(X, FS)
    assert c is not None and abs(c - clap) <= 1.5
    assert clap < s0 < len(X)


def test_estimate_up_and_rotation_helpers(take):
    fm = sm.to_freemocap_frame(take[0])
    up = fio.estimate_up(fm / 1000.0)
    assert up[1] > 0.98
    R = fio.rot_between((0, 1, 0), (0, 0, 1))
    assert np.allclose(R @ [0, 1, 0], [0, 0, 1])
    R = fio.rot_between((0, 0, -1), (0, 0, 1))
    assert np.allclose(R @ [0, 0, -1], [0, 0, 1]) and np.isclose(np.linalg.det(R), 1)
