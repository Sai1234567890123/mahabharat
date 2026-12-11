"""REF-0016 rebuild (9:16), first half only: slow elevated three-quarter aerial push-in over the dark tiled roofs of a
Kerala-style palace at golden hour; Krishna and Arjuna stand tiny on the main roof ridge, crimson banners lift in the
breeze, autumn leaves drift past, and the low sun flares over misty blue ridges behind. Shallow miniature DoF.
The reel's second-half neon glitch is ignored, as its research note says."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Golden-hour push-in over the palace roofs"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two tiny figures standing on the roof ridge", src="start_beats", tags=["figures"], min=0.0015),
    dict(item="Dark slate tiled temple / palace roofs", src="start_beats / blender_tasks", tags=["roofs"], min=0.2),
    dict(item="Misty mountain ridges behind", src="start_beats / blender_tasks (mist plane layers)", tags=["mountains"], min=0.06),
    dict(item="Crimson banners on the roofs", src="palette / blender_tasks", tags=["flags"], min=0.004),
    dict(item="Drifting autumn leaves", src="vfx_elements", tags=["leaves"], min=0.002),
    dict(item="Elevated aerial three-quarter angle looking down", src="camera_angle", cam=dict(pitch_max=-8, lens_max=60)),
    dict(item="Warm backlit golden-hour sun flaring over the ridge, cool slate shadows on the tiles", src="lighting", visual=True),
    dict(item="Amber-gold sunset, desaturated slate tiles, autumn crimson; soft miniature-diorama look", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: warm amber haze backlights the scene and the slate roofs take cool soft shadows, but the low sun shows as a big pale disc in the sky rather than a flare over the ridge and the ridge has no raking rim light", 7: "partial: amber-gold sky, slate tiles, crimson banners and autumn trees and leaves match; the mountains are flat lilac low-poly cones and the miniature DoF look is subtle"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(16)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    sd = Vector((0.1, 1.0, 0.18)).normalized()
    k.world_sky(zenith=(0.35, 0.3, 0.32), horizon=(1.0, 0.68, 0.32), ground=(0.3, 0.2, 0.12), strength=1.2, sun_dir=sd,
                sun_color=(1.0, 0.75, 0.4), sun_glow=12.0, glow_size=0.03)
    k.sun(azimuth=174, elevation=10, color=(1.0, 0.68, 0.35), strength=4.0)
    k.light("SUN", (0, 0, 10), color=(0.45, 0.55, 0.8), energy=0.6, target=(3, 8, 0))   # cool slate fill from the sky
    k.ground(c1=(0.12, 0.1, 0.06), c2=(0.28, 0.2, 0.1), scale=0.3)

    tile = k.mat_noise("slate_tiles", (0.07, 0.08, 0.09), (0.2, 0.21, 0.22), scale=9, rough=0.6, bump=0.9)
    wall = k.mat_noise("lime_wall", (0.5, 0.42, 0.32), (0.7, 0.6, 0.45), scale=3, rough=0.85, bump=0.2)
    R = [A.hip_roof(k, (0, 0, 0), 12, 7, 5, 4.5, wall, tile, name="main_roof")]
    for j, (x, y, w, d) in enumerate(((-15, 6, 9, 6), (14, 4, 10, 6), (-6, 18, 11, 7), (9, 20, 9, 6), (-20, 24, 8, 6),
                                      (22, 22, 10, 7), (0, 34, 14, 8), (-14, -10, 8, 5), (16, -9, 8, 5))):
        R.append(A.hip_roof(k, (x, y, 0), w, d, rnd.uniform(3.5, 5), rnd.uniform(3, 4.5), wall, tile, face=rnd.choice((0, 90)),
                            name=f"roof{j}"))
    for o in R:
        k.tag(o, "roofs")
    autumn = [k.mat_noise(f"autumn{i}", c1, c2, scale=2, rough=0.9, bump=0.4) for i, (c1, c2) in enumerate(
        (((0.35, 0.06, 0.02), (0.6, 0.18, 0.04)), ((0.45, 0.2, 0.03), (0.75, 0.45, 0.08))))]
    for j in range(22):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-14, 40)
        if abs(x) < 9 and abs(y) < 7:
            continue
        r = rnd.uniform(1.5, 3)
        k.tag(k.sphere(f"tree{j}", r, (x, y, r * 0.9), rnd.choice(autumn), seg=12), "trees")

    ridge_z = 5 + 4.5 + 0.12
    for x, name in ((-0.7, "krishna_fig"), (0.7, "arjuna_fig")):
        f = k.kit("krk_pandava_archer", (x, 0, ridge_z), face=180 + (-15 if x < 0 else 15), scale=0.9)
        k.tag(f, "figures")

    crimson = k.mat("banner_crimson", (0.55, 0.03, 0.03), 0.7)
    pole = k.mat("pole", (0.12, 0.08, 0.05), 0.7)
    for j, (x, y) in enumerate(((-7.5, -4.5), (7.5, -4.5), (-7.5, 4.5), (7.5, 4.5))):
        k.tag(k.cyl(f"pole{j}", 0.05, 6, (x, y, 3.0), pole, seg=6), "poles")
        top = Vector((x, y, 8.6))
        pts = [top + Vector((0.3 * i, 0.15 * math.sin(i * 1.3 + j), -0.06 * i * i)) for i in range(6)]
        fl = k.ribbon(f"flag{j}", pts, [0.9, 0.9, 0.85, 0.8, 0.7, 0.55], crimson, up=(0, 1, 0))
        k.tag(fl, "flags")

    mm = k.mat("mist_ridge", (0.3, 0.27, 0.33), 0.9)
    for j, (yy, hh) in enumerate(((170, 22), (250, 38), (340, 55))):
        k.tag(k.mountains((0, yy), 360, hh, depth=10, m=mm, seed=j + 3, name=f"mountains{j}"), "mountains")
    k.tag(A.leaves(k, (-4, -8, 9), (8, 6, 4), n=70, size=0.18, seed=3), "leaves")
    k.tag(k.motes((0, 0, 10), (10, 10, 3), n=50, r=(0.015, 0.03), color=(1, 0.8, 0.45), strength=4, seed=2), "motes")

    k.camera((-10, -24, 17), (2, 14, 10.5), lens=40, dof_target=(0, 0, ridge_z + 0.9), fstop=1.2)
    k.post(mist=(40, 260, (1.0, 0.7, 0.42), 0.4), bloom=0.7, bloom_threshold=1.0, vignette=0.3, saturation=1.05, contrast=8)
