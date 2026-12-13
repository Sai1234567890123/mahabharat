"""Scene layout builder for S1E02-S1E04 (Blender 5.3). Shared by every scNN/layout_scNN.py.

Builds one scene's layout file from its shot cards (scNN/shots.json):

  * the set: the built Blender set where one exists (HRM opens world/hermitage/hermitage_set.blend read-only and never
    writes back), otherwise a grey-box proxy of the world from sets.py (riverbank, Himalayan pool, cloud court,
    marble hall, Kashi court, Mathura courtyard, Gandhara hill court). A scene whose shots move between worlds (for
    example a flashback) gets one proxy set per world, side by side 200 m apart on X, and each shot's camera is
    offset into its own set.
  * one grey-box proxy per character tag and pose (standing, seated, kneeling, lying, infant bundle; read off the
    card's words by blockout.poses), placed per shot at its blockout.stage zone (blockout.char_positions), facing screen right if staged
    LEFT, screen left if staged RIGHT, else toward camera. A red nose box shows the facing. Gods staged in the sky
    glow gold. Each proxy is visible only in the shots it is in.
  * one camera per shot, LAY_<id>_<panel>, from blockout.cam / blockout.target / lens_mm (filled by blockout.py),
    keyframed over dur*24 frames for its camera_move.
  * frame range 1..runtime*24 with one timeline marker per shot bound to its camera, so the timeline cuts like the
    edit. Render size 1280x536 (the 2.39:1 picture inside 16:9; letterbox bars come in the edit).
  * --render: one still per shot at its middle frame (Cycles on the CPU, so no GPU needed) to scNN/layout/ and a
    contact_sheet.png; --save also saves scNN/layout/layout_scNN.blend. scNN/layout/ is ignored by git.

Run it through the scene's wrapper:
    blender -b -P scNN/layout_scNN.py -- --render [--save] [--only S01,S04] [--samples 16] [--res 50] [--proxy-set]
    python  scNN/layout_scNN.py -- --render          # with the bpy 5.3 wheel instead of Blender
"""
import hashlib
import json
import math
import pathlib
import sys

import bpy
from mathutils import Vector

LIB = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LIB))
from sets import SETS, zone  # noqa: E402
from blockout import char_positions, poses  # noqa: E402  (one source for where proxies stand)

REPO = LIB.parents[2]
FPS = 24
SET_SPACING = 200.0


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def arg(name, default=None, cast=str):
        if name in argv:
            i = argv.index(name)
            if i + 1 < len(argv):
                return cast(argv[i + 1])
        return default

    return {
        "render": "--render" in argv,
        "save": "--save" in argv,
        "proxy_set": "--proxy-set" in argv,
        "samples": arg("--samples", 16, int),
        "res": arg("--res", 50, int),
        "only": set(filter(None, (arg("--only", "") or "").split(","))),
    }


