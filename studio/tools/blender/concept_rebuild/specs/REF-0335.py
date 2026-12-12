"""REF-0335 middle beat as a Mahabharata frame (9:16): Arjuna invokes the Pashupatastra among ash-brown stone ruins at
storm twilight. Crimson cape whipping, arms raised with a blazing golden trishul; holographic cyan extra arms fan out
behind him holding glowing weapons; an electric-blue shock ring races over the ground and a cyan-white beam pierces
the sky from the trishul, while amber dust clouds boil on the orange horizon. Low-angle profile, dark CGI look."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Arjuna Invokes the Pashupatastra"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior hero standing in the ruins, arms raised", src="start_beats / middle_beats", tags=["hero"], min=0.02),
    dict(item="Incandescent golden trishul held aloft", src="start_beats / palette", tags=["trishul"], min=0.002),
    dict(item="Crimson cape", src="start_beats / palette", tags=["cape"], min=0.004),
    dict(item="Holographic cyan extra arms fanned around him holding glowing weapons", src="middle_beats", tags=["holo_arms"], min=0.01),
    dict(item="Sky-piercing cyan plasma beam and electric-blue ground shock ring", src="middle_beats / start_beats", tags=["beam", "shock"], min=0.003),
    dict(item="Ash-brown stone ruins and amber dust clouds", src="start_beats / end_beats", tags=["ruins", "dust"], min=0.01),
    dict(item="Dramatic low-angle profile looking up", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Twilight-orange horizon vs blinding cyan energy light; ash brown, crimson, gold, cyan, amber, midnight slate", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: midnight-slate sky over an orange horizon, blinding cyan beam and holo arms, gold trishul, crimson cape and ash-brown ruins all read; the cape is a stiff flat slab, the amber dust is a soft horizon glow rather than a boiling blast cloud, and the cyan-lit ground goes pale grey"}


def build(k):
    import bpy
    import _agent2 as A
    import _agent4 as a4
    rnd = random.Random(335)
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.008, 0.01, 0.02), horizon=(0.6, 0.22, 0.06), ground=(0.03, 0.025, 0.02), strength=0.8,
                sun_dir=(0.3, 1.0, 0.03), sun_color=(1.0, 0.5, 0.15), sun_glow=1.5, glow_size=0.01)
    k.sun(azimuth=170, elevation=4, color=(1.0, 0.5, 0.18), strength=2.5)
    k.ground(size=500, c1=(0.08, 0.06, 0.045), c2=(0.16, 0.12, 0.08), scale=0.6, bump=0.5)
    cam = Vector((2.2, -4.2, 0.5))
    # Arjuna, arms raised
    h = k.hero("arjuna", (0, 0, 0), face=-20, pose_name="arms_raised", tag_name="hero")
    bpy.context.view_layer.update()
    hp, _ = A.hand_pos(h, "R")
    hl, _ = A.hand_pos(h, "L")
    gold = k.emission("trishul_gold", (1.0, 0.7, 0.2), 6)
    mid = (hp + hl) / 2
    tri = a4.trishul(k, (mid.x, mid.y, mid.z - 1.2), 2.6, gold)
    k.tag(tri, "trishul")
    tip = Vector((mid.x, mid.y, mid.z - 1.2 + 2.6))
    # crimson cape from the shoulders, whipping out to the left
    red = k.mat("cape_red", (0.55, 0.02, 0.02), 0.6)
    pts = [(0.0, 0.18, 1.5), (0.25, 0.4, 1.1), (0.6, 0.65, 0.75), (1.0, 0.9, 0.5)]
    cape = k.ribbon("cape", pts, [0.5, 0.65, 0.75, 0.7], red, up=(0, 1, 0))
    k.tag(cape, "cape")
    # holographic cyan extra arms fanned behind, each holding a glowing weapon
    holo = a4.spectral_mat("holo_m", (0.1, 0.85, 1.0), 5.0, base=0.18)
    wm = k.emission("holo_wpn", (0.6, 0.95, 1.0), 5)
    for side in (-1, 1):
        for i, ang in enumerate((25, 55, 85)):
            a = math.radians(ang)
            sh = Vector((side * 0.2, 0.25, 1.45))
            el = sh + Vector((side * math.sin(a) * 0.75, 0.1, math.cos(a) * 0.75 + 0.1))
            hd = el + Vector((side * math.sin(a + 0.3) * 0.8, 0.1, math.cos(a + 0.3) * 0.8))
            arm = a4.tube(k, [sh, el, hd], 0.09, 0.05, holo, name=f"harm{side}{i}", seg=10)
            arm.visible_shadow = False
            k.tag(arm, "holo_arms")
            if i == 0:
                w = k.torus(f"hwpn{side}{i}", 0.22, 0.03, tuple(hd), wm, rot=(90, 0, 0), seg=32, minor=6)
            elif i == 1:
                w = k.box(f"hwpn{side}{i}", (0.05, 0.05, 0.9), tuple(hd + Vector((0, 0, 0.35))), wm)
            else:
                w = k.sphere(f"hwpn{side}{i}", 0.09, tuple(hd), wm, seg=12)
            w.visible_shadow = False
            k.tag(w, "holo_arms")
    # sky-piercing beam from the trishul tip
    core = k.cyl("beam_core", 0.12, 120, tuple(tip), k.emission("beam_core_m", (0.85, 1.0, 1.0), 12), seg=16)
    halo = k.cyl("beam_halo", 0.45, 120, tuple(tip), k.glow_falloff("beam_halo_m", (0.1, 0.75, 1.0), 1.0, 1.5), seg=24)
    for o in (core, halo):
        o.visible_shadow = False
        k.tag(o, "beam")
    tf = k.sphere("tip_flare", 0.35, tuple(tip), k.glow_falloff("tip_flare_m", (0.5, 0.95, 1.0), 1.4, 2.0), seg=16)
    tf.visible_shadow = False
    k.tag(tf, "beam")
    for i in range(4):
        b = A.bolt(tip + Vector((0, 0, 1.5 + i * 2)), tip + Vector((rnd.uniform(-3, 3), rnd.uniform(-1, 2), 2.5 + i * 2.5)), n=10, amp=0.4,
                   width=0.05, color=(0.6, 0.9, 1.0), strength=12, seed=i, name=f"arc{i}")
        k.tag(b, "beam")
    # shock ring on the ground
    sm = k.emission("shock_m", (0.2, 0.7, 1.0), 4)
    for j, R in enumerate((3.0, 4.2)):
        r = k.torus(f"shock{j}", R, 0.025, (0, 0, 0.06), sm, seg=96, minor=6)
        r.visible_shadow = False
        k.tag(r, "shock")
    # ash-brown ruins
    stone = k.mat_noise("ruin_stone", (0.14, 0.1, 0.07), (0.28, 0.21, 0.15), scale=3, rough=0.9, bump=0.7)
    for i, (x, y, hh) in enumerate(((-3.5, 3, 5.5), (-5.5, 8, 3.0), (3.8, 6, 4.2), (6.5, 12, 6.0), (-2.0, 14, 2.2), (1.5, 18, 3.5))):
        k.tag(k.pillar((x, y, 0), h=hh, r=0.45, m=stone, bands=3, name=f"ruin_p{i}"), "ruins")
    k.tag(k.box("lintel", (4.5, 0.7, 0.6), (-4.5, 5.5, 5.6), stone, rot=(0, 12, 20)), "ruins")
    k.tag(A.slabs((0, 4, 0), n=16, r=(1.5, 6.0), size=(0.5, 1.8), m=stone, seed=3, name="rubble"), "ruins")
    # amber dust clouds on the horizon
    for i in range(7):
        d = k.disc(f"dust{i}", rnd.uniform(6, 12), (rnd.uniform(-25, 25), rnd.uniform(35, 55), rnd.uniform(1, 7)),
                   a4.soft_glow(f"dust{i}_m", (1.0, 0.5, 0.12), 1.2, 1.4, noise=0.6), rot=(90, 0, rnd.uniform(-10, 10)))
        d.visible_shadow = False
        k.tag(d, "dust")
    # light: cyan beam light from above-front, orange rim from horizon
    k.light("POINT", tuple(tip + Vector((0, -0.6, 0.5))), color=(0.3, 0.85, 1.0), energy=900, size=0.5)
    k.light("SPOT", (2.5, -4.0, 4.0), color=(0.4, 0.8, 1.0), energy=1500, size=0.5, target=(0, 0, 1.4), spot=35)
    k.light("SPOT", (-3, 6, 2.5), color=(1.0, 0.45, 0.12), energy=2500, size=0.5, target=(0, 0, 1.3), spot=40)
    k.camera(tuple(cam), (0, 0, 2.6), lens=24)
    k.post(mist=(30, 140, (0.5, 0.22, 0.08), 0.15), bloom=0.6, bloom_threshold=0.9, vignette=0.35, contrast=12, saturation=1.1)
