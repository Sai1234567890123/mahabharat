"""Layout pass for S1E01 sc02 (story scenes 07-09: the hunter king, Kanwa's hermitage, the maiden), Blender 5.3.

Same method as sc01/layout_sc01.py. Scenes 08-09 (H05-H13) are laid out on the built hermitage set,
world/hermitage/hermitage_set.blend, opened read-only and dressed as Kanwa's asylum on the Malini. Scene 07
(H01-H04: city gate, forest road, the hunt) has no built set yet, so it uses the proxy sets of blockout_sc02.py,
placed far from the hermitage (X +2000 m and +2300 m) in the same file.

    blender -b -P layout_sc02.py -- --render                 # 13 layout stills + contact sheet in sc02/layout/
    blender -b -P layout_sc02.py -- --save                   # also save sc02/layout/layout_sc02.blend
    blender -b -P layout_sc02.py -- --render --only H10,H11 --samples 32 --res 100
    python  layout_sc02.py -- --render                       # same, with the `bpy` 5.3 wheel instead of Blender

What it adds (collection SC02_Layout):
  * Kanwa's hut: a copy of the set's kusa hut (shared mesh data, the set file is not changed) at (4.6, -2.4),
    turned 215 degrees so its door faces south-west. The set's own hut stands at frame LEFT of every camera that
    looks north over the river; Kanwa's must be on the RIGHT (screen direction below). Kanwa's asylum has many huts.
  * proxies per shot from shots.json blockout.marks / blockout.extras: [x, y, facing(, x2, y2)] in set metres,
    facing in degrees (0 = +X). With x2, y2 the proxy walks there over the shot. Proxies stand on the terrain
    (ray cast). Each proxy shows only in its own shot.
  * one camera per shot, LAY_<id>_<panel>: scenes 08-09 from blockout.cam / blockout.target with the card's lens and
    camera_move (push-in 12 %, lateral track 0.8 m, steadicam follow 1.2 m, locked); scene 07 from
    blockout_sc02.add_shot_camera on its proxy anchors.
  * frames 1-2040 (85 s at 24 fps), one marker per shot bound to its camera; render size 1280x536 (2.39:1).
  * with --render: one still per shot at its middle frame (Cycles, CPU) and contact_sheet.png in sc02/layout/
    (ignored by git).

Screen direction (shots.json scenes): the king moves LEFT to RIGHT into the forest and the hermitage; at Kanwa's
hut Dushmanta is LEFT facing right and Shakuntala RIGHT facing left, the hut behind her on the right.
"""
import importlib.util
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
SET_BLEND = REPO / "world" / "hermitage" / "hermitage_set.blend"
OUT_DIR = HERE / "layout"
FPS = 24

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def _arg(name, default=None, cast=str):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return cast(argv[i + 1])
    return default


DO_RENDER = "--render" in argv
DO_SAVE = "--save" in argv
SAMPLES = _arg("--samples", 16, int)
RES_PCT = _arg("--res", 50, int)
ONLY = set(filter(None, (_arg("--only", "") or "").split(",")))

DATA = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
SHOTS = DATA["shots"]

KANWA_HUT = (4.6, -2.4, 215.0)
PROXY_ORIGINS = {"city_gate": (2000.0, 0.0, 0.0), "forest_road": (2300.0, 0.0, 0.0)}
EXTRA_GREY = "7A7A82"


