"""End to end for task 6b: synthetic FreeMoCap session -> retarget CLI (numpy only, captured JSON) -> the dispatcher sees
A04's jobs go from waiting_on_capture to pending -> assemble_shot.py run with the dispatcher's own resolved command line
on a stand-in layout.blend -> two tiny Cycles CPU frames of A04_scene.blend.

The real layout.blend needs the Kurukshetra models (PREP_kurukshetra_models), so the test writes a small one with the
same structure as layout_blender.py --blend: BASE (ground, sun), SHOT_A04 (CAM_A04 and the mannequin FIG_arjuna_draw at
Arjuna's spot on his chariot), shot collection hidden. Every Blender step runs in its own python3 process (bpy module).
"""
import json
import os
import pathlib
import subprocess
import sys
import time

import pytest

pytest.importorskip("bpy", exc_type=ImportError)
pytest.importorskip("numpy")

import render_queue_dispatcher as D            # noqa: E402
import retarget_freemocap_10moves as R         # noqa: E402
import synth_session as ss                     # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE.parent / "assemble_shot.py"
SHOT = "A04"

STUB_LAYOUT = r'''
import math, sys, bpy
from mathutils import Matrix, Vector
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
w = bpy.data.worlds.new("LAY_world"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.75, 1); sc.world = w
base = bpy.data.collections.new("BASE"); sc.collection.children.link(base)
def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb + (1,)
    return m
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; g.name = "LAY_ground"
g.data.materials.append(mat("LAY_earth", (0.45, 0.25, 0.1)))
for c in g.users_collection: c.objects.unlink(g)
base.objects.link(g)
sun = bpy.data.objects.new("LAY_sun", bpy.data.lights.new("LAY_sun", "SUN")); sun.data.energy = 4
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); base.objects.link(sun)
coll = bpy.data.collections.new("SHOT_A04"); sc.collection.children.link(coll)
a = Vector((-12.35, 0.0, 1.07))                       # layout_blender.spot("arjuna", -FAR)["warrior"]
bpy.ops.mesh.primitive_cube_add(size=1); deck = bpy.context.object; deck.name = "CHARIOT_arjuna"
deck.scale = (2.4, 1.6, 0.1); deck.location = a - Vector((0, 0, 0.05))
deck.data.materials.append(mat("LAY_wood", (0.3, 0.18, 0.1)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=1.8); fig = bpy.context.object; fig.name = "FIG_arjuna_draw"
fig.data.transform(Matrix.Translation((0, 0, 0.9))); fig.location = a   # origin at the feet, as figure() builds it
for ob in (deck, fig):
    for c in ob.users_collection: c.objects.unlink(ob)
    coll.objects.link(ob)
cd = bpy.data.cameras.new("CAM_A04"); cd.lens, cd.sensor_width = 85, 36.0
cam = bpy.data.objects.new("CAM_A04", cd)
cam.location = a + Vector((3.3, -4.5, 1.15))
cam.rotation_euler = ((a + Vector((0, 0, 1.5))) - cam.location).to_track_quat("-Z", "Y").to_euler()
coll.objects.link(cam)
other = bpy.data.collections.new("SHOT_A03"); sc.collection.children.link(other)
oc = bpy.data.objects.new("CAM_A03", bpy.data.cameras.new("CAM_A03")); other.objects.link(oc)
for c in (coll, other):
    c.hide_render = True; c.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("STUB ok", out)
'''

RENDER_CHECK = r'''
import json, sys, bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
scene_blend, out_dir = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=scene_blend)
sc = bpy.context.scene
rig = next(o for o in sc.objects if o.type == "ARMATURE")
act = rig.animation_data.action if rig.animation_data else None
res = {"rig": rig.name, "action": act.name if act else None, "camera": sc.camera.name,
       "frame_range": [sc.frame_start, sc.frame_end], "fps": sc.render.fps}
def fcurves(a):
    out = list(getattr(a, "fcurves", []) or [])
    for layer in getattr(a, "layers", []):
        for st in layer.strips:
            for bag in getattr(st, "channelbags", []):
                out += list(bag.fcurves)
    return out
res["fcurves"] = len(fcurves(act)) if act else 0
mid = (sc.frame_start + sc.frame_end) // 2
hand = {}
for f in (sc.frame_start, mid, sc.frame_end):
    sc.frame_set(f)
    hand[f] = list(rig.matrix_world @ rig.pose.bones["hand_fk.R"].head)
    if f == sc.frame_start:
        head = rig.matrix_world @ rig.pose.bones["head"].head
        res["head_in_view"] = list(world_to_camera_view(sc, sc.camera, head))
res["hand_r"] = hand
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"; sc.cycles.samples = 4; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 96, 54, 100
sc.render.image_settings.file_format = "PNG"
stats = {}
for f in (sc.frame_start, mid):
    sc.frame_set(f)
    path = f"{out_dir}/A04_{f:04d}.png"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    px = np.array(img.pixels[:], dtype=float).reshape(-1, 4)[:, :3]
    stats[f] = {"std": float(px.std()), "mean": float(px.mean()), "unique": int(len(np.unique(px.round(3), axis=0)))}
res["frames"] = stats
print("RESULT " + json.dumps(res))
'''


