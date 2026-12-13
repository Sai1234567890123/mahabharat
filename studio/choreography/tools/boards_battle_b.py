"""Storyboard boards for S6E22 sc10 "The Mace Duel", beats B4-B6 (45-90 s).

One script: builds a stylised greybox duel ground in bpy (Blender 5.3 module),
poses two proxy mannequins per panel, renders key stills with Cycles CPU
(640x360, 8 samples), then composes captioned 2x3 contact sheets with Pillow.

Run:  python3 boards_battle_b.py            (render + compose)
      python3 boards_battle_b.py --compose  (compose only, from existing renders)

Previz greybox only: blank faces, no blood, no wounds. Canon beats from
B09-shalya.txt 7564-7721 (Ganguli). Bhima stays screen-left (180-degree line
along world X, cameras on the -Y side) unless coverage.json says otherwise.
"""
import json
import math
import os
import random
import sys
import time

REPO = "/home/claude/mahabharat"
DUEL = os.path.join(REPO, "studio/choreography/battle_mace_duel")
RAW = "/mnt/project-files/choreography/renders/boards_battle_b"
SHEET_DIR = os.path.join(DUEL, "storyboard")
FPS = 24
RES = (640, 360)

# ---------------------------------------------------------------- panels
# Positions in metres (x, y); yaw 0 = facing +X. Bhima keeps x < Duryodhana x.
# Hands are local (x fwd, y left, z up, metres from ground). Mace dir is local.
GUARD = dict(crouch=0.12, lean=8, hands={"R": (0.22, -0.12, 1.25), "L": (0.25, 0.02, 1.05)},
             mace=("R", (-0.35, -0.25, 0.9)))

