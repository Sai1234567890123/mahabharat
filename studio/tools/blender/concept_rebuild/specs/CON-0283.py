"""CON-0283 Surreal macro POV dive inside Krishna's mouth to reveal the cosmos: extreme wide tunnel POV framed by
warm cel-shaded lips and teeth receding into pitch-black abyssal space toward a radiant golden-amber cosmic core star,
surrounded by stardust galaxies and flanked by bold vermilion-crimson graphic bumper bars."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Cosmic Mouth POV Dive: Radiant Golden Core in Abyssal Void"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warm cel-shaded macro lips and teeth framing the tunnel edges", src="original_shot_description / lighting_plan", tags=["mouth"], min=0.22, where="edges"),
    dict(item="Radiant golden-amber cosmic orb and solar halo centered in the void", src="original_shot_description / lighting_plan", tags=["cosmic_orb"], min=0.015, where="center"),
    dict(item="Abyssal cosmic stardust and spiral galaxies inside the mouth", src="story_purpose / style", tags=["stardust"], min=0.01),
    dict(item="Bold vermilion-crimson editorial framing strips along the sides", src="original_shot_description / lighting_plan", tags=["crimson_frame"], min=0.04, where="edges"),
    dict(item="Wide surreal tunnel zoom POV camera", src="camera_plan", cam=dict(lens_max=30)),
    dict(item="Soft warm cel-shaded flesh tones converging into pitch-black cosmos with radiant gold core and vermilion accents", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(283)
    k.render_setup(samples=18, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.002, 0.002, 0.004), horizon=(0.006, 0.003, 0.006), ground=(0.001, 0.001, 0.002),
                strength=0.8, stars=3.0, star_color=(1.0, 0.92, 0.78))
    cam = Vector((0.0, -3.2, 0.0))
    # macro lips, teeth, and dark interior tunnel walls framing the POV
    lip_m = k.mat("cel_lip", (0.76, 0.34, 0.28), rough=0.45)
    inner_m = k.mat("abyss_throat", (0.08, 0.02, 0.03), rough=0.8)
    tooth_m = k.mat("ivory_tooth", (0.9, 0.86, 0.78), rough=0.35)
    mouth = [
        k.torus("upper_lip", 1.85, 0.42, (0.0, -0.6, 1.38), lip_m, rot=(82, 0, 0), seg=48, minor=14, scale=(1.55, 1.0, 0.65)),
        k.torus("lower_lip", 1.85, 0.42, (0.0, -0.6, -1.38), lip_m, rot=(98, 0, 0), seg=48, minor=14, scale=(1.55, 1.0, 0.65)),
        k.torus("throat_ring1", 2.2, 0.55, (0.0, 1.8, 0.0), inner_m, rot=(90, 0, 0), seg=48, minor=12, scale=(1.35, 1.0, 1.0)),
        k.torus("throat_ring2", 2.6, 0.65, (0.0, 4.5, 0.0), inner_m, rot=(90, 0, 0), seg=48, minor=12, scale=(1.35, 1.0, 1.0)),
    ]
    for i in range(-4, 5):
        tx = i * 0.36
        mouth.append(k.box(f"u_tooth{i}", (0.28, 0.22, 0.26), (tx, -0.05, 0.96 + abs(tx) * 0.08), tooth_m))
        mouth.append(k.box(f"l_tooth{i}", (0.28, 0.22, 0.24), (tx, -0.05, -0.96 - abs(tx) * 0.08), tooth_m))
    for o in mouth:
        k.tag(o, "mouth")
    # radiant golden-amber cosmic core orb at center
    orb_pos = (0.0, 14.0, 0.0)
    orb_m = k.emission("golden_cosmos", (1.0, 0.76, 0.2), 18.0)
    orb = [
        k.sphere("core_star", 0.95, orb_pos, orb_m, seg=24),
        k.halo(orb_pos, 2.8, color=(1.0, 0.72, 0.18), strength=10.0, face_to=cam, rings=3, rays=12, name="core_halo"),
    ]
    for o in orb:
        o.visible_shadow = False
        k.tag(o, "cosmic_orb")
    # swirling cosmic stardust & distant galaxies inside the abyss
    sd = [
        a4.spiral_galaxy(k, (-2.6, 15.5, 1.6), 2.4, cam, color=(0.55, 0.35, 1.0), core=(1.0, 0.85, 0.5), strength=3.0, name="gal_1"),
        a4.spiral_galaxy(k, (2.8, 16.0, -1.4), 2.2, cam, color=(0.25, 0.75, 1.0), core=(1.0, 0.8, 0.45), strength=2.8, name="gal_2"),
        k.motes((0.0, 9.0, 0.0), (3.5, 5.0, 2.4), n=220, r=(0.015, 0.045), color=(1.0, 0.84, 0.42), strength=10.0, seed=283),
    ]
    for o in sd:
        o.visible_shadow = False
        k.tag(o, "stardust")
    # bold vermilion-crimson graphic bumper bars on left and right edges
    ver_m = k.emission("vermilion_card", (0.85, 0.06, 0.05), 1.8)
    cf = [
        k.box("bumper_l", (0.55, 0.05, 5.0), (-3.1, 0.6, 0.0), ver_m),
        k.box("bumper_r", (0.55, 0.05, 5.0), (3.1, 0.6, 0.0), ver_m),
    ]
    for o in cf:
        o.visible_shadow = False
        k.tag(o, "crimson_frame")
    k.light("POINT", (0.0, 10.0, 0.0), color=(1.0, 0.76, 0.28), energy=5000, size=1.0)
    k.light("AREA", (0.0, -2.5, 0.5), color=(1.0, 0.8, 0.72), energy=85, size=2.0, target=(0.0, -0.4, 0.0))
    k.camera(tuple(cam), (0.0, 14.0, 0.0), lens=24)
    k.post(posterize=10, ink=0.55, bloom=0.75, bloom_threshold=1.0, vignette=0.45, contrast=14, saturation=1.15)
