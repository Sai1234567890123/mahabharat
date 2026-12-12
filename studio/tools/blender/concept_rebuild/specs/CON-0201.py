"""CON-0201 Medium side-profile sky-gaze: braided auburn figure on left third gazing up at comet & white birds in pastel clouds."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Pastel Twilight Sky-Gaze & Comet Trail"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Braided auburn-haired figure in side profile on left third gazing upward", src="description / camera", tags=["figure"], min=0.04, where="left"),
    dict(item="Glowing comet/shooting star streaking across upper pastel sky", src="description / vfx", tags=["comet"], min=0.004, where="upper_half"),
    dict(item="Flock of stylized chalk-white bird silhouettes across sky", src="description / story_purpose", tags=["birds"], min=0.003),
    dict(item="Vast painted rose-lilac and coral-peach cloudscape", src="description / palette", tags=["clouds"], min=0.12),
    dict(item="Slight low-angle skyward negative-space framing", src="camera", cam=dict(lens_max=38, pitch_min=5)),
    dict(item="Soft pastel twilight peach-orange horizon glow with cream-gold rim on figure", src="lighting", visual=True),
    dict(item="Lush gouache/cel indie animation aesthetic (female figure built from primitives; no female rig)", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _sky_gazer(k, loc, skin_m, dress_m, hair_m):
    parts = [
        k.cyl("sg_skirt", 0.32, 0.92, (0, 0, 0.0), dress_m, seg=16, r2=0.15),
        k.cyl("sg_torso", 0.14, 0.42, (0, 0, 0.88), dress_m, seg=14, r2=0.12),
        k.cyl("sg_neck", 0.055, 0.14, (0, 0, 1.28), skin_m, seg=10),
        k.sphere("sg_head", 0.13, (0.04, 0, 1.48), skin_m, seg=16, scale=(1.05, 0.92, 1.1)),
        k.sphere("sg_hair_top", 0.14, (-0.02, 0, 1.50), hair_m, seg=14, scale=(1.05, 0.95, 1.05)),
        k.cyl("sg_arm", 0.045, 0.48, (0.04, -0.14, 0.85), skin_m, seg=8, rot=(15, -10, 0)),
    ]
    # Long trailing auburn braid
    for i in range(6):
        f = i / 5.0
        parts.append(k.sphere(f"sg_braid_{i}", 0.052 * (1 - 0.45 * f), (-0.14 - f * 0.24, 0.0, 1.40 - f * 0.55), hair_m, seg=10))
    g = k.join(parts, "figure")
    g.location = loc
    g.rotation_euler = (0, 0, math.radians(-12))
    return g


def build(k):
    import bpy
    rnd = random.Random(201)
    k.render_setup(samples=20, style="painterly", exposure=-0.05)
    k.world_sky(zenith=(0.42, 0.32, 0.54), horizon=(0.96, 0.62, 0.44), ground=(0.24, 0.18, 0.26),
                strength=0.95, sun_dir=(0.4, 0.9, 0.05), sun_color=(1.0, 0.78, 0.52), sun_glow=1.4, glow_size=0.3)

    # Low meadow cliff edge grounding the figure on the left third
    k.ground(size=120, c1=(0.18, 0.13, 0.16), c2=(0.30, 0.20, 0.22), scale=1.2, rough=0.9, loc=(0, 0, 0), bump=0.25)

    # Side-profile braided red-haired girl on left third looking up at the comet
    skin_m = k.mat("warm_skin", (0.76, 0.54, 0.42), rough=0.6)
    dress_m = k.mat("terracotta_skirt", (0.68, 0.22, 0.14), rough=0.72)
    hair_m = k.mat("auburn_hair", (0.48, 0.14, 0.08), rough=0.55)
    k.tag(_sky_gazer(k, (-1.65, 0.0, 0.0), skin_m, dress_m, hair_m), "figure")

    # Vast pastel painted clouds (coral-peach & chalk-white gouache highlights)
    cl_peach = k.mat("cloud_peach", (0.94, 0.66, 0.56), rough=0.9, emit=(0.9, 0.58, 0.45), emit_strength=0.35)
    cl_white = k.mat("cloud_chalk", (0.98, 0.92, 0.88), rough=0.9, emit=(0.95, 0.88, 0.82), emit_strength=0.45)
    for i in range(14):
        cx = rnd.uniform(-2.0, 14.0)
        cy = rnd.uniform(16.0, 26.0)
        cz = rnd.uniform(1.8, 9.5)
        c = k.sphere(f"pcloud_{i}", rnd.uniform(1.4, 2.8), (cx, cy, cz), cl_peach if i % 2 == 0 else cl_white,
                     seg=12, scale=(2.2, 0.5, 0.7))
        c.visible_shadow = False
        k.tag(c, "clouds")

    # Flock of stylized chalk-white bird silhouettes arcing across sky
    bird_m = k.emission("white_bird", (0.98, 0.96, 0.94), 1.8)
    for i in range(18):
        bx = rnd.uniform(-0.5, 8.5)
        by = rnd.uniform(10.0, 16.0)
        bz = rnd.uniform(2.8, 7.2)
        s = rnd.uniform(0.14, 0.26)
        b = k.ribbon(f"bird_{i}", [(bx - s, by, bz + s * 0.3), (bx, by, bz), (bx + s, by, bz + s * 0.3)],
                     [0.01, 0.045, 0.01], bird_m, up=(0, -1, 0))
        b.visible_shadow = False
        k.tag(b, "birds")

    # Delicate glowing comet / shooting star streaking diagonally across upper sky
    comet_head = k.halo((4.6, 14.0, 6.6), 0.38, (1.0, 0.95, 0.78), strength=14.0, face_to=(-0.2, -4.2, 1.05), rings=1, rays=6, name="comet_head")
    comet_tail = k.ribbon("comet_tail", [(4.6, 14.0, 6.6), (2.2, 14.2, 5.8), (-0.4, 14.4, 5.1)],
                          [0.18, 0.08, 0.008], k.glow_falloff("comet_m", (1.0, 0.92, 0.72), 10.0, 1.2), up=(0, -1, 0))
    for o in (comet_head, comet_tail):
        o.visible_shadow = False
        k.tag(o, "comet")

    # Soft peach-orange horizon bloom illuminating upturned face
    k.sun(azimuth=145, elevation=10, color=(1.0, 0.75, 0.48), strength=3.2, angle=8.0)
    k.light("AREA", (2.5, -1.5, 2.0), color=(1.0, 0.76, 0.52), energy=260, size=3.0, target=(-1.65, 0.0, 1.4))

    k.camera((-0.2, -4.2, 1.05), (0.45, 2.0, 2.25), lens=32)
    k.post(mist=(16, 80, (0.90, 0.62, 0.56), 0.35), bloom=0.55, bloom_threshold=0.82, kuwahara=4, ink=0.45,
           ink_color=(0.35, 0.22, 0.26), contrast=4, saturation=1.1, vignette=0.18)