def load_blockout():
    """Import blockout_sc02.py as a module for its proxy-set builders, proxies and camera rules."""
    spec = importlib.util.spec_from_file_location("blockout_sc02", HERE / "blockout_sc02.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


def ground_z(x, y, terrain):
    """Height of the set's terrain at (x, y), by ray cast; 0 if there is no terrain."""
    if terrain is None:
        return 0.0
    inv = terrain.matrix_world.inverted()
    o = inv @ Vector((x, y, 50.0))
    d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
    hit, loc, _n, _i = terrain.ray_cast(o, d)
    return (terrain.matrix_world @ loc).z if hit else 0.0


def copy_hut(col, src_root, x, y, rot_deg, z):
    """Copy the set's hut hierarchy (meshes shared, nothing in the set changes) to a new place."""
    mapping = {}
    for o in [src_root] + list(src_root.children_recursive):
        c = o.copy()
        c.name = "Kanwa_" + o.name
        col.objects.link(c)
        mapping[o] = c
    for o, c in mapping.items():
        if o.parent in mapping:
            c.parent = mapping[o.parent]
    root = mapping[src_root]
    root.location = (x, y, z)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
    return root


def add_set_camera(col, shot, f0, f1):
    b = shot["blockout"]
    c0, t0 = Vector(b["cam"]), Vector(b["target"])
    c1, t1 = c0.copy(), t0.copy()
    move = (shot.get("camera_move") or "locked").lower()
    fwd = (t0 - c0).normalized()
    flat = Vector((fwd.x, fwd.y, 0.0)).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    if "push" in move:
        c1 = c0 + (t0 - c0) * 0.12
    elif "lateral" in move or "track" in move:
        c1, t1 = c0 + right * 0.8, t0 + right * 0.8
    elif "follow" in move or "steadicam" in move:
        c1, t1 = c0 + flat * 1.2, t0 + flat * 1.2
    name = f"LAY_{shot['id']}_{shot['panel']}"
    cd = bpy.data.cameras.new(name)
    cd.lens = float(shot["lens_mm"])
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 3000.0
    cam = bpy.data.objects.new(name, cd)
    tgt = bpy.data.objects.new(f"{name}_Target", None)
    col.objects.link(cam)
    col.objects.link(tgt)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for obj, a, z in ((cam, c0, c1), (tgt, t0, t1)):
        obj.location = a
        obj.keyframe_insert("location", frame=f0)
        obj.location = z
        obj.keyframe_insert("location", frame=f1)
    return cam


def place_proxy(bo, col, name, mark, height, hexcol, f0, f1, total, terrain):
    x, y, facing = mark[0], mark[1], mark[2]
    body = bo.person(name, col, (x, y, ground_z(x, y, terrain)), height, facing, hexcol)
    if len(mark) >= 5:  # walks to (x2, y2) over the shot
        x2, y2 = mark[3], mark[4]
        body.keyframe_insert("location", frame=f0)
        body.location = (x2, y2, ground_z(x2, y2, terrain))
        body.keyframe_insert("location", frame=f1)
    bo.set_visibility(body, [(f0, f1)], total)
    return body


def main():
    bpy.ops.wm.open_mainfile(filepath=str(SET_BLEND))
    print(f"layout: set {SET_BLEND.relative_to(REPO)} (read-only)")
    bo = load_blockout()
    sc = bpy.context.scene
    lay = bo.collection("SC02_Layout", sc.collection)
    c_set = bo.collection("SC02_SetDressing", lay)
    c_proxy_sets = bo.collection("SC02_ProxySets_Scene07", lay)
    c_cast = bo.collection("SC02_Characters", lay)
    c_cams = bo.collection("SC02_Cameras", lay)
    terrain = bpy.data.objects.get("Terrain_HermitageBank")

    # Kanwa's hut, frame right of the north-looking cameras
    src = bpy.data.objects.get("Ashram_KusaHut_Root")
    if src:
        kx, ky, kr = KANWA_HUT
        copy_hut(c_set, src, kx, ky, kr, ground_z(kx, ky, terrain))
    else:
        bo.hut("Kanwa_Hut", c_set, KANWA_HUT[:2] + (0.0,), KANWA_HUT[2])

    # scene 07 proxy sets, far from the hermitage
    for key, origin in PROXY_ORIGINS.items():
        bo.SETS[key]["origin"] = origin
    bo.build_city_gate(c_proxy_sets, PROXY_ORIGINS["city_gate"])
    bo.build_forest_road(c_proxy_sets, PROXY_ORIGINS["forest_road"])

    timing, f = [], 1
    for s in SHOTS:
        timing.append((s, f, f + s["dur"] * FPS - 1))
        f += s["dur"] * FPS
    total = f - 1

    sc.timeline_markers.clear()
    cams = []
    for s, a, b in timing:
        bl = s["blockout"]
        if "cam" in bl:  # set-space layout on the hermitage set
            cam = add_set_camera(c_cams, s, a, b)
            for tag, mark in bl.get("marks", {}).items():
                h, colr = bo.CHAR_LOOK.get(tag, (1.75, "9A9A9A"))
                place_proxy(bo, c_cast, f"PRX_{s['id']}_{tag.lstrip('@')}", mark, h, colr, a, b, total, terrain)
            for i, ex in enumerate(bl.get("extras", [])):
                mark = ex[:3] + ex[5:7]
                place_proxy(bo, c_cast, f"EXT_{s['id']}_{i}_{ex[4].replace(' ', '_')}", mark, ex[3], EXTRA_GREY,
                            a, b, total, terrain)
        else:  # scene 07 on the blockout proxy sets
            cam = bo.add_shot_camera(c_cams, s, a, b)
            cam.name = f"LAY_{s['id']}_{s['panel']}"
            anchor = bo.SETS[bl["set"]]["anchors"][bl["at"]]
            o = bo.SETS[bl["set"]]["origin"]
            for tag in s.get("chars", []):
                if tag in anchor["chars"]:
                    x, y, facing = anchor["chars"][tag]
                    h, colr = bo.CHAR_LOOK.get(tag, (1.75, "9A9A9A"))
                    body = bo.person(f"PRX_{s['id']}_{tag.lstrip('@')}", c_cast, (o[0] + x, o[1] + y, 0.0), h,
                                     facing, colr)
                    bo.set_visibility(body, [(a, b)], total)
            for i, (x, y, facing, h) in enumerate(anchor.get("extras", [])):
                body = bo.person(f"EXT_{s['id']}_{i}", c_cast, (o[0] + x, o[1] + y, 0.0), h, facing, EXTRA_GREY)
                bo.set_visibility(body, [(a, b)], total)
        m = sc.timeline_markers.new(s["id"], frame=a)
        m.camera = cam
        cams.append((s, a, b, cam))

    # shot-only props of the proxy sets (herds in the hunt, the elephant at the gate)
    for obj in list(c_proxy_sets.all_objects):
        for prefix, panels in bo.SHOW_ONLY.items():
            if obj.name.startswith(prefix) and obj.parent is None:
                ranges = [(a, b) for s, a, b in timing if s.get("panel") in panels]
                bo.set_visibility(obj, ranges or [(total + 1, total + 1)], total)

    sc.camera = cams[0][3]
    sc.frame_start, sc.frame_end = 1, total
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = 1280, 536
    sc.render.resolution_percentage = RES_PCT
    print(f"layout: {len(cams)} shots, frames 1-{total} ({total / FPS:.0f} s)")

    OUT_DIR.mkdir(exist_ok=True)
    if DO_RENDER:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = SAMPLES
        sc.cycles.use_denoising = True
        stills = []
        for s, a, b, cam in cams:
            if ONLY and s["id"] not in ONLY:
                continue
            sc.frame_set((a + b) // 2)
            sc.camera = cam
            out = OUT_DIR / f"{s['id']}_{s['panel']}.png"
            sc.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            stills.append(out)
            print(f"layout: rendered {out.name}")
        contact_sheet(stills)
    if DO_SAVE:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "layout_sc02.blend"), copy=True)
        print("layout: saved layout/layout_sc02.blend")


def contact_sheet(paths, cols=3):
    if not paths:
        return
    import numpy as np
    imgs = []
    for p in paths:
        im = bpy.data.images.load(str(p))
        w, h = im.size
        imgs.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4))
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    pad = 6
    rows = math.ceil(len(imgs) / cols)
    sheet = np.zeros((rows * (h + pad) + pad, cols * (w + pad) + pad, 4), dtype=np.float32)
    sheet[..., 3] = 1.0
    for i, px in enumerate(imgs):
        r, c = divmod(i, cols)
        y0 = sheet.shape[0] - (r + 1) * (h + pad)
        x0 = pad + c * (w + pad)
        sheet[y0:y0 + h, x0:x0 + w] = px
    out = bpy.data.images.new("contact_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels = sheet.ravel()
    out.filepath_raw = str(OUT_DIR / "contact_sheet.png")
    out.file_format = "PNG"
    out.save()
    print("layout: contact_sheet.png")


main()
