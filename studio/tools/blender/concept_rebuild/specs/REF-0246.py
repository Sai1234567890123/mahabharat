"""REF-0246 (reel, start/middle beats): archery-vs-blade duel in a sunlit timber training hall of Drona's gurukul.
Low-angle 9:16: Arjuna (rig) in the foreground left at full bow-draw; his rival (slate-armoured blocking figure, Karna
stand-in) leaps down from the beams on the right, sword cutting a neon-emerald smear arc. Between them twin blue and
green astra serpents spiral up and clash in a bright burst. Warm amber sunbeams slant through a high window across
dusty air; a dark foreground timber pillar edges the frame (the pillar-wipe); a few pink blossom petals drift.
Painterly cel look (anime + posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Archer and Blade in the Gurukul Hall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Archer at full bow-draw", src="start_beats / blender_tasks", tags=["arjuna"], min=0.03),
    dict(item="Slate-armoured rival leaping across the beams with a blade", src="middle_beats / palette", tags=["rival"],
         min=0.015),
    dict(item="Neon green blade smear arc", src="vfx", tags=["smear"], min=0.005),
    dict(item="Twin blue and green energy serpents spiralling into a clash", src="end_beats / vfx", tags=["serpents"],
         min=0.02),
    dict(item="Warm timber hall with pillars and beams", src="art_style / blender_tasks", tags=["hall"], min=0.2),
    dict(item="Warm amber sunbeams through dusty air", src="lighting / vfx", tags=["rays"], min=0.02),
    dict(item="Low-angle leaping wide", src="camera_angle", cam=dict(z_max=1.5, pitch_min=8)),
    dict(item="Warm timber amber, dark slate armour, neon emerald and cobalt energy, soft sakura pink accents",
         src="palette / lighting", visual=True),
]
VISUAL = {7: "partial: warm timber amber hall, dark slate rival, neon emerald smear and green/cobalt serpents with a white clash burst; but the sunbeam cones read as a beige blob behind the serpents, Arjuna is a dark backlit figure, the bow is hard to read, and the pink petals barely show"}


def spiral(k, base, top_z, r, turns, phase, m, cam, name, w=0.22):
    from mathutils import Vector
    import _agent3 as G
    pts, ws = [], []
    n = 48
    for i in range(n + 1):
        t = i / n
        a = phase + 2 * math.pi * turns * t
        rr = r * (1 - 0.35 * t)
        pts.append((base[0] + math.cos(a) * rr, base[1] + math.sin(a) * rr, base[2] + (top_z - base[2]) * t))
        ws.append(w * (0.3 + 0.9 * t))
    o = G.streak(k, name, pts, ws, m, cam)
    o.visible_shadow = False
    head = k.sphere(name + "_head", w * 1.6, pts[-1], m, seg=12, scale=(1, 1, 0.7))
    return k.join([o, head], name)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as G
    rnd = random.Random(11)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.55, 0.62, 0.7), horizon=(1.0, 0.85, 0.6), ground=(0.3, 0.2, 0.1), strength=1.0)
    k.sun(azimuth=-120, elevation=35, color=(1.0, 0.78, 0.45), strength=5.0)
    wood = k.mat_noise("timber", (0.32, 0.17, 0.07), (0.5, 0.3, 0.13), scale=6.0, rough=0.6, bump=0.3)
    dark = k.mat_noise("timber_dark", (0.12, 0.06, 0.03), (0.22, 0.11, 0.05), scale=6.0, rough=0.6, bump=0.3)
    # hall: plank floor, timber pillars and cross beams, back wall with a high open window on the left
    P = [k.plane("floor", 24, 30, (0, 8, 0), wood)]
    for sx in (-1, 1):
        for i in range(4):
            P.append(k.cyl(f"post{sx}{i}", 0.3, 7.5, (sx * 3.6, 1.5 + i * 3.5, 0), wood, seg=12))
    for i in range(4):
        P.append(k.box(f"beam{i}", (8.2, 0.35, 0.45), (0, 1.5 + i * 3.5, 5.2), wood))
        P.append(k.box(f"tbeam{i}", (8.2, 0.3, 0.4), (0, 1.5 + i * 3.5, 7.3), dark))
    P += [k.box("back_wall_r", (5.0, 0.4, 9), (2.0, 13, 4.5), dark), k.box("back_wall_lo", (4, 0.4, 3.5), (-2.5, 13, 1.75), dark),
          k.box("back_wall_hi", (4, 0.4, 1.2), (-2.5, 13, 8.4), dark),
          k.box("side_l", (0.4, 14, 9), (-4.6, 6, 4.5), dark), k.box("side_r", (0.4, 14, 9), (4.6, 6, 4.5), dark),
          k.box("roof", (10, 16, 0.4), (0, 6, 9.0), dark)]
    k.tag(k.join(P, "hall"), "hall")
    # foreground pillar edging the frame (the pillar-wipe)
    k.tag(k.cyl("fg_pillar", 0.35, 9, (-0.75, -3.9, 0), dark, seg=14), "hall")
    # warm amber sunbeams from the window, slanting down across the hall (away from camera)
    R = k.light_rays((-2.5, 14.5, 6.0), (1.0, 3.0, 0.0), n=7, length=10, spread=6, width=(0.4, 1.4), color=(1.0, 0.72, 0.35),
                     strength=1.3, seed=3)
    for r in R:
        k.tag(r, "rays")
    k.light("SPOT", (-2.5, 15.0, 6.5), color=(1.0, 0.72, 0.4), energy=6000, size=0.5, target=(0.5, 3.0, 0.0), spot=30)
    k.light("POINT", (1.5, -3.0, 4.0), color=(1.0, 0.75, 0.5), energy=800, size=3.0)
    k.light("POINT", (0.0, 1.0, 4.5), color=(1.0, 0.7, 0.4), energy=300, size=2.0)
    k.motes((0, 4, 3), (3, 4, 2.5), n=180, r=(0.01, 0.025), color=(1.0, 0.85, 0.55), strength=3, seed=1, name="dust")
    k.motes((0, 3, 3), (3.5, 4, 3), n=40, r=(0.03, 0.05), color=(1.0, 0.65, 0.75), strength=1.5, seed=2, name="petals")
    cam = Vector((0.4, -5.6, 0.85))
    # Arjuna: full draw, aiming up-right at the leaping rival
    h = k.hero("arjuna", (-0.55, -2.3, 0), face=50, pose_name="bow_full_draw")
    k.tag(h.rig, "arjuna")
    # rival leaping down from the beams, sword raised overhead (slate armour mannequin)
    slate = k.mat("slate_armour", (0.12, 0.14, 0.17), 0.35, metal=0.6)
    J = dict(pelvis=(1.4, 1.8, 3.0), chest=(1.25, 1.8, 3.45), head=(1.15, 1.75, 3.8),
             Lsh=(1.4, 1.6, 3.6), Lel=(1.1, 1.5, 4.0), Lwr=(0.85, 1.6, 4.25),
             Rsh=(1.1, 2.0, 3.6), Rel=(0.9, 1.9, 4.0), Rwr=(0.8, 1.7, 4.3),
             Lhip=(1.35, 1.65, 2.95), Lkn=(1.0, 1.5, 2.7), Lft=(1.3, 1.5, 2.3),
             Rhip=(1.45, 1.95, 2.95), Rkn=(1.9, 2.0, 2.65), Rft=(2.3, 2.1, 2.9))
    off = Vector((-0.2, -2.0, -0.8))
    J = {key: tuple(Vector(v) + off) for key, v in J.items()}
    k.tag(G.mannequin(k, J, slate, name="rival"), "rival")
    blade = k.sword(J["Rwr"], length=1.0, m=k.mat("blade", (0.7, 0.75, 0.75), 0.2, metal=1.0), rot=(0, -40, 0))
    k.tag(blade, "rival")
    k.tag(k.smear(tuple(Vector((1.0, 1.6, 3.9)) + off), 1.2, 60, 200, width=0.3, color=(0.2, 1.0, 0.45), strength=4.0, plane_rot=(90, 0, 0)), "smear")
    # twin astra serpents spiralling up between them to a clash burst
    gm = k.glow_falloff("serp_green", (0.15, 1.0, 0.45), 1.6, 1.2)
    bm = k.glow_falloff("serp_blue", (0.15, 0.4, 1.0), 1.6, 1.2)
    k.tag(spiral(k, (0.1, 1.0, 0.4), 5.6, 0.8, 1.6, 0.0, gm, cam, "serpent_g"), "serpents")
    k.tag(spiral(k, (0.1, 1.0, 0.4), 5.6, 0.8, 1.6, math.pi, bm, cam, "serpent_b"), "serpents")
    k.tag(G.starburst(k, (0.1, 1.0, 5.7), 14, r=(0.3, 1.1), w=0.08, m=k.emission("clash", (0.85, 1.0, 0.95), 5), cam=cam,
                      seed=3, name="clash"), "serpents")
    k.light("POINT", (0.1, 0.5, 4.0), color=(0.3, 0.9, 0.8), energy=200, size=0.5)
    k.camera(tuple(cam), (0.2, 1.0, 2.7), lens=22, roll=4)
    k.post(mist=(10, 40, (0.85, 0.6, 0.35), 0.25), bloom=0.3, bloom_threshold=1.2, posterize=10, ink=0.8, vignette=0.25,
           saturation=1.1, contrast=10)