PANELS = [
    # ---- B4 45-60 s (E22-10-04)
    dict(id="B4-1", cam_ovr=dict(loc=(0.0, -8.5, 1.5), look=(0.1, 0, 1.3), lens=35), t=50.0, beat="B4", shot="E22-10-04",
         action="Bhima hurls his mace from the sling at Duryodhana",
         cam="tracking wide, 35mm, slow push left-to-right",
         bhima=dict(mace=None, pos=(-2.0, 0.0), yaw=0, crouch=0.10, lean=22,
                    feet=((0.45, 0.18, 0), (-0.45, -0.22, 0)),
                    hands={"R": (0.65, -0.15, 1.45), "L": (0.25, 0.30, 1.0)}),
         duryo=dict(pos=(2.2, 0.0), yaw=180, **GUARD),
         mace_free={"bhima": ((0.2, 0.0, 1.7), (1.0, 0.0, 0.15))},
         arrows=[((-0.9, 0, 1.6), (1.4, 0, 1.6), "mace flight")]),
    dict(id="B4-2", t=51.0, beat="B4", shot="E22-10-04",
         action="Kausika move: Duryodhana leaps sideways, the mace flies past",
         cam="tracking wide, 35mm, whip-follow on the mace",
         bhima=dict(mace=None, pos=(-2.0, 0.0), yaw=0, crouch=0.08, lean=15,
                    feet=((0.45, 0.18, 0), (-0.45, -0.22, 0)),
                    hands={"R": (0.5, -0.2, 1.2), "L": (0.3, 0.3, 1.0)}),
         duryo=dict(pos=(2.1, -1.3), yaw=200, crouch=0.05, lean=5, side=-15, lift=0.55,
                    feet=((0.1, 0.25, 0.25), (-0.1, -0.25, 0.0)),
                    hands={"R": (0.2, -0.3, 1.35), "L": (0.1, 0.2, 1.2)},
                    mace=("R", (-0.2, -0.6, 0.75))),
         mace_free={"bhima": ((2.6, 0.2, 1.4), (1.0, 0.1, -0.1))},
         arrows=[((2.1, 0.2, 0.9), (2.1, -1.3, 0.9), "jump aside"),
                 ((1.6, 0.2, 1.5), (3.6, 0.3, 1.3), "")]),
    dict(id="B4-3", t=53.5, beat="B4", shot="E22-10-04",
         action="Duryodhana closes and strikes Bhima's chest (impact, no wound)",
         cam="low medium two-shot, 35mm, hold on impact",
         bhima=dict(mace=None, pos=(-1.4, 0.0), yaw=0, crouch=0.08, lean=-10,
                    feet=((0.3, 0.2, 0), (-0.35, -0.2, 0)),
                    hands={"R": (0.25, -0.45, 1.05), "L": (0.25, 0.45, 1.05)}),
         duryo=dict(pos=(-0.1, 0.1), yaw=180, crouch=0.15, lean=20,
                    feet=((0.45, -0.2, 0), (-0.4, 0.2, 0)),
                    hands={"R": (0.6, 0.15, 1.3), "L": (0.45, 0.05, 1.25)},
                    mace=("R", (0.75, 0.1, 0.15))),
         mace_free={"bhima": ((5.2, 0.6, 0.12), (0.2, 1.0, 0.0))},
         impact=(-1.25, 0.0, 1.45),
         arrows=[((0.2, -0.8, 1.4), (-1.0, -0.3, 1.4), "chest strike")]),
    dict(id="B4-4", cam_ovr=dict(loc=(-0.2, -7.0, 1.5), look=(-0.2, 0, 1.2), lens=35), t=56.0, beat="B4", shot="E22-10-04",
         action="Bhima stands stupefied; Duryodhana steps back to guard",
         cam="tracking wide eases to a hold, 35mm",
         bhima=dict(mace=None, pos=(-1.6, 0.0), yaw=0, crouch=0.0, lean=-4, side=4,
                    feet=((0.1, 0.2, 0), (-0.1, -0.2, 0)),
                    hands={"R": (0.05, -0.38, 0.85), "L": (0.05, 0.38, 0.85)}, head=-10),
         duryo=dict(pos=(1.3, 0.0), yaw=180, **GUARD),
         mace_free={"bhima": ((5.2, 0.6, 0.12), (0.2, 1.0, 0.0))},
         arrows=[((0.4, 0, 0.4), (1.2, 0, 0.4), "steps back")]),
    # ---- B5 60-75 s (E22-10-05)
    dict(id="B5-1", t=63.0, beat="B5", shot="E22-10-05",
         action="Bhima, mace regained, strikes Duryodhana's flank",
         cam="medium wide, 40mm, low angle",
         bhima=dict(pos=(-1.0, 0.0), yaw=0, crouch=0.15, lean=18,
                    feet=((0.5, 0.2, 0), (-0.4, -0.2, 0)),
                    hands={"R": (0.65, 0.35, 1.05), "L": (0.5, 0.25, 1.0)},
                    mace=("R", (0.6, 0.75, 0.05))),
         duryo=dict(pos=(0.6, 0.0), yaw=180, crouch=0.05, lean=-5, side=12,
                    feet=((0.2, 0.2, 0), (-0.3, -0.25, 0)),
                    hands={"R": (0.3, -0.2, 1.35), "L": (0.2, 0.1, 1.15)},
                    mace=("R", (-0.4, -0.4, 0.8))),
         impact=(0.55, -0.25, 1.05),
         arrows=[((-0.6, -0.9, 1.1), (0.3, -0.5, 1.05), "flank strike")]),
    dict(id="B5-2", cam_ovr=dict(loc=(0.2, -5.5, 0.4), look=(-0.2, 0, 1.0), lens=35), t=65.0, beat="B5", shot="E22-10-05",
         action="Duryodhana drops to his knees, mace grounded",
         cam="medium wide, 40mm, low angle, slight tilt down",
         bhima=dict(pos=(-1.2, 0.0), yaw=0, crouch=0.1, lean=6, **{"hands": GUARD["hands"], "mace": GUARD["mace"]}),
         duryo=dict(pos=(0.7, 0.0), yaw=180, kneel=True, lean=25,
                    hands={"R": (0.45, -0.25, 0.55), "L": (0.35, 0.15, 0.7)},
                    mace=("R", (0.3, -0.1, -0.95)), head=15),
         arrows=[]),
    dict(id="B5-3", cam_ovr=dict(loc=(-0.3, -5.5, 0.5), look=(-0.3, 0, 1.5), lens=35), t=68.0, beat="B5", shot="E22-10-05",
         action="Duryodhana rises and strikes Bhima's forehead",
         cam="medium wide, 40mm, low angle, push in",
         bhima=dict(pos=(-1.0, 0.0), yaw=0, crouch=0.05, lean=-14,
                    feet=((0.25, 0.2, 0), (-0.35, -0.2, 0)),
                    hands={"R": (0.15, -0.3, 1.0), "L": (0.2, 0.2, 1.0)},
                    mace=("R", (-0.3, -0.3, -0.9)), head=-20),
         duryo=dict(pos=(0.35, 0.0), yaw=180, crouch=0.1, lean=22,
                    feet=((0.45, -0.2, 0), (-0.4, 0.2, 0)),
                    hands={"R": (0.6, 0.0, 1.75), "L": (0.5, 0.05, 1.65)},
                    mace=("R", (0.8, 0.0, 0.2))),
         impact=(-0.9, 0.0, 1.92),
         arrows=[((0.6, -0.5, 2.6), (-0.6, -0.3, 2.05), "overhead to forehead")]),
    dict(id="B5-4", cam_ovr=dict(loc=(0.3, -7.5, 0.6), look=(0.4, 0, 1.1), lens=35), t=71.5, beat="B5", shot="E22-10-05", focus=0.6, max_lens=35,
         action="Bhima strikes again: Duryodhana falls like an uprooted sala tree",
         cam="medium wide, 40mm, low angle, tilt with the fall",
         bhima=dict(pos=(-0.9, 0.0), yaw=0, crouch=0.15, lean=25,
                    feet=((0.5, 0.2, 0), (-0.4, -0.2, 0)),
                    hands={"R": (0.75, -0.1, 0.95), "L": (0.6, -0.05, 0.95)},
                    mace=("R", (0.75, -0.1, -0.2))),
         duryo=dict(pos=(0.7, 0.0), yaw=180, crouch=0.0, lean=-5,
                    feet=((0.1, 0.18, 0), (-0.1, -0.18, 0)),
                    hands={"R": (0.0, -0.55, 1.3), "L": (0.0, 0.55, 1.3)},
                    mace=None, tilt=-55),
         mace_free={"duryo": ((1.9, 0.6, 1.6), (0.5, 0.4, 0.7))},
         arrows=[((0.8, -0.3, 2.0), (2.2, -0.3, 0.9), "falls rigid, like a tree")]),
    dict(id="B5-5", t=74.0, beat="B5", shot="E22-10-05",
         action="Duryodhana rises like an elephant from a lake",
         cam="low angle, 40mm, slow tilt up with him",
         bhima=dict(pos=(-1.4, 0.0), yaw=0, **GUARD),
         duryo=dict(pos=(1.3, 0.0), yaw=180, crouch=0.35, lean=35,
                    feet=((0.4, 0.2, 0), (-0.35, -0.2, 0)),
                    hands={"R": (0.4, -0.2, 0.75), "L": (0.35, 0.2, 0.85)},
                    mace=("R", (0.2, -0.2, -0.9)), head=-15),
         arrows=[((2.0, -0.4, 0.6), (2.0, -0.4, 1.9), "rises")]),
    # ---- B6 75-90 s (E22-10-06)
    dict(id="B6-1", t=78.0, beat="B6", shot="E22-10-06", focus=-0.9,
         action="Duryodhana knocks Bhima down; Bhima's coat of mail breaks",
         cam="locked wide, 35mm, symmetrical",
         bhima=dict(pos=(-1.6, 0.0), yaw=0, crouch=0.0, lean=0,
                    feet=((0.15, 0.2, 0), (-0.1, -0.2, 0)),
                    hands={"R": (-0.2, -0.6, 1.2), "L": (-0.1, 0.6, 1.3)},
                    mace=None, tilt=-70),
         duryo=dict(pos=(-0.2, 0.0), yaw=180, crouch=0.15, lean=25,
                    feet=((0.45, -0.2, 0), (-0.4, 0.2, 0)),
                    hands={"R": (0.6, 0.15, 1.0), "L": (0.5, 0.05, 1.0)},
                    mace=("R", (0.7, 0.2, -0.3))),
         mace_free={"bhima": ((-3.6, 0.8, 0.12), (1.0, 0.3, 0.0))},
         plates=(-2.0, 0.0, 1.0),
         arrows=[((-1.0, -0.4, 1.5), (-2.6, -0.4, 0.6), "knocked down")]),
    dict(id="B6-2", t=81.0, beat="B6", shot="E22-10-06",
         action="Duryodhana roars, mace raised; flowers fall, Apsaras cry out",
         cam="locked wide, 35mm, symmetrical; petals drift through frame",
         bhima=dict(pos=(-2.6, 0.0), yaw=0, lying=True,
                    hands={"R": (0.0, -0.6, 0.15), "L": (0.2, 0.5, 0.15)}, mace=None),
         duryo=dict(pos=(0.6, 0.0), yaw=200, crouch=0.05, lean=-12,
                    feet=((0.25, 0.25, 0), (-0.25, -0.25, 0)),
                    hands={"R": (0.1, -0.25, 2.25), "L": (0.05, 0.35, 2.0)},
                    mace=("R", (0.1, 0.0, 1.0)), head=-25),
         mace_free={"bhima": ((-3.6, 0.8, 0.12), (1.0, 0.3, 0.0))},
         petals=True, debris=(-2.3, 0.0),
         arrows=[((0.6, 0, 4.2), (0.6, 0, 2.9), "flowers from the sky")]),
    dict(id="B6-3", cam_ovr=dict(loc=(-0.5, -7.5, 0.8), look=(-0.5, 0, 1.0), lens=35), t=88.0, beat="B6", shot="E22-10-06", max_lens=40,
         action="Bhima wipes his face (no blood) and rises",
         cam="locked wide, 35mm, symmetrical",
         bhima=dict(pos=(-2.2, 0.0), yaw=0, kneel=True, lean=10, half_kneel=True,
                    hands={"R": (0.25, -0.05, 1.45), "L": (0.35, 0.3, 0.75)}, mace=None, head=10),
         duryo=dict(pos=(1.4, 0.0), yaw=180, **GUARD),
         mace_free={"bhima": ((-3.6, 0.8, 0.12), (1.0, 0.3, 0.0))},
         petals=True, debris=(-2.3, 0.0),
         arrows=[((-2.9, -0.5, 0.8), (-2.9, -0.5, 1.9), "rises")]),
]