def run_py(code_or_script, args, timeout=600, cwd=None):
    argv = [sys.executable] + ([str(code_or_script)] if isinstance(code_or_script, pathlib.Path)
                               else ["-c", code_or_script]) + ["--"] + [str(a) for a in args]
    r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    assert r.returncode == 0, f"exit {r.returncode}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}"
    return r.stdout


@pytest.fixture(scope="module")
def pipeline(tmp_path_factory):
    t0 = time.time()
    root = tmp_path_factory.mktemp("asm")
    clips, captures, out_root = root / "session", root / "captures", root / "renders"
    ss.write_session(clips)
    captures.mkdir()
    settings_file = root / "settings.json"
    settings_file.write_text("{}")
    q = D.build_queue()
    s = D.load_settings(q, str(settings_file), {"out_root": str(out_root), "captures_dir": str(captures)})

    def jobs_status():
        return {r["id"]: (r["status"], r["reason"]) for r in D.rows(q, {}, s) if r["shot"] == SHOT}
    before = jobs_status()
    summary = R.main(["--clips", str(clips), "--moves", "2", "--out", str(captures), "--no-blender"])
    after = jobs_status()
    # the dispatcher's own command line for ASM_A04 (Blender's flags dropped: here bpy is a python module)
    s["_blender"] = sys.executable
    s["assemble"]["script"] = str(SCRIPT)
    s["layout_blend"] = str(root / "layout" / "layout.blend")
    (root / "layout").mkdir()
    run_py(STUB_LAYOUT, [s["layout_blend"]])
    job = next(j for j in q["jobs"] if j["id"] == f"ASM_{SHOT}")
    resolved = D.resolve_job(job, s)
    argv = resolved["steps"][0]["argv"]
    t1 = time.time()
    asm_out = run_py(SCRIPT, argv[argv.index("--") + 1:] + ["--rig", "standin"])
    t2 = time.time()
    scene = pathlib.Path(resolved["ctx"]["scene_blend"])
    render_dir = pathlib.Path("/tmp") / f"asm_test_{os.getpid()}"
    render_dir.mkdir(exist_ok=True)
    out = run_py(RENDER_CHECK, [scene, render_dir])
    res = json.loads(next(l for l in out.splitlines() if l.startswith("RESULT "))[7:])
    return dict(clips=clips, captures=captures, before=before, after=after, summary=summary, job=job, argv=argv, scene=scene, asm_log=asm_out,
                res=res, render_dir=render_dir, timing={"total_s": round(time.time() - t0, 1),
                                                        "assemble_s": round(t2 - t1, 1)})


def test_dispatcher_flips_a04_to_ready(pipeline):
    assert pipeline["summary"][0]["status"] in ("pass", "warn")
    before, after = pipeline["before"], pipeline["after"]
    assert {f"ASM_{SHOT}", f"{SHOT}_eevee"} <= set(before)
    assert all(st == "waiting_on_capture" for st, _ in before.values()), before
    assert all(st == "pending" and "captured" in why for st, why in after.values()), after


def test_assemble_uses_the_dispatcher_template(pipeline):
    argv = pipeline["argv"]
    a = argv[argv.index("--") + 1:]
    assert a[a.index("--shot") + 1] == SHOT and a[a.index("--moves") + 1] == "move02_full_draw"
    assert a[a.index("--heroes") + 1] == "arjuna" and a[a.index("--frames") + 1] == "0-95"
    assert pipeline["scene"].name == f"{SHOT}_scene.blend" and pipeline["scene"].is_file()
    info = json.loads(pathlib.Path(str(pipeline["scene"]) + ".assemble.json").read_text())
    assert info["camera"] == "CAM_A04" and info["frames"] == [0, 95]
    assert info["sky"]["horizon"] == "#F4E6C8" and "LAY_sun" in info["sky_applied_to"]
    h = info["heroes"][0]
    assert h["move"] == "move02" and h["rig_source"].startswith("stand-in") and h["baked_action"] == "ASM_A04_arjuna"
    assert h["location"] == [-12.35, 0.0, 1.07]
    assert h["face_deg"] == 0.0 and h["rig_turn_deg"] == 0.0         # side-on archer: his left (+X) toward Karna


