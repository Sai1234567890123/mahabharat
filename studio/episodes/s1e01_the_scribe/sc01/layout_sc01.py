"""Layout pass for S1E01 sc01 "The Scribe" (story scenes 01-06), Blender 5.3.

Opens the built hermitage set read-only (world/hermitage/hermitage_set.blend, owned by the worlds lane), adds the
scene's layout on top in its own collection, and never writes back to the set file.

    blender -b -P layout_sc01.py -- --render                  # 12 layout stills + contact sheet in sc01/layout/
    blender -b -P layout_sc01.py -- --save                    # also save sc01/layout/layout_sc01.blend
    blender -b -P layout_sc01.py -- --render --only S03,S09 --samples 32 --res 100
    blender -b -P layout_sc01.py -- --render --proxy-set      # grey proxy set, if the set file is not on disk
    python  layout_sc01.py -- --render                        # same, with the `bpy` 5.3 wheel instead of Blender

What it adds (all in collection SC01_Layout):
  * character proxies at the set's staging zones (set_cameras.md): Vyasa LEFT on his mat, Ganesha RIGHT at the
    scribe board, Brahma on a lotus seat floating above and behind the fire altar. Seated proxies are about 0.9 m
    high. A red nose box shows which way each one faces. Each proxy is shown only in the shots it is in the scene for
    (Brahma S03-S05, Ganesha S06-S12, Vyasa standing only in S03).
  * one layout camera per shot, LAY_<id>_<panel>, starting from the as-built set camera (shots.json blockout.cam,
    blockout.target, lens_mm) and keyframed over dur*24 frames for its camera_move:
    push_in (15 % toward the target; 10 % for S10), slow_push (6 %), track (12 cm to screen right),
    crane_up (camera up 1.2 m, aim up 1.6 m), locked.
  * scene frame range 1..1728 (72 s at 24 fps), one timeline marker per shot bound to its camera, so playing the
    timeline cuts like the edit.
  * render size 1280x536: the 2.39:1 picture area inside the 16:9 frame (the letterbox bars are added in the edit).
  * with --render: one still per shot at its middle frame (Cycles on the CPU, so it runs with no GPU) to
    sc01/layout/<id>_<panel>.png, and sc01/layout/contact_sheet.png. Renders stay out of git.

Screen direction: the set cameras look roughly along +Y, so -X is frame LEFT. Vyasa is LEFT facing right, Ganesha
RIGHT facing left, the altar and Brahma at centre. Keep it in every shot (S07 is over Vyasa's shoulder onto Ganesha).
"""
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
PROXY_SET = "--proxy-set" in argv
ENGINE = _arg("--engine", "CYCLES")
SAMPLES = _arg("--samples", 16, int)
RES_PCT = _arg("--res", 50, int)
ONLY = set(filter(None, (_arg("--only", "") or "").split(",")))

DATA = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
SHOTS = DATA["shots"]

# Staging zones from set_cameras.md (metres, set space). Facing in degrees: 0 = +X (screen right), 180 = -X.
VYASA_MAT = (-1.45, 0.08, 0.03)
GANESHA_MAT = (1.45, 0.08, 0.03)
BRAHMA_SEAT = (0.0, 1.25, 0.55)      # lotus floats above and behind the altar (0.0, 0.35), in the smoke-free gap
VYASA_STANDING = (-0.95, -0.15, 0.03)  # S03: he rises, bows and walks round Brahma


# ------------------------------------------------------------------------------------------------ helpers
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def mat(name, hexcol, emit=0.0):
    m = bpy.data.materials.get(f"LAY_{name}")
    if m:
        return m
    h = hexcol.lstrip("#")
    rgb = tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))
    m = bpy.data.materials.new(f"LAY_{name}")
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.8
        if emit:
            bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
    return m


def collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def _add(op, name, col, material, **kw):
    op(**kw)
    o = bpy.context.active_object
    o.name = name
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    o.data.materials.append(material)
    return o


def cyl(name, col, loc, r, h, material, verts=16):
    return _add(bpy.ops.mesh.primitive_cylinder_add, name, col, material, vertices=verts, radius=r, depth=h,
                location=(loc[0], loc[1], loc[2] + h / 2))


