"""REF-0176 Cosmic lotus over the Kshira Sagara (reel 9:16, cinematic 3D fantasy slides): a giant rose-gold lotus opens
on a dark sapphire cosmic ocean veined with golden starlight; Krishna rises from its glowing pink-gold core in a
Vishwaroopa blessing pose, framed by a violet spiral galaxy, a gold horizon glow and floating worlds against black
space. Original Mahabharata staging (Bhagavad Gita Ch. 11 cosmic reveal)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna Rising From the Cosmic Lotus"
CHECKLIST = [
    dict(item="Giant rose-gold lotus, symmetrical, front on", src="start_beats / camera_angle", tags=["lotus"], min=0.08),
    dict(item="Divine figure in the emissive lotus core", src="lighting / mahabharata_application", tags=["krishna"],
         min=0.02),
    dict(item="Dark sapphire ocean veined with golden starlight", src="start_beats / vfx_elements", tags=["ocean"],
         min=0.06),
    dict(item="Spiral galaxy nebula in the sky", src="vfx_elements", tags=["galaxy"], min=0.03),
    dict(item="Floating worlds (planets)", src="start_beats", tags=["planets"], min=0.005),
    dict(item="Emissive pink-gold lotus core, golden horizon glow, cool starlight", src="lighting", visual=True),
    dict(item="Palette cosmic sapphire, nebula violet, rose-gold, celestial amber", src="palette", visual=True),
]
TARGET_CELL = (0, 5)
VISUAL = {
    5: "partial: glowing pink-gold lotus over a dark sea with gold veins and a thin gold horizon read; the galaxy was a "
       "flat cartoon spiral in preview 2 (dimmed and thinned after, unrendered). Krishna raised and scaled 1.5x "
       "(Vishwaroopa) after preview 2, checked with --check-only only",
    6: "partial: black space, sapphire sea, violet galaxy, rose-gold petals match; reel lotus petals are more "
       "translucent and veined than our sphere petals",
}


def build(k):
    import math
    import random
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.01), horizon=(0.02, 0.02, 0.06), ground=(0.0, 0.0, 0.01), strength=1.0, stars=True)
    cam = Vector((0, -6.8, 2.3))
    # sapphire ocean with golden starlight veins
    sea = k.mat_noise("sea_m", (0.003, 0.01, 0.04), (0.02, 0.05, 0.14), scale=1.5, rough=0.15, bump=0.6)
    oc = k.plane("ocean", 200, 200, (0, 0, 0), sea)
    vein = _s2.streaks(k, (0, 20, 0.03), (18, 25, 0.0), 160, (1, 0.15, 0), 3.0, (1.0, 0.7, 0.3), 6.0, seed=3,
                       name="veins", width=(0.02, 0.06), up=(0, 0, 1))
    _s2.tag_all(k, [oc, vein], "ocean")
    hz = _s2.card(k, "horizon_glow", (0, 90, 2), (160, 4), (1.0, 0.6, 0.25), strength=0.8)
    k.tag(hz, "ocean")
    # the lotus: three rings of cupped petals around a glowing core
    petal = k.mat("petal_m", (0.95, 0.55, 0.6), 0.35, emit=(1.0, 0.6, 0.6), emit_strength=0.6)
    inner = k.mat("petal_in_m", (1.0, 0.75, 0.6), 0.35, emit=(1.0, 0.75, 0.5), emit_strength=1.5)
    P = []
    for ring, (n, L, tilt, m) in enumerate([(14, 3.2, 58, petal), (12, 2.6, 38, petal), (10, 2.0, 16, inner)]):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(f"petal{ring}_{i}", 1.0, (0, 0, 0), m, seg=16, scale=(0.34 * L / 2, 0.16, L / 2))
            p.rotation_euler = (math.radians(tilt), 0, a + math.pi / 2)     # lean outward along d
            d = Vector((math.cos(a), math.sin(a), 0))
            p.location = tuple(d * (0.6 + L * 0.45 * math.sin(math.radians(tilt))) + Vector((0, 0, 0.6 + L * 0.4 * math.cos(math.radians(tilt)))))
            P.append(p)
    _s2.tag_all(k, P, "lotus")
    core = k.sphere("core_glow", 1.0, (0, 0.3, 1.5), k.glow_falloff("core_m", (1.0, 0.7, 0.4), 2.0, 1.5))
    k.tag(core, "lotus")
    k.light("POINT", (0, -0.5, 2.2), color=(1.0, 0.7, 0.45), energy=1500, size=1.0)
    k.hero("krishna", (0, 0, 1.2), face=0, pose_name="levitate", scale=1.5, tag_name="krishna")
    k.light("AREA", (0, -5, 4), color=(0.7, 0.75, 1.0), energy=300, size=4, target=(0, 0, 1.5))
    # violet spiral galaxy and floating worlds
    gx = _s2.spiral(k, (-4, 60, 30), 14, tuple(cam), color=(0.5, 0.35, 1.0), core=(1.0, 0.85, 0.7), arms=4,
                    strength=0.35, turns=1.6, width=0.07, name="galaxy", core_r=0.12)
    k.tag(gx, "galaxy")
    rnd = random.Random(4)
    pm = [k.mat("planet_a", (0.5, 0.45, 0.6), 0.6), k.mat("planet_b", (0.7, 0.5, 0.3), 0.6)]
    PL = [k.sphere(f"planet{i}", r, loc, pm[i % 2], seg=32)
          for i, (r, loc) in enumerate([(2.0, (9, 45, 14)), (0.9, (-7, 30, 10)), (0.5, (5, 18, 8)), (3.5, (-14, 70, 30))])]
    _s2.tag_all(k, PL, "planets")
    k.sun(azimuth=170, elevation=6, color=(1.0, 0.75, 0.45), strength=1.5)
    k.motes((0, 4, 4), (6, 4, 4), n=80, r=(0.01, 0.03), color=(1.0, 0.8, 0.5), strength=10, seed=rnd.randint(0, 99))
    k.camera(tuple(cam), (0, 0, 3.1), lens=30)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.35, contrast=8, saturation=1.1)