def test_rig_keyed_and_frames_not_blank(pipeline, record_property):
    res = pipeline["res"]
    record_property("assemble_timing", pipeline["timing"])
    assert res["camera"] == "CAM_A04" and res["frame_range"] == [0, 95] and res["fps"] == 24
    assert res["action"] == "ASM_A04_arjuna" and res["fcurves"] > 30
    hands = list(res["hand_r"].values())
    moved = max(sum((x - y) ** 2 for x, y in zip(hands[0], h)) ** 0.5 for h in hands[1:])
    assert moved > 0.1, res["hand_r"]                   # the draw hand travels from the nock to the cheek
    u, v, z = res["head_in_view"]
    assert 0 < u < 1 and 0 < v < 1 and z > 0, res["head_in_view"]
    for f, st in res["frames"].items():
        assert st["std"] > 0.02 and st["unique"] > 20, (f, st)
        assert (pipeline["render_dir"] / f"A04_{int(f):04d}.png").is_file()


def _assemble(pipeline, tmp_path, captures, extra):
    """the same dispatcher argv, pointed at another captures folder and output"""
    a = pipeline["argv"][pipeline["argv"].index("--") + 1:]
    a = list(a)
    a[a.index("--captures") + 1] = str(captures)
    a[a.index("--capture-files") + 1] = str(captures / "captured" / "move02_full_draw.json")
    out = tmp_path / "A04_scene.blend"
    a[a.index("--out") + 1] = str(out)
    run_py(SCRIPT, a + extra)
    return json.loads(pathlib.Path(str(out) + ".assemble.json").read_text())


def test_auto_prefers_the_retarget_blend(pipeline, tmp_path):
    """with the retarget run in Blender, auto takes <hero>_moves_captured.blend and its baked MOV_ action"""
    caps = tmp_path / "caps"
    clips = pipeline["clips"]
    run_py(HERE.parent / "retarget_freemocap_10moves.py", ["--clips", clips, "--moves", "2", "--out", caps])
    assert (caps / "arjuna_moves_captured.blend").is_file()
    info = _assemble(pipeline, tmp_path, caps, [])
    h = info["heroes"][0]
    assert h["rig_source"] == "captured blend arjuna_moves_captured.blend" and h["action"] == "MOV_move02_full_draw"
    assert h["location"] == [-12.35, 0.0, 1.07] and not info["warnings"]


@pytest.mark.skipif(not (D.REPO / "studio/cast/arjuna/model/rig/arjuna_hero_v4.blend").exists(),
                    reason="hero rig not in this checkout")
def test_real_hero_rig_from_captured_json(pipeline, tmp_path):
    """numpy-only captures (no .blend): auto loads Arjuna v4's Rigify rig and bakes the captured JSON onto it"""
    caps = pipeline["captures"]
    info = _assemble(pipeline, tmp_path, caps, ["--rig", "hero"])
    h = info["heroes"][0]
    assert h["rig_source"].startswith("hero rig arjuna_hero_v") and h["baked_action"] == "ASM_A04_arjuna"


def test_missing_inputs_exit_2(pipeline, tmp_path):
    a = list(pipeline["argv"][pipeline["argv"].index("--") + 1:])
    a[a.index("--out") + 1] = str(tmp_path / "x.blend")
    bad = list(a); bad[bad.index("--layout") + 1] = str(tmp_path / "nope.blend")
    r = subprocess.run([sys.executable, str(SCRIPT), "--"] + bad, capture_output=True, text=True, timeout=300)
    assert r.returncode == 2 and "layout not found" in r.stderr
    bad = list(a); bad[bad.index("--shot") + 1] = "A19"
    r = subprocess.run([sys.executable, str(SCRIPT), "--"] + bad, capture_output=True, text=True, timeout=300)
    assert r.returncode == 2 and "no collection SHOT_A19" in r.stderr
    assert not (tmp_path / "x.blend").exists()


def test_shot_sky_read_from_layout_blender():
    import assemble_shot as A
    assert A.shot_sky("A11")["horizon"] == "#C7502A" and A.shot_sky("A11")["strength"] == 0.8
    assert A.shot_sky("A01")["disc"] is False and A.shot_sky("A04") == A.SKY_DEFAULT