def ball(name, col, loc, r, material):
    return _add(bpy.ops.mesh.primitive_uv_sphere_add, name, col, material, radius=r, segments=16, ring_count=8,
                location=loc)


def cone(name, col, loc, r1, r2, h, material, rot=(0.0, 0.0, 0.0)):
    return _add(bpy.ops.mesh.primitive_cone_add, name, col, material, radius1=r1, radius2=r2, depth=h,
                location=loc, rotation=rot)


def box(name, col, loc, size, material, rot_z=0.0):
    o = _add(bpy.ops.mesh.primitive_cube_add, name, col, material, size=1.0, location=loc,
             rotation=(0.0, 0.0, math.radians(rot_z)))
    o.scale = size
    return o


def parent_all(root, parts):
    bpy.context.view_layer.update()
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()


def figure(name, col, loc, facing, hexcol, seated=True, scale=1.0, heads=1, trunk=False, emit=0.0):
    """Grey-box character: body, head(s), red nose box for facing. Returns the root object (the body)."""
    m = mat(f"proxy_{name}", hexcol, emit)
    body_h = (0.55 if seated else 1.45) * scale
    body_r = (0.22 if seated else 0.16) * scale
    head_r = 0.11 * scale
    body = cyl(name, col, loc, body_r, body_h, m)
    hz = loc[2] + body_h + head_r * 0.9
    a = math.radians(facing)
    fwd = Vector((math.cos(a), math.sin(a), 0.0))
    parts = []
    if heads == 1:
        parts.append(ball(f"{name}_Head", col, (loc[0], loc[1], hz), head_r, m))
        faces = [fwd]
    else:  # Brahma: four faces, one to each quarter
        faces = [Vector((math.cos(a + k * math.pi / 2), math.sin(a + k * math.pi / 2), 0.0)) for k in range(4)]
        for k, f in enumerate(faces):
            parts.append(ball(f"{name}_Head{k}", col, (loc[0] + f.x * head_r * 0.7, loc[1] + f.y * head_r * 0.7, hz),
                              head_r * 0.8, m))
    for k, f in enumerate(faces):
        n = box(f"{name}_Nose{k}", col, (loc[0] + f.x * head_r * 1.5, loc[1] + f.y * head_r * 1.5, hz),
                (head_r * 0.5, head_r * 0.5, head_r * 0.35), mat("nose", "C04A2A"), math.degrees(math.atan2(f.y, f.x)))
        parts.append(n)
    if seated:  # crossed legs as a flat disc
        parts.append(cyl(f"{name}_Lap", col, (loc[0] + fwd.x * 0.08 * scale, loc[1] + fwd.y * 0.08 * scale, loc[2]),
                         0.34 * scale, 0.12 * scale, m))
    if trunk:  # Ganesha: trunk and the right tusk (the one he breaks in S09)
        tx, ty = loc[0] + fwd.x * head_r * 1.2, loc[1] + fwd.y * head_r * 1.2
        parts.append(cone(f"{name}_Trunk", col, (tx, ty, hz - head_r * 1.1), head_r * 0.35, head_r * 0.15,
                          head_r * 1.8, m))
        rgt = Vector((fwd.y, -fwd.x, 0.0)) * -1.0  # his right hand side
        parts.append(cone(f"{name}_RightTusk", col, (tx + rgt.x * head_r * 0.45, ty + rgt.y * head_r * 0.45,
                                                     hz - head_r * 0.5), head_r * 0.12, 0.0, head_r * 0.9,
                          mat("ivory", "F2EAD6"), rot=(math.radians(160), 0.0, 0.0)))
    parent_all(body, parts)
    return body


