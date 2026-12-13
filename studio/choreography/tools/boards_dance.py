"""Storyboard panels for S4E15 sc03 "Brihannala's Lesson" (beats D1-D5, 75 s).

Greybox previz: Virata's dancing hall + primitive proxy mannequins, Cycles CPU stills,
then Pillow contact sheets with caption strips and travel arrows.

Usage (bpy 5.3 as a Python module, headless):
  python3 boards_dance.py render   # Cycles stills -> /mnt/project-files/choreography/renders/boards_dance/
  python3 boards_dance.py compose  # sheets -> studio/choreography/dance_brihannala/storyboard/
  python3 boards_dance.py all

Cameras: if dance_brihannala/coverage.json exists and has an entry whose id matches a panel's
sub-shot id with camera pos/target, that camera is used; otherwise the defaults below.
Safety/style: teacher-pupil lesson; full figures, modest costumes, no body-focused framing.
"""
import json, math, os, sys, time

REPO = "/home/claude/mahabharat"
DANCE = os.path.join(REPO, "studio/choreography/dance_brihannala")
RAW = "/mnt/project-files/choreography/renders/boards_dance"
SHEETS = os.path.join(DANCE, "storyboard")
W, H = 640, 360

BRI_HOME = (0.0, 3.0)
LINE = {"M1": (-2, -1), "M2": (-1, -1), "U": (0, -1), "M3": (1, -1), "M4": (2, -1)}
V = {"U": (0, 0.5), "M2": (-1, -0.3), "M3": (1, -0.3), "M1": (-2, -1.1), "M4": (2, -1.1)}


def circle_pos(phase=0.0, r=1.6, c=(0, -0.5)):
    out = {}
    for i, k in enumerate(["U", "M3", "M4", "M1", "M2"]):
        a = math.radians(90 + i * 72) + phase
        out[k] = (c[0] + r * math.cos(a), c[1] + r * math.sin(a), math.degrees(a) + 90)  # yaw = tangent (CCW travel)
    return out


# ---------------------------------------------------------------- panel table
# pose keys per figure: (x, y, yaw_deg [0 = facing +Y], sit 0..1, right_arm, left_arm, lean_deg)
def girls(pos, sit, ra, la, yaw=0, uttara=None):
    d = {}
    for k, p in pos.items():
        y = p[2] if len(p) > 2 else yaw
        d[k] = (p[0], p[1], y, sit, ra, la, 0)
    if uttara:
        d["U"] = uttara
    return d


