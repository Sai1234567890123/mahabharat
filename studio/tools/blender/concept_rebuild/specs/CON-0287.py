"""CON-0287 Stylized cosmic mythological prologue (Ganga descent / Brahma-Vishnu lotus genesis): wide 2D-inked 3D
cosmic tableau contrasting a monumental blooming rose-pink lotus against a tiny levitating meditating figure, an
emissive golden-solar core radiating upward from the lotus heart into deep cosmic obsidian-violet space."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Primordial Cosmic Lotus: Monumental Blossom & Tiny Meditating Deity"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Monumental blooming rose-pink lotus with layered petals filling the lower half", src="original_shot_description / lighting_plan", tags=["lotus"], min=0.18, where="bottom"),
    dict(item="Tiny meditating figure levitating serenely above the lotus core", src="original_shot_description", tags=["deity"], min=0.004, where="center"),
    dict(item="Emissive golden-solar core and light shafts radiating out of the lotus", src="lighting_plan", tags=["solar_core"], min=0.03),
    dict(item="Deep cosmic obsidian-violet nebula and golden stardust", src="lighting_plan", tags=["nebula"], min=0.04),
    dict(item="Wide floating cosmic drift framing", src="camera_plan", cam=dict(lens_max=32)),
    dict(item="Golden-solar underglow against deep obsidian-violet nebula and luminous rose-pink lotus petals with crisp ink outlines", src="lighting_plan / style", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(287)
    k.render_setup(samples=18, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.008, 0.004, 0.03), horizon=(0.04, 0.015, 0.09), ground=(0.005, 0.002, 0.02),
                strength=1.0, stars=3.4, star_color=(1.0, 0.9, 0.78))
    cam = Vector((0.0, -14.5, 3.6))
    # cosmic obsidian-violet nebula discs & golden stardust embers
    neb = [
        k.disc("neb_violet", 15.0, (0, 14.0, 6.0), a4.soft_glow("neb_v", (0.28, 0.08, 0.62), 1.8, 1.8, noise=0.7), rot=(90, 0, 0)),
        k.disc("neb_indigo", 13.0, (-6.0, 12.0, 8.0), a4.soft_glow("neb_i", (0.12, 0.16, 0.65), 1.5, 1.8, noise=0.65), rot=(90, 0, 0)),
        k.motes((0, 4.0, 4.5), (10, 6, 5), n=220, r=(0.02, 0.06), color=(1.0, 0.82, 0.38), strength=8.0, seed=287),
    ]
    for o in neb:
        o.visible_shadow = False
        k.tag(o, "nebula")
    # monumental blooming rose-pink lotus (3 concentric tiers of curved petals)
    petal_outer = k.mat_noise("lotus_rose", (0.65, 0.12, 0.34), (0.95, 0.42, 0.62), scale=1.5, rough=0.45)
    petal_inner = k.mat("lotus_pink", (0.92, 0.42, 0.62), rough=0.4, emit=(0.8, 0.3, 0.5), emit_strength=0.45)
    lot = [k.sphere("lotus_pod", 1.8, (0, 0, 0.8), k.emission("gold_pod", (1.0, 0.72, 0.18), 4.0), seg=24, scale=(1.0, 1.0, 0.45))]
    for tier, (n, r, tilt, h, m) in enumerate([(10, 4.8, 62, 5.8, petal_outer),
                                               (8, 3.4, 42, 4.8, petal_inner),
                                               (6, 2.0, 24, 3.6, petal_inner)]):
        for i in range(n):
            a = 2 * math.pi * i / n + tier * 0.32
            px, py = math.cos(a) * r * 0.45, math.sin(a) * r * 0.45
            pet = k.sphere(f"petal_{tier}_{i}", 1.0, (px, py, 0.5 + tier * 0.35), m, seg=18,
                           scale=(1.45 - tier * 0.2, 0.45, h * 0.48))
            pet.rotation_euler = (math.radians(math.sin(a) * tilt), math.radians(-math.cos(a) * tilt), a)
            lot.append(pet)
    for o in lot:
        k.tag(o, "lotus")
    # emissive golden-solar core radiating upward out of the petals
    sc = [
        k.sphere("solar_heart", 1.15, (0, 0, 1.7), k.emission("saffron_core", (1.0, 0.78, 0.2), 18.0), seg=24),
        k.halo((0, 0.3, 2.2), 3.6, color=(1.0, 0.76, 0.22), strength=9.0, face_to=cam, rings=3, rays=14, name="solar_halo"),
    ]
    sc += k.light_rays((0, 0, 1.6), (0, 0, 12.0), n=10, length=12, spread=32, width=(0.45, 1.6),
                       color=(1.0, 0.8, 0.28), strength=2.2, seed=7)
    for o in sc:
        o.visible_shadow = False
        k.tag(o, "solar_core")
    # tiny levitating meditating figure dwarfed by the monumental lotus
    k.hero("krishna", (0, 0, 3.85), 0, "mudra", scale=0.72, tag_name="deity")
    k.light("POINT", (0, 0, 2.0), color=(1.0, 0.76, 0.24), energy=14000, size=1.2)
    k.light("AREA", (0, -6.0, 7.0), color=(0.55, 0.42, 0.95), energy=900, size=6.0, target=(0, 0, 3.5))
    k.camera(tuple(cam), (0.0, 0.0, 2.8), lens=26)
    k.post(posterize=10, ink=0.7, ink_color=(0.02, 0.01, 0.03), bloom=0.75, bloom_threshold=1.0,
           vignette=0.35, contrast=12, saturation=1.18)