def show_only(root, ranges, last):
    """Keyframe hide_render/hide_viewport on root and children so it shows only in the given frame ranges."""
    objs = [root] + list(root.children_recursive)
    frames = {1: False}
    for a, b in ranges:
        frames[a] = True
        frames[b + 1] = False
    for o in objs:
        for f, on in sorted(frames.items()):
            if f > last + 1:
                continue
            o.hide_render = not on
            o.hide_viewport = not on
            o.keyframe_insert("hide_render", frame=f)
            o.keyframe_insert("hide_viewport", frame=f)
        if o.animation_data and o.animation_data.action:
            for fc in _fcurves(o.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def _fcurves(action):
    """F-curves of an action, for both the old (4.x) and the layered (4.4+/5.x) action API."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


# ------------------------------------------------------------------------------------------------ set
def open_set():
    if not PROXY_SET and SET_BLEND.exists():
        bpy.ops.wm.open_mainfile(filepath=str(SET_BLEND))
        print(f"layout: set {SET_BLEND.relative_to(REPO)}")
        return
    print("layout: proxy set (hermitage_set.blend not used)")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    col = collection("ProxySet", sc.collection)
    box("Ground", col, (0, 0, -0.05), (30, 30, 0.1), mat("earth", "8A6E4E"))
    box("River", col, (0, 7.0, -0.02), (30, 4.0, 0.05), mat("water", "6F8FA8"))
    cyl("Altar", col, (0.0, 0.35, 0.0), 0.35, 0.25, mat("clay", "9A5A3A"))
    box("Mat_Vyasa", col, (VYASA_MAT[0], VYASA_MAT[1], 0.01), (0.9, 0.7, 0.02), mat("kusa", "B8A06A"))
    box("Mat_Ganesha", col, (GANESHA_MAT[0], GANESHA_MAT[1], 0.01), (0.9, 0.7, 0.02), mat("kusa", "B8A06A"))
    box("ScribeBoard", col, (0.96, -0.24, 0.06), (0.6, 0.35, 0.05), mat("timber", "6E4B2E"))
    cyl("Diya", col, (0.48, -0.68, 0.0), 0.06, 0.04, mat("brass", "C8963C"))
    cone("Hut", col, (-4.9, -2.0, 1.5), 2.2, 0.0, 3.0, mat("thatch", "A89060"))
    cyl("Banyan", col, (-5.2, 5.2, 0.0), 0.8, 6.0, mat("bark", "5A4632"))
    sun = bpy.data.objects.new("Sun_DawnGold", bpy.data.lights.new("Sun_DawnGold", "SUN"))
    sun.data.energy = 3.0
    sun.data.color = (1.0, 0.76, 0.48)
    sun.rotation_euler = (math.radians(70), 0.0, math.radians(-140))
    col.objects.link(sun)
    world = bpy.data.worlds.new("Dawn")
    world.color = (0.18, 0.22, 0.32)
    sc.world = world


# ------------------------------------------------------------------------------------------------ cameras
MOVE = {"push_in": 0.15, "slow_push": 0.06}


def add_camera(col, shot, f0, f1):
    b = shot["blockout"]
    c0, t0 = Vector(b["cam"]), Vector(b["target"])
    c1, t1 = c0.copy(), t0.copy()
    move = shot.get("camera_move", "locked")
    fwd = (t0 - c0).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    if move in MOVE:
        k = 0.10 if shot["id"] == "S10" else MOVE[move]
        c1 = c0 + (t0 - c0) * k
    elif move == "track":
        c1, t1 = c0 + right * 0.12, t0 + right * 0.12
    elif move == "crane_up":
        c1, t1 = c0 + Vector((0, 0, 1.2)), t0 + Vector((0, 0, 1.6))
    name = f"LAY_{shot['id']}_{shot['panel']}"
    cd = bpy.data.cameras.new(name)
    cd.lens = float(shot["lens_mm"])
    cd.sensor_width = 36.0
    cd.clip_start = 0.02
    cd.clip_end = 500.0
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
        for fc in _fcurves(obj.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER" if move != "locked" else "CONSTANT"
    cam["shot_id"] = shot["id"]
    cam["camera_move"] = move
    cam["route"] = shot.get("route", "")
    return cam


# ------------------------------------------------------------------------------------------------ main
def main():
    open_set()
    sc = bpy.context.scene
    lay = collection("SC01_Layout", sc.collection)
    chars = collection("SC01_Characters", lay)
    cams = collection("SC01_Cameras", lay)

    starts, f = {}, 1
    for s in SHOTS:
        starts[s["id"]] = (f, f + s["dur"] * FPS - 1)
        f += s["dur"] * FPS
    last = f - 1
    rng = lambda a, b: (starts[a][0], starts[b][1])  # noqa: E731

    vyasa = figure("PRX_Vyasa_seated", chars, VYASA_MAT, 0.0, "C8B89A")
    vyasa_up = figure("PRX_Vyasa_standing", chars, VYASA_STANDING,
                      math.degrees(math.atan2(BRAHMA_SEAT[1] - VYASA_STANDING[1], BRAHMA_SEAT[0] - VYASA_STANDING[0])),
                      "C8B89A", seated=False)
    brahma = figure("PRX_Brahma", chars, BRAHMA_SEAT, -90.0, "E8B04A", scale=1.25, heads=4, emit=0.6)
    lotus = cyl("PRX_Brahma_Lotus", chars, (BRAHMA_SEAT[0], BRAHMA_SEAT[1], BRAHMA_SEAT[2] - 0.08), 0.5, 0.08,
                mat("lotus", "E89AAA", 0.4))
    parent_all(brahma, [lotus])
    ganesha = figure("PRX_Ganesha", chars, GANESHA_MAT, 180.0, "D88A3A", scale=1.2, trunk=True)

    show_only(vyasa, [rng("S01", "S02"), rng("S04", "S12")], last)
    show_only(vyasa_up, [rng("S03", "S03")], last)
    show_only(brahma, [rng("S03", "S05")], last)
    show_only(ganesha, [rng("S06", "S12")], last)

    sc.timeline_markers.clear()
    cam_of = {}
    for s in SHOTS:
        a, b = starts[s["id"]]
        cam = add_camera(cams, s, a, b)
        cam_of[s["id"]] = cam
        m = sc.timeline_markers.new(s["id"], frame=a)
        m.camera = cam
    sc.camera = cam_of[SHOTS[0]["id"]]
    sc.frame_start, sc.frame_end = 1, last
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = 1280, 536
    sc.render.resolution_percentage = RES_PCT
    print(f"layout: {len(SHOTS)} shots, frames 1-{last} ({last / FPS:.0f} s)")

    OUT_DIR.mkdir(exist_ok=True)
    if DO_RENDER:
        sc.render.engine = "BLENDER_EEVEE" if ENGINE.upper().startswith("EEVEE") else "CYCLES"
        if sc.render.engine == "CYCLES":
            sc.cycles.device = "CPU"
            sc.cycles.samples = SAMPLES
            sc.cycles.use_denoising = True
        stills = []
        for s in SHOTS:
            if ONLY and s["id"] not in ONLY:
                continue
            a, b = starts[s["id"]]
            sc.frame_set((a + b) // 2)
            sc.camera = cam_of[s["id"]]
            out = OUT_DIR / f"{s['id']}_{s['panel']}.png"
            sc.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            stills.append(out)
            print(f"layout: rendered {out.name}")
        contact_sheet(stills)
    if DO_SAVE:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "layout_sc01.blend"), copy=True)
        print("layout: saved layout/layout_sc01.blend")


def contact_sheet(paths, cols=3):
    """Tile the stills into layout/contact_sheet.png (numpy ships with Blender and with the bpy wheel)."""
    if not paths:
        return
    import numpy as np
    imgs = []
    for p in paths:
        im = bpy.data.images.load(str(p))
        w, h = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        imgs.append(px)
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    pad = 6
    rows = math.ceil(len(imgs) / cols)
    sheet = np.zeros((rows * (h + pad) + pad, cols * (w + pad) + pad, 4), dtype=np.float32)
    sheet[..., 3] = 1.0
    for i, px in enumerate(imgs):
        r, c = divmod(i, cols)
        y0 = sheet.shape[0] - (r + 1) * (h + pad)  # Blender pixel rows start at the bottom
        x0 = pad + c * (w + pad)
        sheet[y0:y0 + h, x0:x0 + w] = px
    out = bpy.data.images.new("contact_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels = sheet.ravel()
    out.filepath_raw = str(OUT_DIR / "contact_sheet.png")
    out.file_format = "PNG"
    out.save()
    print("layout: contact_sheet.png")


main()