C = circle_pos(0.3)
PANELS = [
    dict(id="P01", beat="D1", t=0.0, sub="E15-03-01.D1a", shot="WS establishing",
         action="Hall at lamp-light. Girls in a line, stillness (anjali at chest). Brihannala waits.",
         move="Slow push-in, 2 m over 10 s", cam=((-6.0, -4.5, 3.2), (0.0, 0.9, 0.9), 24),
         figs=dict(B=(0, 3, 180, 0, "anjali", "anjali", 0), **girls(LINE, 0, "anjali", "anjali"))),
    dict(id="P02", beat="D1", t=5.0, sub="E15-03-01.D1b", shot="MS over the line",
         action="Brihannala claps the tala and recites syllables; girls wake eyes, neck, then hastas (alapadma).",
         move="Lock-off, slight rack to Brihannala", cam=((0.9, -3.4, 1.45), (0.0, 3.0, 1.25), 35),
         figs=dict(B=(0, 3, 180, 0, "clap", "clap", 0), **girls(LINE, 0, "alapadma_chest", "waist"))),
    dict(id="P03", beat="D2", t=10.0, sub="E15-03-01.D2a", shot="MLS demonstration",
         action="Cycle 3: Brihannala demonstrates the phrase: aramandi, arms in pataka lines.",
         move="Slow truck left with her", cam=((1.3, -0.4, 1.15), (0.0, 3.0, 0.95), 30),
         figs=dict(B=(0, 3, 180, 1, "pataka_side", "pataka_side", 0), **girls(LINE, 0, "anjali", "anjali"))),
    dict(id="P04", beat="D2", t=17.5, sub="E15-03-01.D2b", shot="Profile 2-shot",
         action="Cycle 4: Uttara mirrors the phrase opposite her teacher; maidens watch behind.",
         move="Lock-off profile", cam=((-4.6, 0.6, 1.2), (0.0, 0.6, 0.95), 32),
         figs=dict(B=(0, 1.7, 180, 1, "alapadma_up", "pataka_side", 0),
                   U=(0, -0.4, 0, 0.9, "alapadma_up", "pataka_side", 0),
                   M1=(-1.6, -2.4, 0, 0, "anjali", "anjali", 0), M2=(-0.6, -2.6, 0, 0, "anjali", "anjali", 0),
                   M3=(0.6, -2.6, 0, 0, "anjali", "anjali", 0), M4=(1.6, -2.4, 0, 0, "anjali", "anjali", 0))),
    dict(id="P05", beat="D2", t=22.5, sub="E15-03-01.D2c", shot="MS frontal",
         action="Cycle 5: the slip (Uttara's arm line drops); Brihannala, at her side, shows the true line. Cycle 6 clean repeat.",
         move="Gentle push-in on the correction", cam=((0.6, 2.9, 1.35), (0.45, -0.4, 1.0), 30),
         figs=dict(B=(1.1, -0.2, 0, 0.6, "pataka_side", "waist", 0),
                   U=(0, -0.4, 0, 0.5, "droop", "pataka_side", -6),
                   M1=(-1.6, -2.4, 0, 0, "anjali", "anjali", 0), M2=(-0.6, -2.6, 0, 0, "anjali", "anjali", 0),
                   M3=(0.6, -2.6, 0, 0, "anjali", "anjali", 0), M4=(1.6, -2.4, 0, 0, "anjali", "anjali", 0))),
    dict(id="P06", beat="D3", t=31.0, sub="E15-03-01.D3a", shot="High WS ensemble",
         action="Cycle 7: ensemble in a line, aramandi, pataka arms; Brihannala keeps time at the side.",
         move="Crane down 1 m", cam=((0.0, 4.5, 3.3), (0.0, -0.8, 0.6), 26),
         figs=dict(B=(3.6, 2.4, 225, 0, "clap", "clap", 0), **girls(LINE, 1, "pataka_side", "pataka_side"))),
    dict(id="P07", beat="D3", t=37.5, sub="E15-03-01.D3b", shot="Top shot",
         action="Cycle 8: line opens into a V, Uttara at the apex toward her teacher; arrows = travel (frame bottom = Brihannala's side).",
         move="Overhead, slow rotate 10 deg", cam=((0.0, 0.6, 9.0), (0.0, -0.2, 0.0), 24),
         arrows=[((-2, -1), (-2, -1.1)), ((-1, -1), (-1, -0.3)), ((0, -1), (0, 0.5)), ((1, -1), (1, -0.3)), ((2, -1), (2, -1.1))],
         figs=dict(B=(3.6, 2.4, 225, 0, "clap", "clap", 0), **girls(V, 0.6, "alapadma_up", "pataka_side"))),
    dict(id="P08", beat="D3", t=47.5, sub="E15-03-01.D3c", shot="3/4 WS circle",
         action="Cycle 10: V winds into a circle, phrase at double speed (from 40.0 s).",
         move="Orbit 30 deg against the circle", cam=((-4.6, -4.6, 2.5), (0.0, -0.4, 0.8), 28),
         circle=True,
         figs=dict(B=(3.6, 2.4, 225, 0, "clap", "clap", 0), **girls(C, 0.6, "pataka_side", "alapadma_up"))),
    dict(id="P09", beat="D4", t=58.0, sub="E15-03-01.D4a", shot="Low WS footwork",
         action="Cycle 12: rapid footwork (tatta adavu) in a line, full figures, feet and hands both in frame.",
         move="Low dolly back 1 m", cam=((0.0, 4.4, 0.55), (0.0, -0.6, 0.95), 26),
         figs=dict(B=(3.6, 2.4, 225, 0, "clap", "clap", 0), **girls(LINE, 1, "pataka_side", "pataka_side"))),
    dict(id="P10", beat="D4", t=64.0, sub="E15-03-01.D4b", shot="MWS turns",
         action="Cycle 13: turns (bhramari); arms open in pataka, one hand alapadma overhead.",
         move="Whip-pan follow, settle", cam=((3.9, 1.8, 1.6), (0.0, -0.8, 1.0), 30), spin=True,
         figs=dict(B=(3.6, 2.6, 225, 0, "clap", "clap", 0),
                   U=(0, -1, 90, 0.3, "alapadma_up", "pataka_side", 0), M1=(-2, -1, 45, 0.3, "pataka_side", "alapadma_up", 0),
                   M2=(-1, -1, 300, 0.3, "alapadma_up", "pataka_side", 0), M3=(1, -1, 150, 0.3, "pataka_side", "pataka_side", 0),
                   M4=(2, -1, 240, 0.3, "alapadma_up", "pataka_side", 0))),
    dict(id="P11", beat="D4/D5", t=70.0, sub="E15-03-01.D4c", shot="WS final pose",
         action="SAM at 70.0 s: all land the final pose (aramandi, alapadma high, pataka side). Tableau holds.",
         move="Hard lock-off on the sam", cam=((0.0, 4.4, 1.7), (0.0, -0.5, 0.9), 26),
         figs=dict(B=(3.6, 2.4, 225, 0, "anjali", "anjali", 0), **girls(LINE, 1, "alapadma_up", "pataka_side"))),
    dict(id="P12", beat="D5", t=74.0, sub="E15-03-01.D5a", shot="Drift to bedstead",
         action="Cycle 15: held tableau soft at frame left; Brihannala's quiet pride; camera drifts to the bedstead.",
         move="Slow pan right + push 1 m to the corner", cam=((-2.5, -4.5, 2.0), (4.8, 3.6, 0.6), 24),
         figs=dict(B=(2.0, 2.2, 215, 0, "anjali", "anjali", 0), **girls(LINE, 1, "alapadma_up", "pataka_side"))),
]

