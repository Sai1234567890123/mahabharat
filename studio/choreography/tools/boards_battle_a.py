"""Storyboard for S6E22 sc10 "The Mace Duel", beats B1-B3 (0-45 s).

One script: builds a greybox scene in bpy (Blender 5.3 module, Cycles CPU),
poses two proxy mannequins (Bhima, Duryodhana) per panel, renders 12 key
panels at 640x360 / 8 samples, then composes captioned panels and 2x3
contact sheets with Pillow.

Usage:
    python3 boards_battle_a.py            # render missing panels + compose
    python3 boards_battle_a.py --rerender # render every panel again
    python3 boards_battle_a.py --compose  # compose only (uses existing renders)

Inputs (optional, read if present):
    studio/choreography/battle_mace_duel/coverage.json  (camera sub-shots)
    studio/choreography/battle_mace_duel/moves.json     (positions per time)
Outputs:
    /mnt/project-files/choreography/renders/boards_battle_a/panel_XX.png (raw)
    /mnt/project-files/choreography/renders/boards_battle_a/cap_panel_XX.png
    studio/choreography/battle_mace_duel/storyboard/sheet_B1-B3_N.jpg

Coordinates: metres, Z up, ring centre at origin, radius 9 m. Bhima on the
left (-X) facing +X, Duryodhana on the right (+X) facing -X. Every camera
sits on the -Y side looking towards +Y, so Bhima stays screen-left (180-degree
line = the X axis). Greybox only: blank faces, no blood, no wounds.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CHOREO = os.path.dirname(HERE)
DUEL = os.path.join(CHOREO, "battle_mace_duel")
SHEET_DIR = os.path.join(DUEL, "storyboard")
RAW_DIR = "/mnt/project-files/choreography/renders/boards_battle_a"
COVERAGE = os.path.join(DUEL, "coverage.json")
MOVES = os.path.join(DUEL, "moves.json")
W, H = 640, 360
TITLE = "S6E22 sc10 The Mace Duel, B1-B3, storyboard v1 (Claude, previz greybox)"

# --------------------------------------------------------------------------
# Characters
# --------------------------------------------------------------------------
CHARS = {
    "bhima": dict(height=1.98, broad=1.30, cloth="#B5523B", armour="#4A3A26",
                  skin="#8A6A55", mace_len=1.50, mace="octagonal", mace_col="#5A5F66"),
    "duryodhana": dict(height=1.86, broad=1.12, cloth="#5E2A4A", armour="#B8862E",
                       skin="#8F6E58", mace_len=1.40, mace="round", mace_col="#3E3A38"),
}

# Poses in a local frame normalised to height 1: x forward, y left, z up.
# hands = grip centre, dir = unit-ish vector from grip to mace head,
# lean = forward torso tilt (deg), crouch = knee bend (0..0.15),
# step = front (left) foot forward, stance = half foot spread sideways.
POSES = {
    "GUARD":   dict(hands=(0.14, -0.08, 0.56), dir=(0.12, -0.25, 1.0), lean=6, crouch=0.07, step=0.12, stance=0.13),
    "WALK":    dict(hands=(0.06, -0.12, 0.62), dir=(-0.55, -0.35, 0.75), lean=4, crouch=0.02, step=0.22, stance=0.08),
    "CHARGE":  dict(hands=(0.24, -0.06, 0.60), dir=(0.55, -0.10, 0.85), lean=22, crouch=0.10, step=0.36, stance=0.10),
    "CLASH":   dict(hands=(0.34, -0.02, 0.70), dir=(0.85, 0.0, 0.55), lean=16, crouch=0.09, step=0.40, stance=0.11),
    "RECOIL":  dict(hands=(0.08, -0.12, 0.60), dir=(-0.25, -0.30, 1.0), lean=-12, crouch=0.06, step=-0.18, stance=0.14),
    "CIRCLE":  dict(hands=(0.14, -0.08, 0.56), dir=(0.12, -0.25, 1.0), lean=8, crouch=0.09, step=0.05, stance=0.20),
    "FEINT":   dict(hands=(0.30, -0.04, 0.50), dir=(0.95, 0.0, 0.25), lean=18, crouch=0.10, step=0.38, stance=0.11),
    "WARY":    dict(hands=(0.12, -0.04, 0.54), dir=(0.35, -0.15, 1.0), lean=-4, crouch=0.08, step=-0.05, stance=0.15),
    "WINDUP":  dict(hands=(-0.04, -0.14, 0.86), dir=(-0.55, -0.30, 0.75), lean=-6, crouch=0.08, step=0.20, stance=0.12),
    "HEADBLOW": dict(hands=(0.34, -0.02, 0.80), dir=(0.90, 0.0, 0.36), lean=14, crouch=0.08, step=0.42, stance=0.11),
    "UNMOVED": dict(hands=(0.12, -0.14, 0.50), dir=(0.45, -0.25, -0.85), lean=0, crouch=0.04, step=0.10, stance=0.15),
}

# --------------------------------------------------------------------------
# Panels: time, beat, positions, poses, default camera, caption, overlays
# cam = (location, look-at target, lens mm, move label)
# arrows: list of (kind, (x0,y0), (x1,y1)) in 0..1 image coords; kind move|cam
# --------------------------------------------------------------------------
PANELS = [
    dict(t=0.5, beat="B1", shot="E22-10-01", b=((-7.0, 0.4), "WALK"), d=((7.0, -0.4), "WALK"),
         cam=((0.0, -15.5, 2.2), (0.0, 1.0, 1.4), 24, "locked wide"),
         action="They enter from opposite sides of the ring, maces on shoulders.",
         arrows=[("move", (0.25, 0.70), (0.38, 0.70)), ("move", (0.75, 0.70), (0.62, 0.70))]),
    dict(t=6.5, beat="B1", shot="E22-10-01", b=((-2.6, 0.0), "CHARGE"), d=((2.6, 0.0), "CHARGE"),
         cam=((0.0, -7.5, 0.7), (0.0, 0.0, 1.2), 32, "whip pan into speed ramp"),
         action="Bull-like charge: Bhima drives in low; Duryodhana enters after the whip pan.",
         arrows=[("move", (0.22, 0.80), (0.40, 0.80)), ("move", (0.78, 0.80), (0.60, 0.80)),
                 ("cam", (0.10, 0.12), (0.40, 0.12))]),
    dict(t=9.0, beat="B1", shot="E22-10-01", b=((-1.35, 0.0), "CLASH"), d=((1.35, 0.0), "CLASH"),
         cam=((0.0, -6.0, 1.3), (0.0, 0.0, 1.5), 32, "speed ramp to 50% on impact"),
         action="IMPACT: maces meet at centre, thunderclap and sparks.", sparks=(0.0, 0.0, 1.95),
         arrows=[]),
    dict(t=11.5, beat="B1", shot="E22-10-01", b=((-2.4, 0.0), "RECOIL"), d=((2.4, 0.0), "RECOIL"),
         cam=((0.0, -8.0, 1.5), (0.0, 0.0, 1.2), 35, "ramp back to 100%"),
         action="Recoil: both thrown back a step, maces bounce high.",
         arrows=[("move", (0.40, 0.82), (0.25, 0.82)), ("move", (0.60, 0.82), (0.75, 0.82))]),
    dict(t=17.0, beat="B2", shot="E22-10-02", b=((-3.0, -1.5), "CIRCLE"), d=((3.0, 1.5), "CIRCLE"),
         cam=((0.0, -2.5, 15.0), (0.0, 0.0, 0.0), 28, "overhead orbit, slow CW"), mandalas=True,
         action="Overhead: Bhima left mandala (CCW), Duryodhana right (CW).",
         arrows=[("move", (0.31, 0.68), (0.41, 0.68)), ("move", (0.66, 0.32), (0.76, 0.32))]),
    dict(t=21.0, beat="B2", shot="E22-10-02", b=((-3.3, 1.4), "CIRCLE"), d=((2.6, -1.3), "CIRCLE"),
         cam=((0.6, -9.0, 0.5), (0.0, 0.0, 1.0), 35, "low orbit, track left"), mandalas=True,
         action="Circling: advancing, receding, each watching for a lapse.",
         arrows=[("move", (0.38, 0.34), (0.29, 0.38)), ("move", (0.66, 0.70), (0.57, 0.70))]),
    dict(t=25.5, beat="B2", shot="E22-10-02", b=((-1.9, 0.2), "WARY"), d=((1.4, -0.1), "FEINT"),
         cam=((-0.6, -6.6, 1.4), (0.0, 0.0, 1.2), 40, "push in"), mandalas=True,
         action="Duryodhana feints low; Bhima gives ground half a step.",
         arrows=[("move", (0.62, 0.62), (0.48, 0.66)), ("move", (0.32, 0.86), (0.22, 0.86)),
                 ("cam", (0.08, 0.10), (0.20, 0.20))]),
    dict(t=28.5, beat="B2", shot="E22-10-02", b=((-1.9, 0.0), "GUARD"), d=((2.3, 0.0), "GUARD"),
         cam=((0.0, -7.2, 1.55), (0.0, 0.0, 1.35), 50, "slow push, tension"),
         action="Over Bhima's shoulder: Duryodhana's eyes. Tension holds.",
         arrows=[("cam", (0.45, 0.08), (0.55, 0.08))]),
    dict(t=33.5, beat="B3", shot="E22-10-03", b=((-1.75, 0.0), "UNMOVED"), d=((1.6, 0.0), "WINDUP"),
         cam=((0.4, -6.8, 1.5), (0.3, 0.0, 1.4), 50, "locked medium"),
         action="Duryodhana's wind-up: the round mace rises high over his right shoulder.",
         arrows=[("move", (0.72, 0.40), (0.80, 0.12)), ("move", (0.70, 0.86), (0.55, 0.86))]),
    dict(t=38.0, beat="B3", shot="E22-10-03", b=((-1.75, 0.0), "UNMOVED"), d=((-0.25, 0.0), "HEADBLOW"), contact=True,
         cam=((0.3, -5.2, 1.6), (-0.1, 0.0, 1.45), 55, "locked; impact frames"), sparks="head",
         action="Blow to Bhima's head, sparks off the crown. No blood.",
         arrows=[("move", (0.95, 0.10), (0.70, 0.22))]),
    dict(t=40.5, beat="B3", shot="E22-10-03", b=((-1.75, 0.0), "UNMOVED"), d=((-0.1, 0.0), "WARY"), lens=135,
         cam=((0.3, -5.2, 1.6), (-1.75, 0.0, 1.8), 135, "SNAP ZOOM 50->135 mm at 40.0 s"),
         action="Bhima does not move an inch; eyes steady under the crown.",
         arrows=[("cam", (0.04, 0.08), (0.16, 0.22)), ("cam", (0.96, 0.08), (0.84, 0.22)),
                 ("cam", (0.04, 0.92), (0.16, 0.78)), ("cam", (0.96, 0.92), (0.84, 0.78))]),
    dict(t=45.0, cov_t=44.9, beat="B3", shot="E22-10-03", b=((-1.75, 0.0), "GUARD"), d=((1.75, 0.0), "GUARD"),
         cam=((0.0, -6.2, 1.4), (0.0, 0.0, 1.2), 35, "slow push in, ends locked on handoff"),
         action="Watchers wonder; both settle into GUARD at +/-1.75 m (handoff f1080).",
         arrows=[("move", (0.62, 0.80), (0.70, 0.80)), ("cam", (0.45, 0.10), (0.55, 0.10))]),
]


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb2lin(c):
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# --------------------------------------------------------------------------
# Optional inputs written by other workers
# --------------------------------------------------------------------------
def _num(d, *keys):
    for k in keys:
        if k in d and isinstance(d[k], (int, float)):
            return float(d[k])
    return None


def _vec(d, *keys):
    for k in keys:
        v = d.get(k)
        if isinstance(v, (list, tuple)) and len(v) >= 3 and all(isinstance(a, (int, float)) for a in v[:3]):
            return tuple(float(a) for a in v[:3])
        if isinstance(v, dict) and all(a in v for a in "xyz"):
            return (float(v["x"]), float(v["y"]), float(v["z"]))
    return None


def load_coverage():
    """Flatten coverage.json into a list of sub-shots with start/end times."""
    if not os.path.exists(COVERAGE):
        return []
    try:
        data = json.load(open(COVERAGE))
    except Exception as e:  # malformed or half-written
        print("coverage.json unreadable:", e)
        return []
    subs = []

    def walk(node):
        if isinstance(node, dict):
            t0 = _num(node, "t_in", "start", "start_s", "t0", "in", "from_s", "t_start")
            t1 = _num(node, "t_out", "end", "end_s", "t1", "out", "to_s", "t_end")
            sid = node.get("id") or node.get("sub_id") or node.get("subshot") or node.get("name")
            if t0 is not None and t1 is not None and sid:
                cam = node.get("camera") if isinstance(node.get("camera"), dict) else node
                subs.append(dict(
                    id=str(sid), t0=t0, t1=t1,
                    lens=_num(cam, "lens_mm", "lens", "focal_mm", "focal") or _num(node, "lens_mm", "lens"),
                    loc=_vec(cam, "location", "loc", "position", "pos", "cam_pos", "camera_pos"),
                    target=_vec(cam, "cam_target", "target", "look_at", "aim", "lookat"),
                    move=cam.get("move") or node.get("camera_move") or node.get("move"),
                ))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(data)
    return subs


def nearest_sub(subs, t):
    if not subs:
        return None
    inside = [s for s in subs if s["t0"] <= t < s["t1"]]  # cuts fall on t_out
    pool = inside or subs
    return min(pool, key=lambda s: (abs(0.5 * (s["t0"] + s["t1"]) - t), s["t1"] - s["t0"]))


def load_moves():
    """Return {char: [(t, x, y)]} from moves.json if it has usable keys."""
    if not os.path.exists(MOVES):
        return {}
    try:
        data = json.load(open(MOVES))
    except Exception as e:
        print("moves.json unreadable:", e)
        return {}
    out = {"bhima": [], "duryodhana": []}

    def walk(node, who=None):
        if isinstance(node, dict):
            name = str(node.get("char") or node.get("character") or node.get("who") or "").lower().lstrip("@")
            w = "bhima" if "bhima" in name else "duryodhana" if "duryo" in name else who
            t = _num(node, "t", "time", "time_s", "t_s")
            p = _vec(node, "pos", "position", "root", "loc", "location")
            if w and t is not None and p is not None:
                out[w].append((t, p[0], p[1]))
            for k, v in node.items():
                kl = str(k).lower()
                ww = "bhima" if "bhima" in kl else "duryodhana" if "duryo" in kl else w
                walk(v, ww)
        elif isinstance(node, list):
            for v in node:
                walk(v, who)

    walk(data)
    for k in out:
        out[k].sort()
    return {k: v for k, v in out.items() if v}


def pos_at(track, t):
    if not track:
        return None
    if t <= track[0][0]:
        return track[0][1:]
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return (a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))
    return track[-1][1:]


# --------------------------------------------------------------------------
# Scene building (bpy)
# --------------------------------------------------------------------------
def render_panels(only_missing=True):
    import bpy
    from mathutils import Vector, Matrix

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 8
    scn.cycles.use_denoising = False
    scn.cycles.max_bounces = 2
    scn.render.resolution_x, scn.render.resolution_y = W, H
    scn.render.resolution_percentage = 100
    scn.render.fps = 24
    scn.render.threads_mode = "FIXED"
    scn.render.threads = 2
    scn.view_settings.view_transform = "Standard"

    mats = {}

    def mat(name, hexcol, emit=0.0, rough=0.7, metal=0.0):
        key = (name, hexcol, emit)
        if key in mats:
            return mats[key]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        col = srgb2lin(hex2rgb(hexcol)) + (1.0,)
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit:
            bsdf.inputs["Emission Color"].default_value = col
            bsdf.inputs["Emission Strength"].default_value = emit
        mats[key] = m
        return m

    # World: dusk gradient (warm horizon to deep violet zenith)
    world = bpy.data.worlds.new("Dusk")
    scn.world = world
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, srgb2lin(hex2rgb("#E0874A")) + (1,)
    els[1].position, els[1].color = 0.35, srgb2lin(hex2rgb("#3B2A5C")) + (1,)
    mid = els.new(0.08)
    mid.color = srgb2lin(hex2rgb("#C0605A")) + (1,)
    bg.inputs["Strength"].default_value = 1.0

    # Low warm sun from camera-left, plus fill
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    sun.color = (1.0, 0.72, 0.5)
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(72), 0, math.radians(-60))
    scn.collection.objects.link(so)

    def link(o):
        if o.name not in scn.collection.objects:
            for c in o.users_collection:
                c.objects.unlink(o)
            scn.collection.objects.link(o)

    # Ground: sand ring disc + darker plain
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=9.0, depth=0.04, location=(0, 0, -0.02))
    ring = bpy.context.object
    ring.data.materials.append(mat("Sand", "#C9A877", rough=1.0))
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.05))
    bpy.context.object.data.materials.append(mat("Plain", "#6E5A40", rough=1.0))
    bpy.ops.mesh.primitive_torus_add(major_radius=9.0, minor_radius=0.06, location=(0, 0, 0.0))
    bpy.context.object.data.materials.append(mat("RingEdge", "#8C7350"))

    # Dust mandalas (shown in B2 panels only)
    mandalas = []
    for x in (-3.0, 3.0):  # mandala centres per coverage.json
        bpy.ops.mesh.primitive_torus_add(major_radius=1.5, minor_radius=0.025, location=(x, 0, 0.005))
        o = bpy.context.object
        o.scale.z = 0.3
        o.data.materials.append(mat("Dust", "#A88C60", rough=1.0))
        mandalas.append(o)

    # Watchers: stand-in silhouettes at the ring edge, far side (+Y)
    watchers = []
    for i, ang in enumerate(list(range(25, 160, 15)) + [236, 250, 264, 278, 292, 306]):
        a = math.radians(ang)
        r = 9.8
        x, y = r * math.cos(a), r * math.sin(a)
        hgt = 1.75 + 0.08 * ((i * 7) % 3)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.24, depth=hgt * 0.8, location=(x, y, hgt * 0.4))
        body = bpy.context.object
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.13, location=(x, y, hgt * 0.8 + 0.13))
        head = bpy.context.object
        for o in (body, head):
            o.data.materials.append(mat("Watcher", "#2A2230", rough=1.0))
            watchers.append(o)

    # ---------------------------------------------------------------- figures
    dyn = []  # per-panel objects to delete

    def capsule(p0, p1, r, m):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        if L < 1e-4:
            return
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=L, location=(p0 + p1) / 2)
        o = bpy.context.object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(m)
        dyn.append(o)
        for p in (p0, p1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=r, location=p)
            s = bpy.context.object
            s.data.materials.append(m)
            dyn.append(s)

    def box(center, size, rot, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=center)
        o = bpy.context.object
        o.scale = size
        o.rotation_euler = rot
        o.data.materials.append(m)
        dyn.append(o)
        return o

    def figure(who, root, facing_deg, pose_name):
        c = CHARS[who]
        P = POSES[pose_name]
        h = c["height"]
        bw = c["broad"]
        rot = Matrix.Rotation(math.radians(facing_deg), 4, "Z")
        R = Vector((root[0], root[1], 0.0))

        def W_(lx, ly, lz):  # local (scaled metres) -> world
            return R + rot @ Vector((lx, ly, lz))

        cloth = mat(who + "_cloth", c["cloth"])
        arm = mat(who + "_armour", c["armour"], rough=0.45, metal=0.6)
        skin = mat(who + "_skin", c["skin"])
        crouch = P["crouch"] * h
        lean = math.radians(P["lean"])
        hip_z = 0.52 * h - crouch
        pelvis = Vector((0.0, 0.0, hip_z))
        torso_len = 0.30 * h
        neck = pelvis + Vector((math.sin(lean) * torso_len, 0, math.cos(lean) * torso_len))
        sh_w = 0.135 * h * bw
        hip_w = 0.07 * h * bw
        # legs
        st = P["stance"] * h
        stp = P["step"] * h
        for side, fx in ((1, stp * 0.6), (-1, -stp * 0.4)):
            hip = pelvis + Vector((0, side * hip_w, 0))
            foot = Vector((fx, side * st, 0.06))
            knee = (hip + foot) / 2 + Vector((0.05 * h + crouch * 0.8, side * 0.02, 0))
            capsule(W_(*hip), W_(*knee), 0.075 * h * bw * 0.5 + 0.02, cloth)
            capsule(W_(*knee), W_(*foot), 0.05 * h * bw * 0.5 + 0.015, skin)
            box(W_(foot.x + 0.06, foot.y, 0.03), (0.24, 0.10, 0.06), (0, 0, math.radians(facing_deg)), arm)
        # dhoti / pelvis block and torso armour
        box(W_(*(pelvis + Vector((0, 0, 0.02)))), (0.20 * h * bw * 0.9, 0.30 * h * bw * 0.9, 0.16 * h),
            (0, -lean * 0.5, math.radians(facing_deg)), cloth)
        mid = (pelvis + neck) / 2 + Vector((0, 0, 0.03 * h))
        tb = box(W_(*mid), (0.16 * h * bw, 0.27 * h * bw, torso_len * 1.05), (0, lean, 0), arm)
        tb.rotation_mode = "XYZ"
        tb.rotation_euler = (rot @ Matrix.Rotation(lean, 4, "Y")).to_euler()
        head_c = neck + Vector((math.sin(lean) * 0.07 * h, 0, 0.075 * h))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.062 * h, location=W_(*head_c))
        hd = bpy.context.object
        hd.scale = (1.0, 0.9, 1.12)
        hd.data.materials.append(skin)
        dyn.append(hd)
        # crown band (armour colour) - blank face, no features
        bpy.ops.mesh.primitive_torus_add(major_radius=0.058 * h, minor_radius=0.012, location=W_(*(head_c + Vector((0, 0, 0.035 * h)))))
        cb = bpy.context.object
        cb.data.materials.append(arm)
        dyn.append(cb)
        # arms to the grip
        hand = Vector(P["hands"]) * h
        hand.z -= crouch * 0.6
        dvec = Vector(P["dir"]).normalized()
        for side, off in ((-1, -0.06), (1, 0.06)):
            shp = neck + Vector((0, side * sh_w, -0.03 * h))
            hp = hand + dvec * off * (1 if side < 0 else -1)
            elbow = (shp + hp) / 2 + Vector((-0.03 * h, side * 0.07 * h, -0.07 * h))
            capsule(W_(*shp), W_(*elbow), 0.045 * h * bw * 0.6, arm)
            capsule(W_(*elbow), W_(*hp), 0.036 * h * bw * 0.6, skin)
        # mace
        L = c["mace_len"]
        grip_w = W_(*hand)
        dw = (rot @ dvec.to_4d()).to_3d().normalized()
        butt = grip_w - dw * 0.30
        head_c_w = grip_w + dw * (L - 0.30 - 0.17)
        mm = mat(who + "_mace", c["mace_col"], rough=0.35, metal=0.9)
        capsule(butt, head_c_w, 0.022, mm)
        if c["mace"] == "octagonal":
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.13, depth=0.42, location=head_c_w)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.16, location=head_c_w)
            bpy.context.object.scale = (1, 1, 1.2)
        mh = bpy.context.object
        mh.rotation_euler = dw.to_track_quat("Z", "Y").to_euler()
        mh.data.materials.append(mm)
        dyn.append(mh)
        world_head = W_(*head_c)
        return dict(mace_head=head_c_w, head=world_head, height=h)

    def sparks(at, n=26, spread=0.55):
        import random
        rnd = random.Random(9)
        em = mat("Spark", "#FFD27A", emit=40.0)
        for _ in range(n):
            v = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 1))).normalized()
            p0 = Vector(at) + v * rnd.uniform(0.05, 0.15)
            p1 = Vector(at) + v * rnd.uniform(0.25, spread)
            bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.008, depth=(p1 - p0).length, location=(p0 + p1) / 2)
            o = bpy.context.object
            o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
            o.data.materials.append(em)
            dyn.append(o)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.035, location=at)
        o = bpy.context.object
        o.data.materials.append(mat("Flash", "#FFF3D0", emit=30.0))
        dyn.append(o)
        ld = bpy.data.lights.new("Flash", "POINT")
        ld.energy = 250
        ld.color = (1.0, 0.85, 0.55)
        lo = bpy.data.objects.new("FlashL", ld)
        lo.location = at
        scn.collection.objects.link(lo)
        dyn.append(lo)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.sensor_width = 36
    cam = bpy.data.objects.new("Cam", cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam

    # Re-check the other workers' files now that the scene exists
    subs = load_coverage()
    moves = load_moves()
    print("coverage sub-shots:", len(subs), "| moves tracks:", list(moves))

    os.makedirs(RAW_DIR, exist_ok=True)
    timings = []
    meta = []
    for i, p in enumerate(PANELS, 1):
        for o in dyn:
            bpy.data.objects.remove(o, do_unlink=True)
        dyn.clear()
        for o in mandalas:
            o.hide_render = not p.get("mandalas", False)
        loc, tgt, lens, move = p["cam"]
        shot = p["shot"]
        sub = nearest_sub(subs, p.get("cov_t", p["t"]))
        if sub:
            shot = sub["id"]
            if sub.get("lens"):
                lens = sub["lens"]
            if sub.get("loc") and sub["loc"][1] <= 0:  # keep cameras on the -Y side (180 line)
                loc = sub["loc"]
                if sub.get("target"):
                    tgt = sub["target"]
            if sub.get("move"):
                move = str(sub["move"])
            if p.get("lens"):  # zoomed state inside a sub-shot (e.g. after a snap zoom)
                lens = p["lens"]
        cam.location = loc
        dirv = Vector(tgt) - Vector(loc)
        if abs(dirv.normalized().z) > 0.98:  # straight-down overhead: up-vector +Y keeps +X frame-right
            cam.rotation_euler = (0.0, 0.0, 0.0)
        else:
            fwd = dirv.normalized()  # explicit look-at with world Z up (avoids track_quat flips)
            right = fwd.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(fwd)
            M = Matrix((right, up, -fwd)).transposed()
            cam.rotation_euler = M.to_euler()
        cam_d.lens = lens
        cam_d.clip_end = 200
        bpos, bpose = p["b"]
        dpos, dpose = p["d"]
        # moves.json root positions win when that fighter stays in this panel's frame;
        # contact panels keep the hand-placed blocking so the mace really connects.
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()

        def in_frame(xy):
            v = world_to_camera_view(scn, cam, Vector((xy[0], xy[1], 1.0)))
            return v.z > 0 and 0.03 < v.x < 0.97 and 0.0 < v.y < 1.0

        mb = pos_at(moves.get("bhima"), p["t"])
        md = pos_at(moves.get("duryodhana"), p["t"])
        src = []
        if mb and not p.get("contact") and in_frame(mb):
            bpos = mb
            src.append("B")
        if md and not p.get("contact") and in_frame(md):
            dpos = md
            src.append("D")
        print("panel %02d positions from moves.json: %s" % (i, ",".join(src) or "none"))
        # each faces the other (keeps the line on X)
        fb = math.degrees(math.atan2(dpos[1] - bpos[1], dpos[0] - bpos[0]))
        fd = math.degrees(math.atan2(bpos[1] - dpos[1], bpos[0] - dpos[0]))
        B = figure("bhima", bpos, fb, bpose)
        D = figure("duryodhana", dpos, fd, dpose)
        sp = p.get("sparks")
        if sp == "head":
            sparks(tuple(B["head"] + Vector((0.05, 0, 0.12))), n=22, spread=0.45)
        elif sp:
            mid = (B["mace_head"] + D["mace_head"]) / 2
            sparks(tuple(mid), n=34, spread=0.8)

        meta.append(dict(n=i, t=p["t"], beat=p["beat"], shot=shot, lens=lens, move=move,
                         action=p["action"], arrows=p["arrows"]))
        path = os.path.join(RAW_DIR, "panel_%02d.png" % i)
        if only_missing and os.path.exists(path):
            print("skip existing", path)
            continue
        scn.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        timings.append(dt)
        print("panel %02d rendered in %.1f s" % (i, dt), flush=True)
    json.dump(dict(panels=meta, render_s=timings), open(os.path.join(RAW_DIR, "panels_meta.json"), "w"), indent=1)
    return meta, timings


# --------------------------------------------------------------------------
# Pillow composition
# --------------------------------------------------------------------------
def font(size, bold=False):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def arrow(draw, p0, p1, col, width=5):
    x0, y0 = p0[0] * W, p0[1] * H
    x1, y1 = p1[0] * W, p1[1] * H
    draw.line((x0, y0, x1, y1), fill=col, width=width)
    a = math.atan2(y1 - y0, x1 - x0)
    s = 16
    pts = [(x1, y1), (x1 - s * math.cos(a - 0.45), y1 - s * math.sin(a - 0.45)),
           (x1 - s * math.cos(a + 0.45), y1 - s * math.sin(a + 0.45))]
    draw.polygon(pts, fill=col)


def compose(meta):
    from PIL import Image, ImageDraw
    os.makedirs(SHEET_DIR, exist_ok=True)
    capH = 64
    f1, f2, fb = font(13), font(12), font(14, True)
    caps = []
    for m in meta:
        raw = os.path.join(RAW_DIR, "panel_%02d.png" % m["n"])
        img = Image.open(raw).convert("RGB") if os.path.exists(raw) else Image.new("RGB", (W, H), (60, 60, 60))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for kind, a, b in m["arrows"]:
            if kind == "cam":
                arrow(d, a, b, (80, 200, 255, 235), 4)
            else:
                arrow(d, a, b, (255, 235, 90, 235), 6)
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        dimg = ImageDraw.Draw(img)
        dimg.rectangle((0, 0, 150, 22), fill=(0, 0, 0))
        dimg.text((6, 3), "%s  %.1fs  f%d" % (m["beat"], m["t"], round(m["t"] * 24)), font=fb, fill=(255, 255, 255))
        panel = Image.new("RGB", (W, H + capH), (245, 242, 235))
        panel.paste(img, (0, 0))
        dp = ImageDraw.Draw(panel)
        dp.text((8, H + 5), "P%02d   t=%.1f s   %s   %smm" % (m["n"], m["t"], m["shot"], int(round(m["lens"]))), font=fb, fill=(20, 20, 20))
        dp.text((8, H + 25), m["action"], font=f1, fill=(30, 30, 30))
        mv = m["move"] if len(m["move"]) <= 92 else m["move"][:89] + "..."
        dp.text((8, H + 44), "CAM: " + mv, font=f2, fill=(20, 90, 140))
        out = os.path.join(RAW_DIR, "cap_panel_%02d.png" % m["n"])
        panel.save(out)
        caps.append(panel)
    # sheets: 2 columns x 3 rows, 6 panels each
    pad, titleH = 14, 54
    pw, ph = W, H + capH
    sheets = []
    for s in range(0, len(caps), 6):
        group = caps[s:s + 6]
        sw = 2 * pw + 3 * pad
        sh = titleH + 3 * ph + 4 * pad
        sheet = Image.new("RGB", (sw, sh), (32, 30, 34))
        ds = ImageDraw.Draw(sheet)
        n = s // 6 + 1
        beats = sorted({m["beat"] for m in meta[s:s + 6]})
        ds.text((pad, 10), TITLE, font=font(20, True), fill=(240, 225, 200))
        ds.text((pad, 34), "Sheet %d/%d  |  beats %s  |  Bhima screen-left, Duryodhana screen-right (180-degree line on X)  |  greybox proxies, no gore"
                % (n, (len(caps) + 5) // 6, ", ".join(beats)), font=font(12), fill=(190, 185, 175))
        ds.text((sw - 330, 12), "arrows: yellow = action, blue = camera", font=font(13), fill=(240, 225, 120))
        for k, pimg in enumerate(group):
            r, c = divmod(k, 2)
            sheet.paste(pimg, (pad + c * (pw + pad), titleH + pad + r * (ph + pad)))
        path = os.path.join(SHEET_DIR, "sheet_B1-B3_%d.jpg" % n)
        q = 85
        while True:
            sheet.save(path, "JPEG", quality=q, optimize=True)
            if os.path.getsize(path) <= 400 * 1024 or q <= 30:
                break
            q -= 7
        if os.path.getsize(path) > 400 * 1024:
            sheet = sheet.resize((sw * 3 // 4, sh * 3 // 4), Image.LANCZOS)
            sheet.save(path, "JPEG", quality=75, optimize=True)
        print("sheet", path, os.path.getsize(path) // 1024, "KB q", q)
        sheets.append(path)
    return sheets


if __name__ == "__main__":
    args = sys.argv[1:]
    t0 = time.time()
    if "--compose" in args:
        meta = json.load(open(os.path.join(RAW_DIR, "panels_meta.json")))["panels"]
        timings = []
    else:
        meta, timings = render_panels(only_missing="--rerender" not in args)
    sheets = compose(meta)
    if timings:
        print("render: %d panels, mean %.1f s, max %.1f s" % (len(timings), sum(timings) / len(timings), max(timings)))
    print("total %.1f s; sheets: %s" % (time.time() - t0, ", ".join(sheets)))
