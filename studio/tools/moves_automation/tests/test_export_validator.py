"""export_validator: the pure-python GLB reader on hand-built files, and (with bpy) FBX/GLB round trips for UE."""
import json
import struct

import numpy as np
import pytest

import export_validator as ev


def make_glb(path, height=1.85, fps=24, frames=10, travel=0.5, nan=False, scale=1.0):
    """a minimal glTF 2.0 binary: a 2-joint skin, a box mesh `height` tall, one animation moving the root"""
    t = (np.arange(frames) / fps).astype(np.float32)
    tr = np.zeros((frames, 3), np.float32); tr[:, 2] = np.linspace(0, travel, frames)      # glTF Z = ground plane
    if nan:
        tr[3, 0] = np.nan
    rot = np.tile(np.array([0, 0, 0, 1], np.float32), (frames, 1))
    pos = np.array([[x, y, z] for x in (-0.2, 0.2) for y in (0, height * scale) for z in (-0.1, 0.1)], np.float32)
    blobs = [t.tobytes(), tr.tobytes(), rot.tobytes(), pos.tobytes()]
    views, off = [], 0
    for b in blobs:
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b)}); off += len(b)
    binc = b"".join(blobs)
    js = {"asset": {"version": "2.0", "generator": "test"},
          "nodes": [{"name": "root", "children": [1], "translation": [0, 0, 0]},
                    {"name": "DEF-spine", "translation": [0, 0.95 * scale, 0]},
                    {"name": "body", "mesh": 0, "skin": 0}],
          "skins": [{"joints": [0, 1]}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": 3}}]}],
          "accessors": [{"bufferView": 0, "componentType": 5126, "count": frames, "type": "SCALAR",
                         "min": [0.0], "max": [float(t[-1])]},
                        {"bufferView": 1, "componentType": 5126, "count": frames, "type": "VEC3"},
                        {"bufferView": 2, "componentType": 5126, "count": frames, "type": "VEC4"},
                        {"bufferView": 3, "componentType": 5126, "count": 8, "type": "VEC3",
                         "min": pos.min(0).tolist(), "max": pos.max(0).tolist()}],
          "bufferViews": views, "buffers": [{"byteLength": len(binc)}],
          "animations": [{"name": "MOV_test", "samplers": [{"input": 0, "output": 1}, {"input": 0, "output": 2}],
                          "channels": [{"sampler": 0, "target": {"node": 0, "path": "translation"}},
                                       {"sampler": 1, "target": {"node": 1, "path": "rotation"}}]}]}
    j = json.dumps(js).encode(); j += b" " * (-len(j) % 4)
    binc += b"\0" * (-len(binc) % 4)
    data = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(binc))
    data += struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(binc), 0x004E4942) + binc
    path.write_bytes(data)
    return path


def test_glb_reader_facts(tmp_path):
    f = ev.inspect_glb(make_glb(tmp_path / "a.glb"))
    assert f["joints"] == ["root", "DEF-spine"] and f["height_from"] == "mesh" and abs(f["height_m"] - 1.85) < 1e-5
    a = f["animations"][0]
    assert a["keys"] == 10 and a["fps_estimate"] == 24.0 and a["nan_values"] == 0
    assert abs(a["translation_travel_m"]["root"] - 0.5) < 1e-6


def test_glb_checks_pass_and_fail(tmp_path):
    ok, checks, _ = ev.check_glb(make_glb(tmp_path / "ok.glb"), fps=24, frames=10, expect_joints=["root", "DEF-spine"],
                                 root="root", root_travel=0.5)
    assert ok, checks
    def failed(**kw):
        p = make_glb(tmp_path / "x.glb", **kw)
        return {c["id"] for c in ev.check_glb(p, fps=24, frames=10, root="root", root_travel=0.5)[1] if not c["passed"]}
    assert failed(nan=True) == {"no_nan_keys"}
    assert failed(scale=100.0) == {"height"}                        # a centimetre/metre mix-up
    assert failed(fps=60, frames=25) == {"fps", "frame_count"}
    assert failed(travel=0.0) == {"root_motion"}
    with pytest.raises(ValueError):
        (tmp_path / "bad.glb").write_bytes(b"nope" * 8); ev.read_glb(tmp_path / "bad.glb")


def test_cli_main(tmp_path, capsys):
    assert ev.main([str(make_glb(tmp_path / "c.glb"))]) == 0
    assert '"passed": true' in capsys.readouterr().out


# ---- Blender round trips ----------------------------------------------------------------------------------------------------
def _bake(root_motion, travel=0.0):
    bpy = pytest.importorskip("bpy", exc_type=ImportError)
    import moves_map as mm
    import retarget_core as rc
    import retarget_freemocap_10moves as R
    import synth_mocap as sm
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.setup_scene(24)
    skel = rc.HeroSkeleton()
    rig = R.build_standin_rig(skel, "ARJUNA_rig")
    X = sm.bow_draw_take()
    X = X + np.linspace(0, 1, len(X))[:, None, None] * np.array([travel, 0, 0])   # walks toward the target
    pre, _ = sm.clap_prefix(X)
    res = R.process_take(sm.to_freemocap_frame(sm.corrupt(np.concatenate([pre, X]))), mm.get(2), skel)
    b = R.bake_action(rig, res, "MOV_move02_full_draw", root_motion=root_motion)
    hip = res["hip_offset"]
    return bpy, rig, b, float(np.linalg.norm(hip[:, :2].max(0) - hip[:, :2].min(0)))


def test_fbx_glb_round_trip_with_root_motion(tmp_path, record_property):
    bpy, rig, b, travel = _bake("root", travel=0.6)
    assert travel > 0.4
    rep = ev.export_and_validate(rig, b["action"], tmp_path, fps=24, height=1.85, root_travel=travel)
    assert rep["passed"], json.dumps({"fbx": rep["fbx"]["checks"], "glb": rep["glb"]["checks"]}, default=str)[:2000]
    assert (tmp_path / "MOV_move02_full_draw.fbx").exists() and (tmp_path / "MOV_move02_full_draw.glb").exists()
    assert (tmp_path / "MOV_move02_full_draw.export_check.json").exists()
    assert rep["export"]["notes"]["fbx_options_unknown"] == [] and rep["export"]["notes"]["glb_options_unknown"] == []
    assert rig.name == "ARJUNA_rig" and bpy.context.scene.name == "Scene"          # renames for the export are undone
    record_property("fbx_root_travel_m", rep["fbx"]["facts"].get("root_travel_m"))


def test_in_place_export_has_no_root_travel(tmp_path):
    bpy, rig, b, travel = _bake("in_place")
    rep = ev.export_and_validate(rig, b["action"], tmp_path, fps=24, height=1.85, root_travel=None)
    assert rep["passed"]
    glb = ev.inspect_glb(rep["export"]["glb"])
    assert glb["animations"][0]["translation_travel_m"].get("root", 0.0) < 1e-4
    assert glb["animations"][0]["fps_estimate"] == 24.0


def test_wrong_fps_scene_is_caught(tmp_path):
    bpy, rig, b, _ = _bake("in_place")
    ex = ev.export_fbx_glb(rig, b["action"], tmp_path, fps=24)
    ok, checks, _ = ev.check_fbx_in_blender(ex["fbx"], fps=60, expect_bones=ex["bones"], frame_range=ex["frame_range"],
                                            segment_sum=ex["segment_sum_m"], connected=ex["connected_bones"])
    assert not ok and {c["id"] for c in checks if not c["passed"]} == {"file_fps"}   # the FBX says 24 fps