# panels where the coverage.json camera sat inside / behind the proxy formation: keep x<0 (axis rule), reframe
OWN_CAM = {"P08": ((-4.6, -4.6, 2.5), (0.0, -0.4, 0.8), 28),
           "P09": ((-4.2, -4.2, 0.7), (0.0, -0.8, 0.9), 24),
           "P11": ((-4.4, -3.9, 1.7), (0.0, -0.6, 0.9), 26)}

COL = {
    "B": ((0.698, 0.133, 0.133), 1.80),   # #B22222
    "U": ((0.784, 0.706, 0.878), 1.58),   # #C8B4E0
    "M1": ((0.55, 0.62, 0.72), 1.56), "M2": ((0.90, 0.88, 0.80), 1.60),
    "M3": ((0.60, 0.66, 0.76), 1.55), "M4": ((0.92, 0.90, 0.83), 1.58),
}

# arm presets: (upper-arm dir, forearm dir, hand) in figure-local space for the RIGHT arm (x = right, y = forward, z = up)
ARMS = {
    "pataka_side": ((1, 0.12, -0.12), (1, 0.3, 0.12), "pataka"),
    "alapadma_up": ((0.55, 0.1, 0.8), (-0.15, 0.1, 1), "alapadma"),
    "alapadma_chest": ((0.35, 0.3, -0.9), (-0.55, 0.8, 0.35), "alapadma"),
    "waist": ((0.5, -0.25, -0.85), (-0.45, 0.45, -0.1), "fist"),
    "anjali": ((0.25, 0.35, -0.9), (-0.65, 0.65, 0.45), "pataka"),
    "clap": ((0.25, 0.55, -0.75), (-0.7, 0.6, 0.35), "pataka"),
    "droop": ((1, 0.15, -0.55), (0.8, 0.2, -0.75), "pataka"),
}


def load_coverage():
    p = os.path.join(DANCE, "coverage.json")
    if not os.path.exists(p):
        return {}
    try:
        data = json.load(open(p))
    except Exception:
        return {}
    items = data if isinstance(data, list) else data.get("shots") or data.get("subshots") or data.get("coverage") or []
    out = {}
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        sid = it.get("id") or it.get("sub_shot") or it.get("subshot_id")
        cam = it.get("camera", it)
        pos = cam.get("cam_pos") or cam.get("pos") or cam.get("location") or cam.get("position")
        tgt = cam.get("cam_target") or cam.get("target") or cam.get("look_at") or cam.get("aim")
        if sid and pos and tgt and len(pos) == 3 and len(tgt) == 3:
            out[sid] = (tuple(pos), tuple(tgt), float(cam.get("lens_mm", cam.get("lens", 30))))
            if "t_in" in it and "t_out" in it:  # also index by time window, so panels pick the shot that covers them
                out.setdefault("_by_time", []).append((float(it["t_in"]), float(it["t_out"]), sid, it.get("camera_move")))
    return out


