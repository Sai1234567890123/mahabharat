"""REF-0286 as a Mahabharata frame (9:16): the reel's comic-panel finale beat. Karna (rig, desaturated to greyscale)
at full draw with a huge golden bow, wreathed in painted flame tongues before a golden solar halo ring, on a deep
comic-red ground. Symmetrical heroic front view, medium-full, thick ink and posterized cel washes."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna's greyscale full draw in a ring of fire"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Greyscale archer drawing a huge golden bow", src="end_beats", tags=["karna"], min=0.05),
    dict(item="Painted 2D flame aura wreathing the warrior", src="vfx_elements / middle_beats", tags=["flames"], min=0.06),
    dict(item="Golden solar halo ring behind him", src="vfx_elements", tags=["halo"], min=0.01),
    dict(item="Ground he stands on, embers kicked up", src="end_beats", tags=["ground"], min=0.04, where="bottom"),
    dict(item="Medium-full symmetrical heroic front view", src="shot_scale / camera_angle",
         cam=dict(lens_min=30, lens_max=60)),
    dict(item="High-contrast fiery comic rim glow; flame orange, greyscale, deep comic red", src="lighting / palette",
         visual=True),
    dict(item="Bold 2D comic panel look: thick inks, flat fiery washes", src="art_style", visual=True),
]
# standing full draw, not the reel's kneeling vertical draw (bow_full_draw is a standing pose); no rig blendshape work
VISUAL = {
    5: "pass: deep comic red field, flame-orange tongues, gold halo ring; Karna desaturated to pale grey with warm rim, dark ground",
    6: "partial: posterize + ink give flat cel washes and inked edges, but the Gandiva bow reads thin at thumbnail and the ink is finer than a comic panel's",
}


def build(k):
    import _agent1 as A1
    import _agent4 as A4
    rnd = random.Random(286)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.01, 0.01), horizon=(0.45, 0.06, 0.02), ground=(0.05, 0.01, 0.01), strength=0.8)
    # comic-red backdrop wall: deep red top to flame orange at the horizon
    bd = k.plane("backdrop", 40, 30, (0, 9, 8), A4.ramp_mat("bd_m", [(0.0, (1.0, 0.35, 0.04)), (0.35, (0.55, 0.05, 0.02)),
                                                                     (1.0, (0.12, 0.0, 0.01))], emit=1.0), rot=(90, 0, 0))
    bd.visible_shadow = False
    gm = k.mat_noise("scorched", (0.03, 0.015, 0.012), (0.16, 0.06, 0.03), scale=3, rough=0.95, bump=0.4)
    k.tag(k.plane("ground", 40, 30, (0, 4, 0.0), gm), "ground")
    for i in range(14):
        x = rnd.uniform(-4, 4); y = rnd.uniform(-1, 4)
        k.tag(k.sphere(f"rock{i}", rnd.uniform(0.1, 0.35), (x, y, 0.02), gm, seg=8, scale=(1.4, 1.0, 0.5)), "ground")
    # Karna at full draw, front view, firing to screen right; desaturated to greyscale so the gold bow pops
    h = k.hero("karna", (0, 0, 0), face=45, pose_name="bow_full_draw", tag_name="karna")
    A4.no_hero_subsurf()
    A1.tint_hero(h, (0.5, 0.5, 0.5), fac=1.0, blend="SATURATION")
    A1.drawn_bow(k, h, tag_name="karna")
    # golden solar halo ring behind the chest/head (thin emission rings, not a disc)
    ring_m = k.emission("halo_m", (1.0, 0.75, 0.25), 2.6)
    for i, (r, t) in enumerate(((1.15, 0.035), (1.32, 0.018), (0.95, 0.012))):
        k.tag(k.torus(f"halo{i}", r, t, (0, 1.2, 1.45), ring_m, rot=(90, 0, 0), seg=96, minor=6), "halo")
    for i in range(24):
        a = 2 * math.pi * i / 24
        L0, L1 = 1.38, 1.38 + (0.45 if i % 2 else 0.25)
        k.tag(k.ribbon(f"hray{i}", [(math.cos(a) * L0, 1.2, 1.45 + math.sin(a) * L0),
                                    (math.cos(a) * L1, 1.2, 1.45 + math.sin(a) * L1)], [0.035, 0.0], ring_m,
                       up=(0, 1, 0)), "halo")
    # painted flame tongues rising around him (flat cel ribbons in two tones)
    fo = k.emission("flame_o", (1.0, 0.3, 0.02), 1.2)
    fy = k.emission("flame_y", (1.0, 0.62, 0.1), 1.4)
    for i in range(26):
        side = -1 if i % 2 else 1
        x0 = side * rnd.uniform(0.35, 1.5)
        y0 = rnd.uniform(0.3, 1.0)
        hgt = rnd.uniform(0.9, 2.6) * (1.2 - abs(x0) * 0.25)
        pts, ws = [], []
        for j in range(9):
            t = j / 8
            pts.append((x0 + side * 0.25 * math.sin(t * 3.0 + i) * t + side * 0.15 * t, y0, t * hgt))
            ws.append(0.22 * (1 - t) ** 0.8 + 0.01)
        k.tag(k.ribbon(f"flame{i}", pts, ws, fy if i % 3 == 0 else fo, up=(0, 1, 0)), "flames")
    k.tag(k.motes((0, 0.5, 1.2), (2.2, 1.0, 1.4), n=90, r=(0.01, 0.025), color=(1.0, 0.6, 0.15), strength=2.5, seed=6,
                  name="embers"), "flames")
    # fiery rim from behind, warm key in front
    k.light("SPOT", (0, 2.5, 2.2), color=(1.0, 0.55, 0.25), energy=500, size=0.5, target=(0, 0, 1.2), spot=70)
    k.light("AREA", (0.5, -4, 2.2), color=(0.95, 0.95, 0.95), energy=200, size=3, target=(0, 0, 1.2))
    k.camera((0.15, -4.6, 1.05), (0.15, 0, 1.15), lens=42)
    k.post(bloom=0.25, posterize=9, ink=0.9, ink_color=(0.05, 0.01, 0.0), contrast=12, saturation=1.15, vignette=0.3)
