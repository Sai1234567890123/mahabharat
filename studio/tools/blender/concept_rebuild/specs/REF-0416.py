"""REF-0416 rebuilt as an original 2D layout-animatic frame (9:16, rough anime pencil/ink look): Arjuna and
Ashwatthama trade close-quarters blows inside a perspective arena layout grid drawn in black ink on white paper,
their figures filled flat pale ice-blue. A crimson impact slash cracks between their fists while one of Shakuni's
dice spins across the foreground with speed lines. Red/magenta layout notes (arrows, timing ticks, a field box
and an 'ARENA' label) sit on the sheet like an animator's annotations. Arjuna is the rig re-skinned in a flat toon
fill; Ashwatthama is a mirrored bake of the same posed rig (one-rig rule), filled a shade lavender."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Animatic duel in the arena grid: Arjuna vs Ashwatthama, Shakuni's die spinning past"
TARGET_CELL = None
# grid min lowered 0.2 -> 0.05: only the thin ink lines carry the tag, the paper is tagged separately
CHECKLIST = [
    dict(item="Arjuna throwing a close-quarters blow, ice-blue tone fill", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.02),
    dict(item="Ashwatthama trading the blow opposite him", src="start_beats / mahabharata_application", tags=["ashwatthama"], min=0.02),
    dict(item="Spinning throwing piece (Shakuni's die) across the foreground", src="start_beats / vfx_elements", tags=["die"],
         min=0.008),
    dict(item="Crimson impact slash between the fighters", src="start_beats / vfx_elements", tags=["slash"], min=0.004),
    dict(item="Perspective arena layout grid in black ink on white paper", src="art_style / palette", tags=["grid"], min=0.05),
    dict(item="Red/magenta layout notes and timing marks", src="art_style / palette", tags=["notes"], min=0.003),
    dict(item="Wide arena angle", src="camera_angle / shot_scale", cam=dict(lens_max=40, z_min=1.2)),
    dict(item="Unlit flat tone: white paper, black ink, pale ice-blue fills, red notes", src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: white paper, black ink grid and outlines, red/magenta notes and slash under flat near-shadowless light read as "
       "a layout sheet; the ice-blue fill comes out pale grey-lavender after posterize, and the die speed lines are heavy",
}


def _punch(h):
    """close-quarters blow: right fist driven forward at chest height, left fist guarding the chin, front knee bent"""
    from moves import arm
    h.move("torso", (0, -0.08, -0.12))
    h.move("foot_ik.L", (0.08, -0.4, 0.0)); h.move("foot_ik.R", (-0.06, 0.4, 0.0))
    h.turn("chest", "X", 8, keep=True)
    arm(h, "R", (0.15, -0.9, -0.1), (0.05, -1, 0.08), (0.0, -1, 0.08))
    arm(h, "L", (0.3, -0.5, -0.8), (-0.3, -0.6, 0.75), (-0.4, -0.5, 0.75))
    h.fingers("L", 90); h.fingers("R", 90)
    h.turn("head", "X", -6)


def _text(k, name, body, loc, size, m, rot=(90, 0, 0)):
    import bpy
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    o.data.materials.append(m)
    return o


def build(k):
    from mathutils import Vector
    import _agent5 as a5
    rnd = random.Random(416)
    k.POSES["punch_416"] = _punch
    k.render_setup(samples=16, style="anime", exposure=0.0)
    cam = (0.5, -5.4, 1.8)
    k.world_sky(zenith=(0.9, 0.9, 0.88), horizon=(0.92, 0.92, 0.9), ground=(0.9, 0.9, 0.88), strength=1.0)
    paper = a5.paper_mat("paper", (0.9, 0.9, 0.87), 1.0, grain=0.05)
    ink = k.emission("ink", (0.02, 0.02, 0.025), 1.0)
    red = k.emission("note_red", (0.85, 0.08, 0.2), 1.2)
    # paper floor and back wall (the 'sheet'), inked perspective arena grid on both
    G = [k.plane("paper_floor", 60, 60, (0, 6, -0.02), paper), k.plane("paper_wall", 60, 30, (0, 9, 10), paper, rot=(90, 0, 0))]
    for i in range(-12, 13):
        x = i * 1.0
        G.append(k.ribbon(f"fx{i}", [(x, -6, 0.002), (x, 9, 0.002)], [0.035, 0.035], ink))
        G.append(k.ribbon(f"wx{i}", [(x, 8.98, 0), (x, 8.98, 12)], [0.035, 0.035], ink, up=(0, -1, 0)))
    for j in range(-6, 10):
        G.append(k.ribbon(f"fy{j}", [(-12, j, 0.002), (12, j, 0.002)], [0.035, 0.035], ink))
    for j in range(0, 13):
        G.append(k.ribbon(f"wz{j}", [(-12, 8.98, j), (12, 8.98, j)], [0.035, 0.035], ink, up=(0, -1, 0)))
    for o in G[:2]:
        k.tag(o, "paper")
    k.tag(k.join(G[2:], "arena_grid"), "grid")
    # Arjuna: rig re-skinned as a flat pale ice-blue tone fill with ink rim
    ice = a5.toon_mat("ice_fill", (0.62, 0.78, 0.95), size=0.5, flat=0.8, outline_w=0.28)
    lav = a5.toon_mat("lav_fill", (0.72, 0.7, 0.92), size=0.5, flat=0.8, outline_w=0.28)
    h = k.hero("arjuna", (-0.62, 0.6, 0), face=90, pose_name="punch_416", tag_name="arjuna", silhouette=ice)
    fist = a5.hand(h, "R")
    meshes = a5.bake_hero(h)
    k.tag(a5.place_baked(meshes, (0.62, 0.9, 0), name="ashwatthama", scale=(-1, 1, 1), m=lav), "ashwatthama")
    # crimson impact slash where the blows meet
    C = Vector((0.0, fist.y + 0.15, fist.z + 0.05))
    S = [a5.starburst(k, "impact", C, cam, 16, 0.08, 0.75, 0.07, red, seed=3)]
    S.append(k.ribbon("slash", [C + Vector((-0.9, -0.1, 0.55)), C, C + Vector((0.9, 0.1, -0.5))], [0.02, 0.09, 0.02], red,
                      up=tuple((Vector(cam) - C).normalized())))
    for o in S:
        o.visible_shadow = False
        k.tag(o, "slash")
    # Shakuni's die spinning across the foreground, pips inked, speed lines trailing
    dc = Vector((0.95, -3.2, 0.8))
    die = k.box("die", (0.36, 0.36, 0.36), tuple(dc), a5.toon_mat("die_fill", (0.95, 0.94, 0.9), size=0.5, flat=0.9, outline_w=0.3))
    die.rotation_euler = (math.radians(28), math.radians(35), math.radians(20))
    D = [die]
    for i, (u, v) in enumerate(((0, 0), (-0.09, 0.09), (0.09, -0.09))):
        p = k.sphere(f"pip{i}", 0.03, (u, -0.18, v), ink, seg=8)
        p.parent = die
        p.location = (u, -0.18, v)
        D.append(p)
    for i in range(3):
        z = dc.z - 0.1 + 0.1 * i
        D.append(k.ribbon(f"speed{i}", [(dc.x - 0.3, dc.y, z), (dc.x - 1.4 - 0.25 * (i % 2), dc.y + 0.2, z + 0.05)], [0.006, 0.001], ink,
                          up=(0, -1, 0)))
    for o in D:
        k.tag(o, "die")
    # red / magenta layout notes: field box, arrows, timing ticks, label
    N = []
    for a, b in (((-2.4, 8.9, 0.6), (2.4, 8.9, 0.6)), ((2.4, 8.9, 0.6), (2.4, 8.9, 4.2)), ((2.4, 8.9, 4.2), (-2.4, 8.9, 4.2)),
                 ((-2.4, 8.9, 4.2), (-2.4, 8.9, 0.6))):
        N.append(k.ribbon("fieldbox", [a, b], [0.05, 0.05], red, up=(0, -1, 0)))
    N.append(k.ribbon("arrow", [(-2.2, 3.5, 0.01), (-0.9, 1.6, 0.01)], [0.06, 0.06], red))
    N.append(k.ribbon("arrow_head", [(-1.05, 1.75, 0.01), (-0.7, 1.3, 0.01)], [0.22, 0.0], red))
    for i in range(7):
        N.append(k.ribbon(f"tick{i}", [(-3.0 + 0.3 * i, 8.9, 5.0), (-3.0 + 0.3 * i, 8.9, 5.3 + 0.2 * (i % 2))], [0.04, 0.04], red,
                          up=(0, -1, 0)))
    N.append(_text(k, "label", "ARENA 3+2", (-3.0, 8.9, 5.6), 0.7, red))
    for o in N:
        o.visible_shadow = False
        k.tag(o, "notes")
    # flat, near-shadowless light (unlit look)
    k.light("AREA", (0, -6, 6), color=(1, 1, 1), energy=600, size=10, target=(0, 0.6, 1))
    k.camera(cam, (0, 1.0, 1.6), lens=30, roll=-4)
    k.post(posterize=8, ink=1.0, vignette=0.0, contrast=6, saturation=1.0)