# ---------------------------------------------------------------- bpy scene
def build_and_render():
    import bpy
    from mathutils import Vector, Matrix, Euler

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 3
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.9
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.09, 0.06, 0.04, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.world = world

    mats = {}

    def mat(name, rgb, metal=0.0, emit=0.0, rough=0.7):
        key = (name, rgb, metal, emit)
        if key in mats:
            return mats[key]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = emit
        mats[key] = m
        return m

    def put(obj, m, coll):
        obj.data.materials.append(m)
        for c in obj.users_collection:
            c.objects.unlink(obj)
        coll.objects.link(obj)
        return obj

    hall = bpy.data.collections.new("hall")
    sc.collection.children.link(hall)
    wood = mat("floor", (0.32, 0.20, 0.11), rough=0.5)
    stone = mat("stone", (0.62, 0.52, 0.40))
    dark = mat("bedwood", (0.20, 0.11, 0.05))
    gold = mat("gold", (0.85, 0.62, 0.22), metal=1.0, rough=0.35)
    lampm = mat("lamp", (1.0, 0.62, 0.25), emit=25.0)

    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.scale = (14, 10, 1); put(o, wood, hall)
    for loc, sca in [((0, 5.1, 2.5), (14.4, 0.2, 5)), ((0, -5.1, 2.5), (14.4, 0.2, 5)), ((-7.1, 0, 2.5), (0.2, 10, 5)), ((7.1, 0, 2.5), (0.2, 10, 5))]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object; o.scale = sca; put(o, stone, hall)
    # dais rug under the teacher's spot
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=0.02, location=(0, 3.2, 0.01))
    put(bpy.context.object, mat("rug", (0.45, 0.12, 0.08)), hall)
    # pillar rows along both sides and the back
    pill = [(x, y) for x in (-6.0, 6.0) for y in (-3.6, -1.2, 1.2, 3.6)] + [(x, 4.4) for x in (-3.6, -1.2, 1.2, 3.6)]
    for (x, y) in pill:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=4.6, location=(x, y, 2.3))
        put(bpy.context.object, stone, hall)
        for z in (0.15, 4.45):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
            o = bpy.context.object; o.scale = (0.75, 0.75, 0.3); put(o, stone, hall)
    # lamps: emissive spheres on stands near pillars
    for (x, y) in [(-5.3, -2.4), (-5.3, 2.4), (5.3, -2.4), (5.3, 1.0), (-2.4, 4.6), (2.4, 4.6)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1.3, location=(x, y, 0.65))
        put(bpy.context.object, gold, hall)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(x, y, 1.38))
        put(bpy.context.object, lampm, hall)
    for loc, e in [((-3.5, 1.5, 3.2), 900), ((3.0, -2.5, 3.2), 700), ((4.6, 3.2, 2.2), 300)]:
        ld = bpy.data.lights.new("pt", "POINT"); ld.energy = e; ld.color = (1.0, 0.72, 0.45); ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new("pt", ld); lo.location = loc; hall.objects.link(lo)
    sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 1.0; sd.color = (1.0, 0.85, 0.65); sd.angle = 0.2
    so = bpy.data.objects.new("sun", sd); so.rotation_euler = (math.radians(50), 0, math.radians(30)); hall.objects.link(so)
    # heavy wooden bedstead in the back-right corner
    bx, by = 5.4, 3.9
    bpy.ops.mesh.primitive_cube_add(size=1, location=(bx, by, 0.45))
    o = bpy.context.object; o.scale = (2.1, 1.3, 0.22); put(o, dark, hall)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(bx, by, 0.6))
    o = bpy.context.object; o.scale = (1.95, 1.15, 0.1); put(o, mat("bedcloth", (0.55, 0.42, 0.28)), hall)
    for dx in (-1.0, 1.0):
        for dy in (-0.6, 0.6):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=1.6 if dy > 0 else 0.9,
                                                location=(bx + dx, by + dy, 0.8 if dy > 0 else 0.45))
            put(bpy.context.object, dark, hall)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(bx, by + 0.6, 1.25))
    o = bpy.context.object; o.scale = (2.1, 0.1, 0.5); put(o, dark, hall)

    figs = bpy.data.collections.new("figs")
    sc.collection.children.link(figs)

    def seg(p1, p2, r1, r2, m):
        p1, p2 = Vector(p1), Vector(p2)
        d = p2 - p1
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r1, radius2=r2, depth=d.length, location=(p1 + p2) / 2)
        o = bpy.context.object
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
        return put(o, m, figs)

    def ball(p, r, m, sx=1, sy=1, sz=1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=p)
        o = bpy.context.object; o.scale = (sx, sy, sz)
        return put(o, m, figs)

    def ring(p, axis, r, m):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.22, major_segments=16, minor_segments=6, location=p)
        o = bpy.context.object
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector(axis).normalized().to_track_quat("Z", "Y")
        return put(o, m, figs)

    skin = mat("skin", (0.55, 0.36, 0.22))
    silver = mat("silver", (0.80, 0.80, 0.84), metal=0.8, rough=0.35)
    teal = mat("teal", (0.0, 0.50, 0.50))
    hair = mat("hair", (0.04, 0.03, 0.03))

    def figure(key, x, y, yaw, sit, ra, la, lean):
        rgb, Hh = COL[key]
        u = Hh / 1.8
        R = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y")
        org = Vector((x, y, 0))
        L = lambda v: org + (R @ Vector(v))  # local -> world
        Ld = lambda v: (R.to_3x3() @ Vector(v)).normalized()
        cloth = mat("cloth_" + key, rgb)
        upper = silver if key == "U" else cloth
        drop = 0.17 * u * sit
        waist = 1.02 * u - drop
        sh = 1.48 * u - drop
        # skirt (long, floor length) and feet
        spread = 0.33 * u + 0.16 * u * sit
        seg(L((0, 0, 0.03)), L((0, 0, waist)), spread, 0.15 * u, cloth)
        for s in (-1, 1):
            fx = s * (0.12 * u + 0.12 * u * sit)
            ball(L((fx, 0.06 * u, 0.04)), 0.06 * u, skin, 0.8, 1.6, 0.5)
            ring(L((fx, 0.0, 0.09)), Ld((0, 0, 1)), 0.05 * u, gold)  # anklet bells
        # torso (upper garment covers it), sash
        seg(L((0, 0, waist - 0.02)), L((0, 0, sh)), 0.15 * u, 0.17 * u, upper)
        seg(L((0, 0, waist)), L((0, 0, waist + 0.06 * u)), 0.165 * u, 0.165 * u, gold if key in ("B", "U") else cloth)
        seg(L((0, 0, sh - 0.02)), L((0, 0, sh + 0.09 * u)), 0.05 * u, 0.045 * u, skin)  # neck
        hz = sh + 0.2 * u
        ball(L((0, 0, hz)), 0.11 * u, skin, 0.9, 1.0, 1.12)  # blank face
        ball(L((0, -0.02 * u, hz + 0.03 * u)), 0.112 * u, hair, 0.92, 0.95, 1.05).location = L((0, -0.025 * u, hz + 0.035 * u))
        if key == "B":
            seg(L((0, -0.09 * u, hz)), L((0, -0.16 * u, waist - 0.05)), 0.04, 0.012, hair)  # long braid
            for s in (-1, 1):
                ring(L((s * 0.1 * u, 0, hz - 0.06 * u)), Ld((1, 0, 0)), 0.035, gold)  # large ear-rings
        else:
            seg(L((0, -0.09 * u, hz)), L((0, -0.12 * u, sh - 0.15 * u)), 0.03, 0.012, hair)
        if key == "U":
            seg(L((0.04 * u, -0.08 * u, hz + 0.08 * u)), L((0.08 * u, -0.16 * u, hz + 0.24 * u)), 0.018, 0.04, teal)  # plume
        # arms
        for side, preset in ((1, ra), (-1, la)):
            ua, fa, hand = ARMS[preset]
            ua = Vector((ua[0] * side, ua[1], ua[2])).normalized()
            fa = Vector((fa[0] * side, fa[1], fa[2])).normalized()
            s0 = Vector((side * 0.19 * u, 0, sh - 0.03 * u))
            el = s0 + ua * 0.30 * u
            wr = el + fa * 0.26 * u
            seg(L(s0), L(el), 0.05 * u, 0.042 * u, upper if key != "B" else cloth)
            seg(L(el), L(wr), 0.04 * u, 0.032 * u, skin)
            ring(L(wr - fa * 0.03 * u), Ld(fa), 0.042 * u, gold)
            if key == "B":
                ring(L(wr - fa * 0.06 * u), Ld(fa), 0.044 * u, gold)  # conch bracelets
            tip = wr + fa * 0.09 * u
            if hand == "alapadma":
                ball(L(wr + fa * 0.03 * u), 0.035 * u, skin)
                side_v = fa.cross(Vector((0, 0, 1)))
                if side_v.length < 0.1:
                    side_v = Vector((1, 0, 0))
                side_v.normalize()
                for a in (-50, -20, 10, 40):
                    dv = (Matrix.Rotation(math.radians(a), 3, fa.cross(side_v)) @ fa).normalized()
                    seg(L(wr + fa * 0.03 * u), L(wr + fa * 0.03 * u + dv * 0.08 * u), 0.012, 0.007, skin)
            elif hand == "pataka":
                seg(L(wr), L(tip), 0.03 * u, 0.018 * u, skin)
            else:
                ball(L(wr + fa * 0.03 * u), 0.04 * u, skin)

    cov_cache = None
    os.makedirs(RAW, exist_ok=True)
    log = []
    for P in PANELS:
        if cov_cache is None:
            cov_cache = load_coverage()  # read after the hall is built (another worker may write it meanwhile)
        for o in list(figs.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for k, f in P["figs"].items():
            figure(k, *f)
        for (a, b, sid, mv) in cov_cache.get("_by_time", []):
            if a <= P["t"] < b or (P["t"] == b == 75.0):
                P["sub"] = sid
                if mv:
                    P["move"] = mv
                break
        pos, tgt, lens = cov_cache.get(P["sub"], P["cam"])
        P["cam_src"] = "coverage.json" if P["sub"] in cov_cache else "default"
        if P["id"] in OWN_CAM:  # coverage camera clipped these proxy layouts; own camera, still on the x<0 side of the line
            pos, tgt, lens = OWN_CAM[P["id"]]
            P["cam_src"] = "own (x<0 side)"
        cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.clip_end = 100
        co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co)
        co.location = pos
        co.rotation_mode = "QUATERNION"
        co.rotation_quaternion = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y")
        sc.camera = co
        sc.render.filepath = os.path.join(RAW, P["id"] + ".png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        log.append((P["id"], round(dt, 1), P["cam_src"]))
        print("rendered", P["id"], round(dt, 1), "s", flush=True)
        # store projected travel arrows / spin markers for the composer
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        def proj(p):
            v = world_to_camera_view(sc, co, Vector(p))
            return (round(v.x * W, 1), round((1 - v.y) * H, 1))
        extra = {}
        if P.get("arrows"):
            extra["arrows"] = [(proj((a[0], a[1], 0.05)), proj((b[0], b[1], 0.05))) for a, b in P["arrows"]]
        if P.get("circle"):
            pts = [proj((1.6 * math.cos(a) * 1.25, -0.5 + 1.6 * math.sin(a) * 1.25, 0.05)) for a in
                   [math.radians(d) for d in range(0, 361, 15)]]
            extra["polyline"] = pts
        if P.get("spin"):
            extra["spins"] = [proj((f[0], f[1], 1.9 * COL[k][1] / 1.8 - 0.1)) for k, f in P["figs"].items() if k != "B"]
        json.dump(extra, open(os.path.join(RAW, P["id"] + ".json"), "w"))
        bpy.data.objects.remove(co, do_unlink=True)
    json.dump(log, open(os.path.join(RAW, "render_log.json"), "w"))


# ---------------------------------------------------------------- Pillow sheets
def compose():
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(SHEETS, exist_ok=True)
    def font(sz, bold=False):
        for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")]:
            if os.path.exists(p):
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()
    f_t, f_b, f_s = font(26, True), font(15, True), font(13)
    log = {}
    lp = os.path.join(RAW, "render_log.json")
    if os.path.exists(lp):
        log = {a: (b, c) for a, b, c in json.load(open(lp))}
    CAP = 96

    def wrap(d, text, fnt, width):
        words, lines, cur = text.split(), [], ""
        for w_ in words:
            t = (cur + " " + w_).strip()
            if d.textlength(t, font=fnt) > width:
                lines.append(cur); cur = w_
            else:
                cur = t
        lines.append(cur)
        return lines

    def arrow(d, a, b, col, w=4):
        d.line([a, b], fill=col, width=w)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        for s in (-1, 1):
            d.line([b, (b[0] - 14 * math.cos(ang + s * 0.45), b[1] - 14 * math.sin(ang + s * 0.45))], fill=col, width=w)

    tiles = []
    for P in PANELS:
        fp = os.path.join(RAW, P["id"] + ".png")
        im = Image.open(fp).convert("RGB") if os.path.exists(fp) else Image.new("RGB", (W, H), (40, 40, 40))
        d = ImageDraw.Draw(im)
        ex = {}
        jp = os.path.join(RAW, P["id"] + ".json")
        if os.path.exists(jp):
            ex = json.load(open(jp))
        yel = (255, 214, 64)
        for a, b in ex.get("arrows", []):
            if math.dist(a, b) > 8:
                arrow(d, tuple(a), tuple(b), yel)
        if ex.get("polyline"):
            pts = [tuple(p) for p in ex["polyline"]]
            d.line(pts[:-3], fill=yel, width=3)
            arrow(d, pts[-4], pts[-2], yel, 3)
        for p in ex.get("spins", []):
            x, y = p
            d.arc([x - 22, y - 9, x + 22, y + 9], 200, 520, fill=yel, width=3)
            arrow(d, (x + 14, y + 8), (x + 22, y + 1), yel, 3)
        if P["beat"] == "D5" or P["id"] == "P01":
            pass
        tile = Image.new("RGB", (W, H + CAP), (246, 242, 234))
        tile.paste(im, (0, 0))
        d = ImageDraw.Draw(tile)
        t = P["t"]
        cyc = int(t // 5) + 1
        cnt = int(round((t % 5) / (5 / 8))) + 1
        hdr = "%s  %s  t=%.1fs  cycle %d / count %d  %s  [%s]" % (P["id"], P["beat"], t, cyc, cnt, P["sub"], P["shot"])
        d.rectangle([0, H, W, H + 22], fill=(120, 28, 28))
        d.text((8, H + 3), hdr, font=f_b, fill=(255, 255, 255))
        y = H + 26
        for ln in wrap(d, P["action"], f_s, W - 16)[:3]:
            d.text((8, y), ln, font=f_s, fill=(20, 20, 20)); y += 17
        d.text((8, H + CAP - 19), "CAM: " + P["move"], font=f_s, fill=(110, 40, 20))
        tiles.append(tile)

    title = "S4E15 sc03 Brihannala's Lesson, storyboard v1 (Claude, previz greybox)"
    pad, cols = 16, 2
    for si in range(0, len(tiles), 6):
        group = tiles[si:si + 6]
        rows = math.ceil(len(group) / cols)
        tw, th = W, H + CAP
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad + 70), (30, 26, 24))
        d = ImageDraw.Draw(sheet)
        d.text((pad, 14), title, font=f_t, fill=(240, 220, 180))
        beats = sorted({PANELS[si + i]["beat"] for i in range(len(group))})
        d.text((pad, 46), "Panels %s-%s | beats %s | 96 BPM, 8-beat cycle = 5.0 s, sam at 0,5..70 s | yellow = travel/turns | greybox proxies, faces blank"
               % (PANELS[si]["id"], PANELS[si + len(group) - 1]["id"], ", ".join(beats)), font=f_s, fill=(200, 190, 170))
        for i, tl in enumerate(group):
            r, c = divmod(i, cols)
            sheet.paste(tl, (pad + c * (tw + pad), 70 + pad + r * (th + pad)))
        name = "sheet_D1-D5_p%02d-%02d.jpg" % (si + 1, si + len(group))
        out = os.path.join(SHEETS, name)
        sheet = sheet.resize((sheet.width * 3 // 4, sheet.height * 3 // 4), Image.LANCZOS)
        q = 85
        while True:
            sheet.save(out, "JPEG", quality=q, optimize=True)
            if os.path.getsize(out) <= 400 * 1024 or q <= 40:
                break
            q -= 8
        print("sheet", out, os.path.getsize(out) // 1024, "KB q", q)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("render", "all"):
        build_and_render()
    if mode in ("compose", "all"):
        compose()