# ------------------------------------------------------------------------------------------------ helpers
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexcol):
    h = hexcol.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def mat(name, hexcol, emit=0.0, rough=0.8, alpha=1.0):
    m = bpy.data.materials.get(f"LAY_{name}")
    if m:
        return m
    c = rgb(hexcol)
    m = bpy.data.materials.new(f"LAY_{name}")
    m.diffuse_color = (*c, alpha)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*c, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        if emit:
            bsdf.inputs["Emission Color"].default_value = (*c, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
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
    if material is not None:
        o.data.materials.append(material)
    return o


def cyl(name, col, loc, r, h, material, verts=16):
    return _add(bpy.ops.mesh.primitive_cylinder_add, name, col, material, vertices=verts, radius=r, depth=h,
                location=(loc[0], loc[1], loc[2] + h / 2))


def ball(name, col, loc, r, material, squash=1.0):
    o = _add(bpy.ops.mesh.primitive_uv_sphere_add, name, col, material, radius=r, segments=16, ring_count=8,
             location=loc)
    o.scale = (1.0, 1.0, squash)
    return o


def cone(name, col, loc, r1, r2, h, material):
    return _add(bpy.ops.mesh.primitive_cone_add, name, col, material, vertices=16, radius1=r1, radius2=r2, depth=h,
                location=(loc[0], loc[1], loc[2] + h / 2))


def box(name, col, loc, size, material, rot_z=0.0):
    o = _add(bpy.ops.mesh.primitive_cube_add, name, col, material, size=1.0, location=loc,
             rotation=(0.0, 0.0, math.radians(rot_z)))
    o.scale = size
    return o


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


def _interp(obj, kind):
    if obj.animation_data and obj.animation_data.action:
        for fc in _fcurves(obj.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = kind


# ------------------------------------------------------------------------------------------------ proxy sets
def build_proxy_set(code, col, ox):
    """Grey-box stand-in for one world, centred at x = ox. Scale and layout follow sets.py zones."""
    look = SETS[code]["look"]
    g = mat(f"{code}_ground", look["ground"])
    w = mat(f"{code}_water", look["water"], rough=0.15)

    def at(x, y, z=0.0):
        return (ox + x, y, z)

    if code == "CSM":  # cloud terraces round an open lotus of light; no ground, no architecture
        cloud = mat("CSM_cloud", "F6EDE0", emit=0.25)
        # flat terraces stepping up and back; each front edge stays clear of the staging area (y < 4)
        for i, (y, r, top) in enumerate(((0.0, 7.0, 0.0), (12.0, 8.0, 1.0), (24.0, 10.0, 2.2), (40.0, 16.0, 3.6))):
            cyl(f"{code}_Terrace{i}", col, at(0, y, top - 0.3), r, 0.3, cloud, 48)
        for i, x in enumerate((-6, -3.5, 3.5, 6)):
            ball(f"{code}_CloudPuff{i}", col, at(x, 6.0, 1.2), 1.4, cloud, squash=0.45)
        tz = zone(code, "throne")
        cyl(f"{code}_Lotus", col, at(tz[0], tz[1], tz[2] - 0.15), 0.9, 0.15, mat("CSM_lotus", "F4C9C2", emit=1.2))
        ball(f"{code}_Light", col, at(tz[0], tz[1] + 0.6, tz[2] + 2.0), 0.7, mat("CSM_gold", "FFE3A0", emit=6.0))
        box(f"{code}_SkyRoad", col, at(0, 0.0, -0.05), (1.4, 16, 0.02), mat("CSM_road", "DDE8F2", emit=0.6))
        return
    box(f"{code}_Ground", col, at(0, 0, -0.05), (120, 120, 0.1), g)
    if code == "GNG":  # white sand bank, river beyond, great banyan, kasha grass, ferry landing
        box(f"{code}_River", col, at(0, 34.0, -0.32), (120, 60, 0.05), w)
        box(f"{code}_Bank", col, at(0, 3.6, -0.15), (120, 0.6, 0.3), mat("GNG_sand", "EADFC4"))
        trunk = mat("GNG_bark", "5A4632")
        cyl(f"{code}_BanyanTrunk", col, at(-6.5, 5.0), 1.1, 7.0, trunk)
        ball(f"{code}_BanyanCanopy", col, at(-6.5, 5.0, 8.0), 6.5, mat("GNG_leaf", "4E6B3A"), squash=0.45)
        for i in range(6):
            cyl(f"{code}_BanyanRoot{i}", col, at(-9.5 + i * 1.2, 6.2 + (i % 2) * 0.8, -0.3), 0.08, 6.0, trunk, 6)
        grass = mat("GNG_kasha", "E8E2D0")
        for i, (x, y) in enumerate(((-3.5, 2.2), (3.2, 2.8), (5.0, 1.0), (-4.6, -1.8), (2.6, -3.2), (7.5, 3.0))):
            cone(f"{code}_Kasha{i}", col, at(x, y), 0.5, 0.0, 1.3, grass)
        box(f"{code}_Landing", col, at(3.5, 4.8, -0.1), (2.5, 2.4, 0.12), mat("GNG_timber", "6E4B2E"))
        box(f"{code}_Ferry", col, at(3.5, 6.8, -0.2), (1.2, 4.0, 0.35), mat("GNG_hull", "4A3626"))
        cone(f"{code}_Hut", col, at(9.0, 1.5), 2.0, 0.0, 2.8, mat("GNG_thatch", "A89060"))
    elif code == "HIM":  # cold source pool under snow peaks, boulder seat, deodar forest edge
        cyl(f"{code}_Pool", col, at(0, 5.0, -0.32), 3.2, 0.05, w, 32)
        rock = mat("HIM_rock", "6B6A63")
        ball(f"{code}_Boulder", col, at(-2.8, 3.2, 0.2), 0.9, rock, squash=0.6)
        snow = mat("HIM_snow", "F3F6F8")
        for i, (x, y, r, h) in enumerate(((-30, 70, 18, 36), (8, 85, 24, 48), (40, 75, 16, 30))):
            cone(f"{code}_Peak{i}", col, at(x, y), r, 0.0, h, snow)
        tree = mat("HIM_deodar", "2F4A35")
        for i, (x, y) in enumerate(((-8, 6), (-10, 2), (-9, 10), (8, 7), (10, 3), (11, 11), (-6, 13), (6, 14))):
            cone(f"{code}_Deodar{i}", col, at(x, y), 1.1, 0.0, 6.5, tree)
        cone(f"{code}_Hut", col, at(5.5, -2.5), 1.8, 0.0, 2.4, mat("HIM_bark", "7A6548"))
        cyl(f"{code}_Fire", col, at(-1.2, 1.6), 0.3, 0.2, mat("HIM_fire", "FF9A40", emit=3.0))
    elif code in ("HST", "KSH", "MTH", "HIL"):  # halls and courts: floor, columns, dais, back wall, gate
        palette = {"HST": ("F2EEE6", "E9E4DA"), "KSH": ("C98E5A", "B9744A"),
                   "MTH": ("C9A07A", "A8764E"), "HIL": ("A39B84", "7D7562")}[code]
        col_m = mat(f"{code}_column", palette[0])
        wall_m = mat(f"{code}_wall", palette[1])
        for side in (-1, 1):
            for k in range(5):
                cyl(f"{code}_Column{'LR'[side > 0]}{k}", col, at(side * 4.2, -2.0 + k * 2.6), 0.32, 5.5, col_m)
        box(f"{code}_BackWall", col, at(0, 10.5, 3.0), (14, 0.4, 6.0), wall_m)
        tz = zone(code, "throne")
        box(f"{code}_Dais", col, at(tz[0], tz[1], tz[2] / 2), (3.2, 2.2, max(tz[2], 0.1)), wall_m)
        box(f"{code}_Seat", col, at(tz[0], tz[1] + 0.5, tz[2] + 0.45), (1.0, 0.7, 0.9), mat(f"{code}_gold", "C8963C"))
        gz = zone(code, "gate")
        for side in (-1, 1):
            box(f"{code}_Gate{'LR'[side > 0]}", col, at(gz[0] + side * 2.2, gz[1], 2.5), (0.8, 0.8, 5.0), wall_m)
        box(f"{code}_GateLintel", col, at(gz[0], gz[1], 5.2), (5.2, 0.8, 0.6), wall_m)
        if code == "HST":
            box(f"{code}_Steps", col, at(0, 12.5, 0.2), (14, 3, 0.4), col_m)
        if code == "KSH":  # self-choice ring of seats under a cloth canopy
            for i in range(8):
                a = math.radians(200 + i * 20)
                box(f"{code}_KingSeat{i}", col, at(math.cos(a) * 7.0, 3.0 + math.sin(a) * -4.0, 0.25),
                    (0.8, 0.8, 0.5), mat("KSH_seat", "8C3B2E"))
            box(f"{code}_Canopy", col, at(0, 3.0, 6.0), (10, 10, 0.05), mat("KSH_cloth", "D9B44A"))
        if code == "MTH":
            cone(f"{code}_Hut", col, at(-7.0, 4.0), 2.2, 0.0, 3.0, mat("MTH_thatch", "A89060"))
        if code == "HIL":
            for i, (x, y, r) in enumerate(((-25, 40, 18), (10, 55, 26), (35, 45, 20))):
                ball(f"{code}_Hill{i}", col, at(x, y, -r * 0.6), r, mat("HIL_hill", "6F7A52"))
    elif code == "HRM":  # hermitage stand-in, only when hermitage_set.blend is missing
        box(f"{code}_River", col, at(0, 7.0, -0.02), (60, 4.0, 0.05), w)
        cyl(f"{code}_Altar", col, at(0.0, 0.35), 0.35, 0.25, mat("HRM_clay", "9A5A3A"))
        cone(f"{code}_Hut", col, at(-4.9, -2.0), 2.2, 0.0, 3.0, mat("HRM_thatch", "A89060"))
        cyl(f"{code}_Banyan", col, at(-5.2, 5.2), 0.8, 6.0, mat("HRM_bark", "5A4632"))


def add_lighting(code, col, ox):
    look = SETS[code]["look"]
    sun = bpy.data.objects.new(f"Sun_{code}", bpy.data.lights.new(f"Sun_{code}", "SUN"))
    sun.data.energy = 3.5
    sun.data.color = rgb(look["sun"])
    sun.data.angle = math.radians(3.0)
    sun.rotation_euler = (math.radians(55), 0.0, math.radians(-35))
    sun.location = (ox, -10.0, 20.0)
    col.objects.link(sun)


def open_sets(codes, opts, name):
    """Open the hermitage set if this scene is HRM only and the file exists, else build proxies. {code: x offset}."""
    hrm = REPO / SETS["HRM"]["blend"]
    offsets = {c: i * SET_SPACING for i, c in enumerate(codes)}
    if codes == ["HRM"] and hrm.exists() and not opts["proxy_set"]:
        bpy.ops.wm.open_mainfile(filepath=str(hrm))
        print(f"layout: set {hrm.relative_to(REPO)} (read-only)")
        return offsets
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    root = collection(f"{name}_ProxySets", sc.collection)
    for code, ox in offsets.items():
        c = collection(f"SET_{code}", root)
        build_proxy_set(code, c, ox)
        add_lighting(code, c, ox)
    world = bpy.data.worlds.new("LayoutSky")
    sky = SETS[codes[0]]["look"]["sky"]
    world.color = rgb(sky)
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*rgb(sky), 1.0)
        bg.inputs["Strength"].default_value = 0.8
    sc.world = world
    print(f"layout: proxy sets {', '.join(codes)}")
    return offsets


# ------------------------------------------------------------------------------------------------ characters
PALETTE = ("C8B89A", "D88A3A", "7FA3C8", "B86B6B", "8FB07A", "C9A0D0", "E0C060", "7AB8B0", "B0907A", "A0A8C8")
GODS = {"@brahma", "@ganga", "@surya", "@indra", "@yama", "@dharma", "@vayu", "@ashvins", "@agni", "@varuna"}


def tag_colour(tag):
    return PALETTE[int(hashlib.md5(tag.encode()).hexdigest(), 16) % len(PALETTE)]


def figure(tag, col, pose="standing"):
    """Grey-box figure under an empty at its feet (the root that is moved and turned per shot). The red nose box
    points along the root's +X, so facing is set by rotating the root. pose (from blockout.poses, read off the
    card's words): standing about 1.7 m; seated and kneeling shorter; lying along +X with the head at +X; an infant
    is a small white bundle, held at chest height ("infant") or down on a bed or stone ("infant_down")."""
    name = "PRX_" + tag.lstrip("@") + ("" if pose == "standing" else "__" + pose)
    m = mat(f"proxy_{tag.lstrip('@')}", tag_colour(tag), emit=0.8 if tag in GODS else 0.0)
    nose = mat("nose", "C04A2A")
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "SINGLE_ARROW"
    col.objects.link(root)
    if pose == "seated":
        parts = [box(f"{name}_Seat", col, (0, 0, 0.22), (0.42, 0.42, 0.44), m),
                 cyl(f"{name}_Body", col, (0, 0, 0.44), 0.17, 0.46, m),
                 ball(f"{name}_Head", col, (0, 0, 1.0), 0.12, m),
                 box(f"{name}_Nose", col, (0.15, 0, 1.0), (0.07, 0.07, 0.05), nose)]
    elif pose == "kneeling":
        parts = [box(f"{name}_Legs", col, (-0.08, 0, 0.15), (0.5, 0.32, 0.3), m),
                 cyl(f"{name}_Body", col, (0, 0, 0.3), 0.17, 0.7, m),
                 ball(f"{name}_Head", col, (0, 0, 1.12), 0.12, m),
                 box(f"{name}_Nose", col, (0.15, 0, 1.12), (0.07, 0.07, 0.05), nose)]
    elif pose == "lying":
        body = cyl(f"{name}_Body", col, (0, 0, 0.0), 0.17, 1.45, m)
        body.rotation_euler = (0.0, math.radians(90), 0.0)
        body.location = (0.0, 0.0, 0.2)
        parts = [body, ball(f"{name}_Head", col, (0.85, 0, 0.24), 0.12, m),
                 box(f"{name}_Nose", col, (0.85, 0, 0.38), (0.05, 0.07, 0.07), nose)]
    elif pose in ("infant", "infant_down"):
        z = 1.12 if pose == "infant" else 0.12
        cloth = mat("infant_cloth", "F4F1EA", emit=0.3)
        parts = [ball(f"{name}_Bundle", col, (0.0, 0, z), 0.16, cloth, squash=0.6)]
        parts[0].scale = (1.6, 1.0, 0.6)
    else:
        parts = [cyl(f"{name}_Body", col, (0, 0, 0), 0.17, 1.45, m),
                 ball(f"{name}_Head", col, (0, 0, 1.58), 0.12, m),
                 box(f"{name}_Nose", col, (0.15, 0, 1.58), (0.07, 0.07, 0.05), nose)]
    for part in parts:
        part.parent = root  # root sits at the origin here, so no parent inverse is needed
    root["tag"] = tag
    root["pose"] = pose
    return root


def facing(zname):
    return {"left": 0.0, "right": 180.0}.get(zname, -90.0)


# ------------------------------------------------------------------------------------------------ cameras
def add_camera(col, shot, f0, f1, ox):
    b = shot["blockout"]
    c0 = Vector(b["cam"]) + Vector((ox, 0, 0))
    t0 = Vector(b["target"]) + Vector((ox, 0, 0))
    c1, t1 = c0.copy(), t0.copy()
    move = shot.get("camera_move", "locked")
    fwd = (t0 - c0).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    dist = (t0 - c0).length
    if move == "push_in":
        c1 = c0 + (t0 - c0) * 0.15
    elif move == "slow_push":
        c1 = c0 + (t0 - c0) * 0.06
    elif move == "pull_out":
        c1 = c0 - (t0 - c0) * 0.2
    elif move == "track":
        c1, t1 = c0 + right * max(0.12, dist * 0.08), t0 + right * max(0.12, dist * 0.08)
    elif move == "pan":
        t1 = t0 + right * dist * 0.18
    elif move == "tilt_up":
        t1 = t0 + Vector((0, 0, dist * 0.25))
    elif move == "crane_up":
        c1, t1 = c0 + Vector((0, 0, max(1.2, dist * 0.15))), t0 + Vector((0, 0, max(0.6, dist * 0.08)))
    elif move == "crane_down":
        c0 = c0 + Vector((0, 0, max(1.2, dist * 0.15)))
    elif move == "orbit":
        a = math.radians(20)
        rel = c0 - t0
        c1 = t0 + Vector((rel.x * math.cos(a) - rel.y * math.sin(a), rel.x * math.sin(a) + rel.y * math.cos(a), rel.z))
    elif move == "handheld":
        c1 = c0 + right * 0.03 + Vector((0, 0, 0.02))
    name = f"LAY_{shot['id']}_{shot['panel']}"
    cd = bpy.data.cameras.new(name)
    cd.lens = float(shot.get("lens_mm") or 35)
    cd.sensor_width = 36.0
    cd.clip_start = 0.02
    cd.clip_end = 1000.0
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
        _interp(obj, "BEZIER" if move != "locked" else "CONSTANT")
    cam["shot_id"] = shot["id"]
    cam["camera_move"] = move
    cam["route"] = shot.get("route", "")
    cam["shot_type"] = shot.get("shot_type", "")
    return cam


# ------------------------------------------------------------------------------------------------ main
def build(scene_dir):
    """Build (and with --render/--save, render and save) the layout for one scene folder."""
    opts = _args()
    scene_dir = pathlib.Path(scene_dir).resolve()
    data = json.loads((scene_dir / "shots.json").read_text(encoding="utf-8"))
    shots = data["shots"]
    name = scene_dir.name.upper()
    out_dir = scene_dir / "layout"
    missing = [s["id"] for s in shots if "cam" not in (s.get("blockout") or {})]
    if missing:
        raise SystemExit(f"layout: no blockout.cam on {missing}; run _series_layout/blockout.py --write first")

    codes = []
    for s in shots:
        c = s["blockout"]["set"]
        if c not in codes:
            codes.append(c)
    offsets = open_sets(codes, opts, name)
    sc = bpy.context.scene
    lay = collection(f"{name}_Layout", sc.collection)
    chars_col = collection(f"{name}_Characters", lay)
    cams_col = collection(f"{name}_Cameras", lay)

    starts, f = {}, 1
    for s in shots:
        starts[s["id"]] = (f, f + int(s["dur"]) * FPS - 1)
        f += int(s["dur"]) * FPS
    last = f - 1

    # characters: one proxy per tag and pose, moved per shot (constant keys) and shown only in its shots
    keys = []
    for s in shots:
        for t, pose in poses(s).items():
            if (t, pose) not in keys:
                keys.append((t, pose))
    proxies = {k: figure(k[0], chars_col, k[1]) for k in keys}
    for root in proxies.values():
        for o in [root] + list(root.children):
            o.hide_render = o.hide_viewport = True
            o.keyframe_insert("hide_render", frame=1)
            o.keyframe_insert("hide_viewport", frame=1)
    for s in shots:
        a, b = starts[s["id"]]
        set_code = s["blockout"]["set"]
        ox = offsets[set_code]
        stage = s["blockout"].get("stage") or {}
        places = char_positions(s, set_code)
        for t, pose in poses(s).items():
            root = proxies[(t, pose)]
            x, y, z = places[t]
            root.location = (ox + x, y, z)
            root.rotation_euler = (0.0, 0.0, math.radians(facing(stage.get(t, "centre"))))
            root.keyframe_insert("location", frame=a)
            root.keyframe_insert("rotation_euler", frame=a)
            for o in [root] + list(root.children):
                o.hide_render = o.hide_viewport = False
                o.keyframe_insert("hide_render", frame=a)
                o.keyframe_insert("hide_viewport", frame=a)
                o.hide_render = o.hide_viewport = True
                o.keyframe_insert("hide_render", frame=b + 1)
                o.keyframe_insert("hide_viewport", frame=b + 1)
    for root in proxies.values():
        for o in [root] + list(root.children):
            _interp(o, "CONSTANT")

    sc.timeline_markers.clear()
    cam_of = {}
    for s in shots:
        a, b = starts[s["id"]]
        cam = add_camera(cams_col, s, a, b, offsets[s["blockout"]["set"]])
        cam_of[s["id"]] = cam
        m = sc.timeline_markers.new(s["id"], frame=a)
        m.camera = cam
    sc.camera = cam_of[shots[0]["id"]]
    sc.frame_start, sc.frame_end = 1, last
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = 1280, 536
    sc.render.resolution_percentage = opts["res"]
    bg = sc.world.node_tree.nodes.get("Background") if sc.world and sc.world.use_nodes else None
    if bg is not None and len(codes) > 1:
        sock = bg.inputs["Color"]
        for s in shots:
            sock.default_value = (*rgb(SETS[s["blockout"]["set"]]["look"]["sky"]), 1.0)
            sock.keyframe_insert("default_value", frame=starts[s["id"]][0])
        if sc.world.node_tree.animation_data and sc.world.node_tree.animation_data.action:
            for fc in _fcurves(sc.world.node_tree.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
    sc["episode"] = data.get("episode", "")
    print(f"layout: {data.get('episode')} {len(shots)} shots, frames 1-{last} ({last / FPS:.0f} s), "
          f"{len({k[0] for k in keys})} characters")

    out_dir.mkdir(exist_ok=True)
    if opts["render"]:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = opts["samples"]
        sc.cycles.use_denoising = False
        stills = []
        for s in shots:
            if opts["only"] and s["id"] not in opts["only"]:
                continue
            a, b = starts[s["id"]]
            sc.frame_set((a + b) // 2)
            sc.camera = cam_of[s["id"]]
            out = out_dir / f"{s['id']}_{s['panel']}.png"
            sc.render.filepath = str(out)
            bpy.ops.render.render(write_still=True)
            stills.append(out)
            print(f"layout: rendered {out.name}")
        contact_sheet(stills, out_dir)
    if opts["save"]:
        path = out_dir / f"layout_{scene_dir.name}.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True)
        print(f"layout: saved {path.relative_to(scene_dir)}")


def contact_sheet(paths, out_dir, cols=4):
    """Tile the stills into layout/contact_sheet.png (numpy ships with Blender and with the bpy wheel)."""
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
        y0 = sheet.shape[0] - (r + 1) * (h + pad)  # Blender pixel rows start at the bottom
        x0 = pad + c * (w + pad)
        sheet[y0:y0 + h, x0:x0 + w] = px
    out = bpy.data.images.new("contact_sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    out.pixels = sheet.ravel()
    out.filepath_raw = str(out_dir / "contact_sheet.png")
    out.file_format = "PNG"
    out.save()
    print("layout: contact_sheet.png")