# Fallback cameras: all on the -Y side (Bhima at -X is screen-left).
FALLBACK_CAMS = {
    "E22-10-04": dict(loc=(0.4, -9.5, 2.0), look=(0.3, 0.0, 1.0), lens=35),
    "E22-10-05": dict(loc=(-0.1, -6.2, 0.55), look=(-0.1, 0.0, 1.25), lens=40),
    "E22-10-06": dict(loc=(-0.4, -10.5, 2.6), look=(-0.4, 0.0, 1.1), lens=35),
}
PANEL_CAM_TWEAK = {"B4-3": dict(loc=(-0.6, -5.2, 0.7), look=(-0.7, 0, 1.3), lens=35)}


def hexcol(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, 1.0)


# ---------------------------------------------------------------- coverage
def load_coverage():
    """Return list of (sub_id, t0, t1, cam dict or None) from coverage.json if any."""
    path = os.path.join(DUEL, "coverage.json")
    if not os.path.exists(path):
        return []
    try:
        data = json.load(open(path))
    except Exception:
        return []
    out = []

    def num(d, *keys):
        for k in keys:
            if k in d and isinstance(d[k], (int, float)):
                return float(d[k])
        return None

    def vec(d, *keys):
        for k in keys:
            v = d.get(k)
            if isinstance(v, (list, tuple)) and len(v) == 3 and all(isinstance(a, (int, float)) for a in v):
                return tuple(float(a) for a in v)
            if isinstance(v, dict):
                if all(a in v for a in "xyz"):
                    return (float(v["x"]), float(v["y"]), float(v["z"]))
        return None

    def walk(o):
        if isinstance(o, dict):
            sid = o.get("id") or o.get("sub_id") or o.get("subshot")
            t0 = num(o, "t_in", "t0", "start", "start_s", "t_start", "in")
            t1 = num(o, "t_out", "t1", "end", "end_s", "t_end", "out")
            if isinstance(sid, str) and t0 is not None and t1 is not None:
                camd = o.get("camera") if isinstance(o.get("camera"), dict) else o
                loc = vec(camd, "cam_pos", "loc", "location", "pos", "position")
                look = vec(camd, "cam_target", "look", "look_at", "target", "aim")
                lens = num(camd, "lens", "lens_mm", "focal_mm")
                cam = dict(loc=loc, look=look or (0, 0, 1.1), lens=lens or 35) if loc else None
                move = o.get("move") or o.get("camera_move") or (camd.get("move") if isinstance(camd, dict) else None)
                out.append((sid, t0, t1, cam, move if isinstance(move, str) else None))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(data)
    return out


