"""REF-0264 Karna and Kunti by the Ganga at night: static high three-quarter overhead look-down on dark teal river water.
Two tiny figures on a stone ghat step at the lower left (Karna rig standing, Kunti from primitives kneeling), glowing
lotus lamps (diyas on lotus floats) drifting out on the water, overlapping red / slate-blue / ochre paper lanterns
hovering low above it with soft radial halos, golden firefly sparkle specks. Painterly storybook look (kuwahara)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Lotus Lamps on the Night Ganga"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two tiny figures standing beside the water", src="start_beats / camera_angle", tags=["figures"], min=0.004),
    dict(item="Glowing lotus lamps floating on dark water", src="start_beats / lighting", tags=["lotus_lamps"], min=0.01),
    dict(item="Overlapping red, blue and ochre circular lanterns hovering over the water", src="start_beats / middle_beats",
         tags=["lanterns"], min=0.04),
    dict(item="Calm dark reflective river water", src="blender_tasks / atmosphere", tags=["river_water"], min=0.3),
    dict(item="Tiny drifting golden sparkle / firefly motes", src="middle_beats / vfx_elements", tags=["sparkles"], min=0.002),
    dict(item="High-angle overhead three-quarter look-down", src="camera_angle", cam=dict(pitch_max=-30)),
    dict(item="Warm golden-white point glows against cool teal/olive night", src="lighting", visual=True),
    dict(item="Deep forest teal, terracotta red, slate blue, ochre, cream-gold highlights; soft storybook painting",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: warm gold lotus-lamp glows and floating sparkles radiate against cool teal water and a dark night bank",
    7: "partial: deep teal, terracotta, ochre and cream-gold read; the slate-blue lanterns bloom to pale blue-white and the far tree line is near-black rather than forest teal",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent4 as A4
    rnd = random.Random(264)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.12, 0.12), horizon=(0.08, 0.16, 0.14), ground=(0.02, 0.04, 0.04), strength=1.2)
    cam = Vector((0.0, -13.0, 11.0))
    # river: dark teal, slightly rough reflective, gentle ripple bump
    water = k.mat_noise("ganga", (0.02, 0.09, 0.09), (0.04, 0.13, 0.11), scale=3.0, rough=0.25, bump=0.08)
    k.tag(k.plane("river", 120, 120, (0, 20, 0), water), "river_water")
    # ghat bank: stone steps at the lower left, olive grass bank beyond
    stone = k.mat_noise("ghat_stone", (0.09, 0.09, 0.07), (0.16, 0.15, 0.11), scale=6, rough=0.9, bump=0.3)
    G = []
    for i in range(4):
        G.append(k.box(f"step{i}", (12, 1.0, 0.25), (-7.0, -6.0 - i * 1.0, 0.12 + i * 0.25), stone, rot=(0, 0, -8)))
    G.append(k.box("bank", (14, 8, 1.2), (-8.5, -12.5, 0.6), k.mat_noise("bank_grass", (0.03, 0.06, 0.03), (0.07, 0.09, 0.04),
                                                                     scale=4, rough=0.9, bump=0.4), rot=(0, 0, -8)))
    k.tag(k.join(G, "ghat"), "ghat")
    # two figures on the bottom step
    h = k.hero("karna", (-2.6, -6.2, 0.25), face=20, pose_name="stand", tag_name="figures", scale=1.0)
    A4.no_hero_subsurf()
    saree = k.mat("kunti_saree", (0.75, 0.7, 0.6), 0.7)
    w, _ = A1.woman(k, (-1.6, -5.9, 0.25), face=15, h=1.6, pose="kneel", saree=saree, name="kunti")
    k.tag(w, "figures")
    # lotus lamps: lotus floats with a small diya flame
    flame = k.emission("flame", (1.0, 0.75, 0.35), 18.0)
    halo_m = A4.soft_glow("lamp_halo", (1.0, 0.72, 0.35), strength=1.5, power=2.0)
    L, H = [], []
    lamps = [(-0.8, -5.0), (0.6, -3.6), (-1.6, -2.4), (1.8, -1.6), (0.2, 0.4), (2.8, 1.8), (-1.2, 2.6), (1.2, 4.5)]
    for i, (x, y) in enumerate(lamps):
        o = A1.lotus(k, (x, y, 0.02), r=0.45, name=f"lotus{i}")
        L.append(o)
        L.append(k.sphere(f"flame{i}", 0.07, (x, y, 0.32), flame, seg=10, scale=(1, 1, 1.6)))
        H.append(k.disc(f"lamp_halo{i}", 0.9, (x, y, 0.03), halo_m))
    k.tag(k.join(L, "lotus_lamps"), "lotus_lamps")
    hl = k.join(H, "lamp_glow")
    hl.visible_shadow = False
    k.tag(hl, "lamp_glow")
    for i, (x, y) in enumerate(lamps[:5]):
        k.light("POINT", (x, y, 0.6), color=(1.0, 0.7, 0.35), energy=60, size=0.2)
    # hovering paper lanterns: red / slate blue / ochre glowing spheres with soft halos, overlapping
    cols = [(0.75, 0.18, 0.1), (0.25, 0.38, 0.6), (0.85, 0.55, 0.15), (0.95, 0.85, 0.6)]
    P, Q = [], []
    for i in range(26):
        x, y = rnd.uniform(-4.5, 5.0), rnd.uniform(-3.0, 12.0)
        z = rnd.uniform(1.0, 3.5)
        c = cols[i % 4]
        r = rnd.uniform(0.35, 0.75)
        lm = k.mat(f"lantern{i}", c, 0.8, emit=c, emit_strength=0.75)
        P.append(k.sphere(f"lantern{i}", r, (x, y, z), lm, seg=16, scale=(1, 1, 1.1)))
        g = k.disc(f"lantern_halo{i}", r * 2.6, (x, y, z), A4.soft_glow(f"lh{i}", c, strength=0.5, power=3.0))
        g.rotation_euler = (cam - Vector((x, y, z))).to_track_quat("Z", "Y").to_euler()
        Q.append(g)
    k.tag(k.join(P, "lanterns"), "lanterns")
    qg = k.join(Q, "lantern_glow")
    qg.visible_shadow = False
    k.tag(qg, "lantern_glow")
    # golden sparkle motes
    pts = [(rnd.uniform(-5, 5), rnd.uniform(-6, 10), rnd.uniform(0.3, 4.0)) for _ in range(130)]
    k.tag(A4.point_glows(k, pts, r=(0.045, 0.09), color=(1.0, 0.85, 0.45), strength=10, seed=3, name="sparkles"), "sparkles")
    # far bank: dark forest teal tree line at the top of frame
    leaf = k.mat("far_trees", (0.03, 0.11, 0.08), 0.9)
    T = [k.sphere(f"tree{i}", rnd.uniform(2.5, 4.5), (x, 24 + rnd.uniform(-1, 1), 1.0), leaf, seg=14)
         for i, x in enumerate(range(-16, 18, 3))]
    k.tag(k.join(T, "far_bank"), "far_bank")
    # cool moon fill
    k.sun(azimuth=200, elevation=40, color=(0.55, 0.8, 0.8), strength=1.2)
    k.light("POINT", (-2.0, -4.6, 1.6), color=(1.0, 0.75, 0.45), energy=150, size=0.3)
    k.camera(tuple(cam), (0.0, 1.5, 0.5), lens=30)
    k.post(kuwahara=5, bloom=0.7, bloom_threshold=0.8, saturation=1.1, contrast=6, vignette=0.3, grain=0.02)
# Kunti is built from primitives (no female rig); the two figures are tiny at the lower left, as the overhead reel framing asks