def pick_cam(p, cov):
    best = None
    for sid, t0, t1, cam, move in cov:
        if t0 <= p["t"] <= t1:
            d = 0
        else:
            d = min(abs(p["t"] - t0), abs(p["t"] - t1))
        if best is None or d < best[0]:
            best = (d, sid, cam, move)
    if best and best[0] <= 3.0:
        cam = best[2]
        # keep the 180-degree line: camera must sit on the -Y side
        if cam and cam["loc"][1] > 0:
            cam = None
        return best[1], cam or PANEL_CAM_TWEAK.get(p["id"]) or FALLBACK_CAMS[p["shot"]], best[3]
    return p["shot"], PANEL_CAM_TWEAK.get(p["id"]) or FALLBACK_CAMS[p["shot"]], None


# ---------------------------------------------------------------- bpy scene
def build_and_render(only=None):
    import bpy
    import bmesh
    from mathutils import Matrix, Vector
    from bpy_extras.object_utils import world_to_camera_view

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2
    sc.render.fps = FPS

    mats = {}

    def mat(name, hexc, rough=0.7, metal=0.0, emit=0.0):
        if name in mats:
            return mats[name]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = hexcol(hexc)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = hexcol(hexc)
            b.inputs["Emission Strength"].default_value = emit
        mats[name] = m
        return m

    # world: dusk gradient (horizon amber -> zenith indigo)
    w = bpy.data.worlds.new("dusk")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    outn = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], outn.inputs[0])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, hexcol("#E8A060")
    els[1].position, els[1].color = 0.45, hexcol("#2B2F5C")
    e = els.new(0.12)
    e.color = hexcol("#B86A6A")
    bg.inputs["Strength"].default_value = 1.0

    sun = bpy.data.lights.new("dusk_sun", "SUN")
    sun.energy = 3.0
    sun.color = (1.0, 0.72, 0.48)
    so = bpy.data.objects.new("dusk_sun", sun)
    so.rotation_euler = (math.radians(72), 0, math.radians(-115))
    sc.collection.objects.link(so)

    # primitive mesh templates
    tmpl = {}

    def template(kind):
        if kind in tmpl:
            return tmpl[kind]
        me = bpy.data.meshes.new("t_" + kind)
        bm = bmesh.new()
        if kind == "cube":
            bmesh.ops.create_cube(bm, size=1.0)
        elif kind == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.5, radius2=0.5, depth=1.0)
        elif kind == "cyl8":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.5, radius2=0.5, depth=1.0)
        elif kind == "cone":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.5, radius2=0.15, depth=1.0)
        elif kind == "sphere":
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.5)
        elif kind == "fluted":
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.5)
            for v in bm.verts:  # 8 flutes
                a = math.atan2(v.co.y, v.co.x)
                k = 1.0 + 0.10 * math.cos(8 * a)
                v.co.x *= k
                v.co.y *= k
        elif kind == "plane":
            bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        elif kind == "disk":
            bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0)
        elif kind == "torus":
            segs, r1, r2 = 96, 1.0, 0.012
            ring = []
            for i in range(segs):
                a = 2 * math.pi * i / segs
                row = []
                for j in range(6):
                    b = 2 * math.pi * j / 6
                    rr = r1 + r2 * math.cos(b)
                    row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), r2 * math.sin(b))))
                ring.append(row)
            for i in range(segs):
                for j in range(6):
                    bm.faces.new((ring[i][j], ring[(i + 1) % segs][j], ring[(i + 1) % segs][(j + 1) % 6], ring[i][(j + 1) % 6]))
        bm.to_mesh(me)
        bm.free()
        tmpl[kind] = me
        return me

    meshcache = {}

    def mesh_for(kind, m):
        key = (kind, m.name)
        if key not in meshcache:
            me = template(kind).copy()
            me.materials.append(m)
            meshcache[key] = me
        return meshcache[key]

    static_col = bpy.data.collections.new("static")
    sc.collection.children.link(static_col)
    dyn_col = bpy.data.collections.new("dyn")
    sc.collection.children.link(dyn_col)

    def put(kind, M, m, col=None):
        ob = bpy.data.objects.new(kind, mesh_for(kind, m))
        ob.matrix_world = M
        (col or dyn_col).objects.link(ob)
        return ob

    def basis_between(a, b, fwd_hint):
        a, b = Vector(a), Vector(b)
        z = (b - a)
        L = z.length or 1e-4
        z = z / L
        f = Vector(fwd_hint)
        x = (f - z * f.dot(z))
        if x.length < 1e-4:
            x = z.orthogonal()
        x.normalize()
        y = z.cross(x)
        R = Matrix((x, y, z)).transposed()
        return R, (a + b) / 2, L

    def seg(kind, a, b, rx, ry, m, fwd=(1, 0, 0)):
        R, mid, L = basis_between(a, b, fwd)
        M = Matrix.Translation(mid) @ R.to_4x4() @ Matrix.Diagonal((rx, ry, L, 1))
        return put(kind, M, m)

    def blob(kind, c, sx, sy, sz, m, R=None):
        R4 = (R.to_4x4() if R is not None else Matrix.Identity(4))
        return put(kind, Matrix.Translation(Vector(c)) @ R4 @ Matrix.Diagonal((sx, sy, sz, 1)), m)

    # static set
    sand = mat("sand", "#C9AC7C", 0.95)
    ringm = mat("ring_line", "#8A6A44", 0.9)
    put("disk", Matrix.Diagonal((40, 40, 1, 1)), sand, static_col)
    put("torus", Matrix.Translation((0, 0, 0.01)) @ Matrix.Diagonal((9, 9, 1, 1)), ringm, static_col)
    watch_m = [mat("watch_a", "#3E3A40"), mat("watch_b", "#4A4038"), mat("watch_c", "#2F3440")]
    rnd = random.Random(7)
    for i, ang in enumerate([35, 52, 64, 78, 90, 101, 113, 128, 146, 160, 18, 2]):
        a = math.radians(ang)
        r = 9.6 + rnd.uniform(-0.2, 0.4)
        x, y = r * math.cos(a), r * math.sin(a)
        h = rnd.uniform(1.65, 1.85)
        m = watch_m[i % 3]
        put("cyl", Matrix.Translation((x, y, h * 0.42)) @ Matrix.Diagonal((0.42, 0.32, h * 0.84, 1)), m, static_col)
        put("sphere", Matrix.Translation((x, y, h * 0.92)) @ Matrix.Diagonal((0.22, 0.22, 0.26, 1)), m, static_col)

    # character palettes
    skin = mat("skin_grey", "#9C8676", 0.8)
    CH = {
        "bhima": dict(H=1.98, broad=1.32, cloth=mat("bhima_cloth", "#B5523B"),
                      armour=mat("bhima_bronze", "#6E4A2A", 0.45, 0.6),
                      mace_m=mat("bhima_steel", "#3A3A3C", 0.35, 0.8), mace_head="cyl8", mace_len=1.50,
                      crown="low"),
        "duryo": dict(H=1.86, broad=1.12, cloth=mat("duryo_wine", "#5E2A4A"),
                      armour=mat("duryo_redgold", "#B8642E", 0.35, 0.8),
                      mace_m=mat("duryo_iron", "#4A4440", 0.4, 0.7), mace_head="fluted", mace_len=1.40,
                      crown="tall"),
    }
    gold = mat("gold_edge", "#B08A3A", 0.35, 0.8)

    def ik(A, T, l1, l2, pole):
        A, T, pole = Vector(A), Vector(T), Vector(pole)
        d = T - A
        dl = min(d.length, (l1 + l2) * 0.999)
        dl = max(dl, abs(l1 - l2) + 1e-3)
        dn = d.normalized()
        T = A + dn * dl
        a = (l1 * l1 - l2 * l2 + dl * dl) / (2 * dl)
        h = math.sqrt(max(l1 * l1 - a * a, 0))
        p = pole - dn * pole.dot(dn)
        if p.length < 1e-5:
            p = dn.orthogonal()
        p.normalize()
        return A + dn * a + p * h, T

    def mace_geo(c, grip, dirv):
        dirv = Vector(dirv).normalized()
        L = c["mace_len"]
        g = Vector(grip)
        butt = g - dirv * 0.18
        headc = g + dirv * (L - 0.18 - 0.14)
        seg("cyl", butt, headc, 0.045, 0.045, c["mace_m"])
        R, _, _ = basis_between(headc - dirv * 0.2, headc + dirv * 0.2, (0, 0, 1))
        if c["mace_head"] == "cyl8":
            put("cyl8", Matrix.Translation(headc) @ R.to_4x4() @ Matrix.Diagonal((0.26, 0.26, 0.40, 1)), c["mace_m"])
            for s in (-0.12, 0.12):
                put("cyl8", Matrix.Translation(headc + dirv * s) @ R.to_4x4() @ Matrix.Diagonal((0.275, 0.275, 0.03, 1)), gold)
        else:
            put("fluted", Matrix.Translation(headc) @ R.to_4x4() @ Matrix.Diagonal((0.30, 0.30, 0.32, 1)), c["mace_m"])
        return headc

    def figure(who, p, mace_free=None):
        c = CH[who]
        s = c["H"] / 1.8
        bw = c["broad"]
        yaw = math.radians(p.get("yaw", 0))
        Ry = Matrix.Rotation(yaw, 3, "Z")
        root = Vector((*p["pos"], 0.0))
        lift = p.get("lift", 0.0)

        def W(v):  # local -> world (before tilt)
            return root + Ry @ Vector(v)

        hip_z = 0.95 * s - p.get("crouch", 0.0) + lift
        feet = p.get("feet", ((0.12, 0.2, 0), (-0.12, -0.2, 0)))
        if p.get("kneel"):
            hip_z = 0.62 * s
            if p.get("half_kneel"):
                feet = ((0.45 * s, 0.2, 0.0), (-0.45 * s, -0.2, 0.0))
            else:
                feet = ((-0.42 * s, 0.17, 0.04), (-0.42 * s, -0.17, 0.04))
        if p.get("lying"):
            hip_z = 0.15
        hip = Vector((0, 0, hip_z))
        lean = math.radians(p.get("lean", 0))
        side = math.radians(p.get("side", 0))
        Rt = Matrix.Rotation(side, 3, "X") @ Matrix.Rotation(lean, 3, "Y")
        if p.get("lying"):
            Rt = Matrix.Rotation(math.radians(-88), 3, "Y")
        tl = 0.58 * s
        chest = hip + Rt @ Vector((0, 0, tl))
        sw = 0.21 * s * bw
        shL = hip + Rt @ Vector((0, sw, tl - 0.06 * s))
        shR = hip + Rt @ Vector((0, -sw, tl - 0.06 * s))
        Rh = Rt @ Matrix.Rotation(math.radians(p.get("head", 0)), 3, "Y")
        neck = chest + Rt @ Vector((0, 0, 0.06 * s))
        head = neck + Rh @ Vector((0, 0, 0.14 * s))
        hipL = hip + Vector((0, 0.11 * s * bw, -0.03))
        hipR = hip + Vector((0, -0.11 * s * bw, -0.03))
        th, sh = 0.46 * s, 0.46 * s
        ua, fa = 0.31 * s, 0.28 * s

        if p.get("lying"):
            feetW = [Vector((hip.x + 0.95 * s, f, 0.1)) for f in (0.22, -0.22)]
        else:
            feetW = [Vector((f[0], f[1], f[2] + lift)) for f in feet]
        pts = {}
        for side_k, hj, ft in (("L", hipL, feetW[0]), ("R", hipR, feetW[1])):
            pole = Vector((1, 0, 0.2)) if not p.get("lying") else Vector((0, 0, 1))
            knee, ankle = ik(hj, ft, th, sh, pole)
            pts["hip" + side_k], pts["knee" + side_k], pts["ankle" + side_k] = hj, knee, ankle
        hands = p.get("hands", {})
        for side_k, shj, sgn in (("L", shL, 1), ("R", shR, -1)):
            tgt = Vector(hands.get(side_k, (0.0, sgn * 0.35, 0.85 * s)))
            elbow, wrist = ik(shj, tgt, ua, fa, Vector((-0.6, sgn * 0.8, -0.6)))
            pts["sh" + side_k], pts["el" + side_k], pts["wr" + side_k] = shj, elbow, wrist
        pts.update(hip=hip, chest=chest, neck=neck, head=head)

        tilt = p.get("tilt", 0)
        if tilt:
            piv = Vector((0, 0, 0))
            Rtilt = Matrix.Rotation(math.radians(tilt), 3, "Y")
            pts = {k: piv + Rtilt @ (v - piv) for k, v in pts.items()}
        P = {k: W(v) for k, v in pts.items()}
        fwd = Ry @ Vector((1, 0, 0))
        up_t = (P["chest"] - P["hip"]).normalized()

        # pelvis + dhoti (cloth), torso, cuirass
        seg("cyl", P["hip"] - up_t * 0.14 * s, P["hip"] + up_t * 0.12 * s, 0.36 * s * bw, 0.30 * s * bw, c["cloth"], fwd)
        seg("cyl", P["hip"] + up_t * 0.08 * s, P["chest"], 0.36 * s * bw, 0.27 * s * bw, skin, fwd)
        seg("cyl", P["hip"] + up_t * 0.22 * s, P["chest"] - up_t * 0.02, 0.40 * s * bw, 0.30 * s * bw,
            c["armour"], fwd)
        seg("cyl", P["shL"], P["shR"], 0.15 * s, 0.15 * s, c["armour"], up_t)
        seg("cyl", P["neck"] - up_t * 0.05, P["neck"] + up_t * 0.04, 0.12 * s, 0.12 * s, skin, fwd)
        Rh_w = basis_between(P["neck"], P["head"], fwd)[0]
        blob("sphere", P["head"], 0.20 * s, 0.19 * s, 0.25 * s, skin, Rh_w)
        top = P["head"] + (P["head"] - P["neck"]).normalized() * 0.11 * s
        if c["crown"] == "low":
            seg("cyl", top - up_t * 0.02, top + up_t * 0.07, 0.24 * s, 0.24 * s, c["armour"], fwd)
        else:
            seg("cone", top - up_t * 0.02, top + up_t * 0.20, 0.20 * s, 0.20 * s, c["armour"], fwd)
        for k in "LR":
            seg("cyl", P["hip" + k], P["knee" + k], 0.17 * s * bw, 0.17 * s * bw, c["cloth"], fwd)
            seg("cyl", P["knee" + k], P["ankle" + k], 0.11 * s * bw, 0.11 * s * bw, skin, fwd)
            seg("cube", P["ankle" + k], P["ankle" + k] + fwd * 0.2 * s, 0.09 * s, 0.05 * s, skin)
            seg("cyl", P["sh" + k], P["el" + k], 0.12 * s * bw, 0.12 * s * bw, skin, fwd)
            seg("cyl", P["el" + k], P["wr" + k], 0.10 * s * bw, 0.10 * s * bw, skin, fwd)
            seg("cyl", P["wr" + k] - (P["wr" + k] - P["el" + k]).normalized() * 0.1, P["wr" + k], 0.115 * s * bw,
                0.115 * s * bw, c["armour"], fwd)
            blob("sphere", P["wr" + k], 0.10 * s, 0.10 * s, 0.10 * s, skin)
        mace = p.get("mace", ("R", (-0.35, -0.25, 0.9)) if "mace" not in p else None)
        if mace:
            hk, dl = mace
            grip = (P["wr" + hk] + P["wr" + ("L" if hk == "R" else "R")]) / 2 if p.get("two_hand", True) else P["wr" + hk]
            dw = Ry @ Vector(dl)
            if tilt:
                dw = Ry @ (Matrix.Rotation(math.radians(tilt), 3, "Y") @ Vector(dl))
            mace_geo(c, grip, dw)
        if mace_free:
            g, d = mace_free
            mace_geo(c, g, d)
        return P

    os.makedirs(RAW, exist_ok=True)
    cov = load_coverage()
    cam_d = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    petal_ms = [mat("petal_pink", "#E79AB0", 0.6, emit=0.4), mat("petal_white", "#F3E6D0", 0.6, emit=0.4),
                mat("petal_marigold", "#E9A23B", 0.6, emit=0.4)]
    plate_m = CH["bhima"]["armour"]
    meta = {}
    timings = []
    for p in PANELS:
        if only and p["id"] not in only:
            continue
        # clear dynamic objects
        for ob in list(dyn_col.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        sid, camspec, cmove = pick_cam(p, cov)
        mf = p.get("mace_free", {})
        PB = figure("bhima", p["bhima"], mf.get("bhima"))
        PD = figure("duryo", p["duryo"], mf.get("duryo"))
        rr = random.Random(hash(p["id"]) & 0xFFFF)
        if p.get("plates"):
            c0 = Vector(p["plates"])
            for i in range(14):
                off = Vector((rr.uniform(-0.9, 0.5), rr.uniform(-0.7, 0.7), rr.uniform(-0.3, 0.9)))
                R = Matrix.Rotation(rr.uniform(0, 6.28), 3, Vector((rr.random(), rr.random(), rr.random())).normalized())
                blob("cube", c0 + off, 0.12, 0.09, 0.015, plate_m, R)
        if p.get("debris"):
            x0, y0 = p["debris"]
            for i in range(9):
                R = Matrix.Rotation(rr.uniform(0, 6.28), 3, "Z")
                blob("cube", (x0 + rr.uniform(-1.0, 1.2), y0 + rr.uniform(-0.8, 0.8), 0.01), 0.12, 0.09, 0.015, plate_m, R)
        if p.get("petals"):
            for i in range(260):
                loc = (rr.uniform(-5.5, 5.0), rr.uniform(-4.0, 3.0), rr.uniform(0.05, 4.5) if i % 4 else 0.01)
                R = Matrix.Rotation(rr.uniform(0, 6.28), 3, Vector((rr.random(), rr.random(), rr.random() + 0.2)).normalized())
                blob("plane", loc, 0.07, 0.045, 1, petal_ms[i % 3], R)
        if "cam_ovr" in p:  # board framing tweak; sub-shot id and move kept
            camspec = p["cam_ovr"]
        loc, look = Vector(camspec["loc"]), Vector(camspec["look"])
        # coverage cameras were blocked for their own marks: slide the camera
        # along the line (X only, keeps the 180-degree side) onto our action.
        fx = [p["bhima"]["pos"][0], p["duryo"]["pos"][0]]
        focus = p.get("focus", min(fx, key=lambda v: abs(v - look.x)))
        if abs(focus - look.x) > 0.8 or "focus" in p:
            dxs = focus - look.x
            loc.x += dxs
            look.x += dxs
        lens = min(camspec.get("lens", 35), p.get("max_lens", 99))
        camspec = dict(loc=tuple(loc), look=tuple(look), lens=lens)
        cam.location = loc
        cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = camspec.get("lens", 35)
        bpy.context.view_layer.update()

        def proj(v):
            co = world_to_camera_view(sc, cam, Vector(v))
            return (co.x * RES[0], (1 - co.y) * RES[1], co.z)

        arrows = [(proj(a), proj(b), lab) for a, b, lab in p.get("arrows", [])]
        impact = proj(p["impact"]) if p.get("impact") else None
        sc.render.filepath = os.path.join(RAW, p["id"] + ".png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        timings.append(dt)
        meta[p["id"]] = dict(sub=sid, cam=camspec, cam_move=cmove, arrows=arrows, impact=impact,
                             render_s=round(dt, 1), coverage_used=bool(cov))
        print(f"[boards_b] {p['id']} t={p['t']} sub={sid} {dt:.1f}s", flush=True)
        json.dump(meta, open(os.path.join(RAW, "panels_meta.json"), "w"), indent=1)
    return timings


# ---------------------------------------------------------------- compose
def compose():
    from PIL import Image, ImageDraw, ImageFont
    meta = json.load(open(os.path.join(RAW, "panels_meta.json")))
    os.makedirs(SHEET_DIR, exist_ok=True)

    def font(sz, bold=False):
        for f in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else []) + [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
            if os.path.exists(f):
                return ImageFont.truetype(f, sz)
        return ImageFont.load_default()

    f_cap, f_small, f_title, f_lab = font(15, True), font(13), font(26, True), font(13, True)
    PW, PH, CAP = 600, 338, 74
    panels = [p for p in PANELS if p["id"] in meta]
    sheets = []
    for si in range(0, len(panels), 6):
        group = panels[si:si + 6]
        M, TOP = 16, 58
        W = 3 * PW + 4 * M
        Hs = TOP + 2 * (PH + CAP) + 3 * M
        sheet = Image.new("RGB", (W, Hs), (24, 24, 28))
        d = ImageDraw.Draw(sheet)
        d.text((M, 14), "S6E22 sc10 The Mace Duel, B4-B6, storyboard v1 (Claude, previz greybox)",
               fill=(240, 232, 214), font=f_title)
        d.text((W - 380, 22), f"sheet {si // 6 + 1}  |  Bhima screen-left  |  24 fps", fill=(170, 170, 170), font=f_small)
        for k, p in enumerate(group):
            m = meta[p["id"]]
            img = Image.open(os.path.join(RAW, p["id"] + ".png")).convert("RGB")
            od = ImageDraw.Draw(img)
            for a, b, lab in m["arrows"]:
                if a[2] <= 0 or b[2] <= 0:
                    continue
                col = (255, 236, 90)
                od.line([a[:2], b[:2]], fill=(0, 0, 0), width=7)
                od.line([a[:2], b[:2]], fill=col, width=4)
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                hd = [b[:2], (b[0] - 16 * math.cos(ang - 0.45), b[1] - 16 * math.sin(ang - 0.45)),
                      (b[0] - 16 * math.cos(ang + 0.45), b[1] - 16 * math.sin(ang + 0.45))]
                od.polygon(hd, fill=col, outline=(0, 0, 0))
                if lab:
                    tx, ty = (a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2 - 20
                    od.text((tx + 1, ty + 1), lab, fill=(0, 0, 0), font=f_lab)
                    od.text((tx, ty), lab, fill=col, font=f_lab)
            if m.get("impact") and m["impact"][2] > 0:
                x, y = m["impact"][:2]
                for r, c in ((22, (255, 255, 255)), (14, (255, 200, 60))):
                    pts = []
                    for i in range(16):
                        rad = r if i % 2 == 0 else r * 0.45
                        aa = i * math.pi / 8
                        pts.append((x + rad * math.cos(aa), y + rad * math.sin(aa)))
                    od.polygon(pts, outline=c)
            img = img.resize((PW, PH), Image.LANCZOS)
            col, row = k % 3, k // 3
            x0 = M + col * (PW + M)
            y0 = TOP + M + row * (PH + CAP + M)
            sheet.paste(img, (x0, y0))
            d.rectangle([x0, y0 + PH, x0 + PW, y0 + PH + CAP], fill=(238, 232, 220))
            n = PANELS.index(p) + 1
            move = m.get("cam_move") or p["cam"]
            d.text((x0 + 8, y0 + PH + 5),
                   f"#{n:02d}  {p['id']}  t={p['t']:.1f}s (f{int(round(p['t'] * FPS))})  sub-shot {m['sub']}",
                   fill=(30, 30, 30), font=f_cap)
            d.text((x0 + 8, y0 + PH + 28), p["action"][:84], fill=(40, 40, 40), font=f_small)
            d.text((x0 + 8, y0 + PH + 50), ("cam: " + move)[:86], fill=(90, 70, 50), font=f_small)
            d.rectangle([x0 + PW - 52, y0 + 6, x0 + PW - 8, y0 + 26], fill=(20, 20, 20))
            d.text((x0 + PW - 47, y0 + 8), p["beat"], fill=(255, 220, 120), font=f_lab)
        ids = f"{group[0]['id']}_to_{group[-1]['id']}"
        out = os.path.join(SHEET_DIR, f"sheet_B4-B6_{si // 6 + 1:02d}_{ids}.jpg")
        q = 82
        while True:
            sheet.save(out, "JPEG", quality=q, optimize=True)
            if os.path.getsize(out) <= 400 * 1024 or q <= 40:
                break
            q -= 8
        sheets.append((out, os.path.getsize(out)))
        print(f"[boards_b] sheet {out} {os.path.getsize(out) // 1024} KB", flush=True)
    return sheets


if __name__ == "__main__":
    t0 = time.time()
    if "--compose" not in sys.argv:
        only = [a for a in sys.argv[1:] if a.startswith("B")] or None
        tim = build_and_render(only)
        if tim:
            print(f"[boards_b] renders: {len(tim)}, mean {sum(tim) / len(tim):.1f}s/frame", flush=True)
    compose()
    print(f"[boards_b] total {time.time() - t0:.1f}s")
