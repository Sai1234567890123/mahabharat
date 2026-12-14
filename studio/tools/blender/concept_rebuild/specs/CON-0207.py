"""CON-0207 Wide frame-within-a-frame path shot: dark overhanging tree canopy and wooden gate framing misty sunset pasture."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Forest Gate & Misty Sunset Pasture Trail"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Overhanging dark tree canopy silhouettes framing top and sides", src="description / lighting", tags=["canopy"], min=0.18, where="edges"),
    dict(item="Rustic weathered wooden gate framing the trail mid-ground", src="description / camera", tags=["gate"], min=0.02),
    dict(item="Damp rocky gravel trail leading toward the misty sunset pasture", src="description / palette", tags=["trail"], min=0.18, where="bottom"),
    dict(item="Lone distant figure standing out in the misty sunset pasture", src="description / camera", tags=["figure"], min=0.002),
    dict(item="Eye-level static framed landscape vista", src="camera", cam=dict(lens_max=40)),
    dict(item="Strong golden sunset backlight behind trees balanced with soft overcast shadow fill", src="lighting", visual=True),
    dict(item="Serene photorealistic Cycles look with low-lying valley mist and crisp silhouette framing", src="style / palette", visual=True),
]
VISUAL = {
    5: "pass: low golden sunset haze behind the lone figure and gate, black-green canopy frame, peach and lavender cloud banks over slate hills, and a cool fill keeping the grassy banks and wet trail rocks readable; the sun is a soft glow, not a crisp disc",
    6: "partial: crisp tree-and-gate silhouette framing, a wet gravel trail catching the sky and sage meadow mist read serene and close to photographic; the overhead canopy is a few smooth blobs and the clouds are flat painted masses rather than real HDRI cloud detail",
}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(207)
    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.30, 0.30, 0.50), horizon=(0.95, 0.60, 0.36), ground=(0.06, 0.08, 0.06),
                strength=0.85, sun_dir=(0, 1, 0.07), sun_color=(1.0, 0.70, 0.32), sun_glow=0.8, glow_size=0.008)

    import _agent1 as a1
    import _agent2 as A
    # Damp rocky slate-gravel trail between grassy banks, sage meadow beyond
    trail_m = k.mat_noise("wet_gravel", (0.05, 0.05, 0.055), (0.13, 0.13, 0.135), scale=6.0, rough=0.45, bump=0.7)
    bank_m = k.mat_noise("forest_bank", (0.025, 0.045, 0.025), (0.07, 0.10, 0.05), scale=2.0, rough=0.9, bump=0.45)
    meadow_m = k.mat_noise("misty_meadow", (0.20, 0.27, 0.16), (0.32, 0.38, 0.22), scale=0.8, rough=0.9)
    grass_m = k.mat_noise("bank_grass", (0.03, 0.06, 0.03), (0.10, 0.15, 0.06), scale=1.0, rough=0.8)
    rock_m = k.mat_noise("trail_rock", (0.07, 0.07, 0.075), (0.18, 0.18, 0.17), scale=3.0, rough=0.55, bump=0.6)

    k.tag(k.plane("pasture_floor", 240, 240, (0, 60, -0.05), meadow_m), "trail")
    k.tag(k.ribbon("gravel_trail", [(0, -4, 0.02), (0.1, 4, 0.02), (-0.1, 10, 0.02), (0.2, 18, 0.02)],
                   [3.0, 2.6, 2.2, 1.8], trail_m, up=(0, 0, 1)), "trail")
    for side in (-1, 1):
        k.tag(k.grass((side * 3.4, 2.5), (1.9, 6.5), n=2500, h=(0.25, 0.7), m=grass_m, seed=207 + side, name=f"bank_grass{side}"),
              "trail")
        k.tag(k.box(f"bank_{side}", (4.0, 14.0, 0.5), (side * 4.0, 2.5, 0.0), bank_m), "trail")
    for j in range(14):
        x = rnd.choice((-1, 1)) * rnd.uniform(0.9, 1.6)
        k.tag(a1.boulder(k, (x, rnd.uniform(-2.5, 7.0), 0.0), (rnd.uniform(0.12, 0.32), rnd.uniform(0.12, 0.3), rnd.uniform(0.08, 0.2)),
                         rock_m, seed=j, name=f"trail_rock{j}"), "trail")

    # far slate hills, peach and lavender sunset cloud banks, low sage mist over the pasture
    hill_m = k.mat("far_hills", (0.20, 0.20, 0.27), rough=0.95)
    for j, (x, sx) in enumerate(((-40, 30), (0, 26), (38, 32))):
        a1.boulder(k, (x, 110.0 + j * 8, -6.0), (sx, 10, 11), hill_m, seed=70 + j, name=f"hill{j}")
    A.cloud_bank((-30.0, 160.0, 34.0), (40.0, 6.0, 4.0), n=9, r=(6, 12), seed=207, squash=0.35, disp=2.0,
                 m=k.mat("cloud_lav", (0.40, 0.38, 0.55), rough=1.0, emit=(0.40, 0.36, 0.55), emit_strength=0.5))
    A.cloud_bank((35.0, 170.0, 26.0), (40.0, 6.0, 3.0), n=9, r=(5, 10), seed=208, squash=0.35, disp=2.0,
                 m=k.mat("cloud_peach", (0.95, 0.62, 0.48), rough=1.0, emit=(0.95, 0.60, 0.45), emit_strength=0.7))
    A.haze_card("meadow_mist", (0.0, 45.0, 0.6), (120.0, 60.0), color=(0.78, 0.80, 0.70), alpha=0.18, rot=(0, 0, 0), strength=0.6)

    # Overhanging dark tree canopy framing top, left, and right
    bark_d = k.mat("dark_bark", (0.02, 0.025, 0.02), rough=0.9)
    leaf_d = k.mat_noise("dark_canopy", (0.012, 0.03, 0.016), (0.03, 0.06, 0.03), scale=3.0, rough=0.85, bump=0.6)
    for tx, ty, sd in ((-3.2, 2.5, 1), (3.4, 3.2, 2), (-4.2, 6.2, 3), (4.0, 6.6, 4)):
        tr, lf = k.tree((tx, ty, 0), h=5.0, trunk_r=0.4, canopy_r=3.4, bark=bark_d, leaf=leaf_d, seed=sd, name=f"ftree_{sd}")
        k.tag(tr, "canopy"); k.tag(lf, "canopy")
    # Overarching bough frame across top
    for i, bx in enumerate((-3.0, -1.6, -0.2, 1.3, 2.8)):
        ov = k.sphere(f"overhang_{i}", 1.6, (bx, 2.4 + (i % 2) * 0.6, 3.75 + abs(bx) * 0.12), leaf_d, seg=12,
                      scale=(1.3, 0.9, 0.55))
        k.tag(ov, "canopy")
    for fx, fy, rz in ((-2.1, 0.8, -25), (2.2, 1.2, 25), (-2.4, 4.2, -15), (2.3, 4.6, 15)):
        k.tag(k.fern_card((fx, fy, 0.25), size=1.4, m=leaf_d, rot=(78, 0, rz), seed=abs(int(fx * 10)), name=f"cfern_{fx}"), "canopy")

    # Rustic weathered wooden gate at y=7.5 framing the open pasture
    wood_g = k.mat_noise("gate_wood", (0.09, 0.065, 0.045), (0.18, 0.13, 0.08), scale=5.0, rough=0.88, bump=0.4)
    gate_parts = [
        k.cyl("gpost_L", 0.12, 1.85, (-1.65, 7.5, 0), wood_g, seg=10),
        k.cyl("gpost_R", 0.12, 1.85, (1.65, 7.5, 0), wood_g, seg=10),
        k.box("g_rail_L1", (2.8, 0.1, 0.12), (-3.05, 7.5, 1.15), wood_g, rot=(0, 3, 0)),
        k.box("g_rail_L2", (2.8, 0.1, 0.12), (-3.05, 7.5, 0.6), wood_g, rot=(0, -2, 0)),
        k.box("g_rail_R1", (2.8, 0.1, 0.12), (3.05, 7.5, 1.15), wood_g, rot=(0, -3, 0)),
        k.box("g_rail_R2", (2.8, 0.1, 0.12), (3.05, 7.5, 0.6), wood_g, rot=(0, 2, 0)),
        k.cyl("gpost_L2", 0.1, 1.4, (-4.4, 7.5, 0), wood_g, seg=8),
        k.cyl("gpost_R2", 0.1, 1.4, (4.4, 7.5, 0), wood_g, seg=8),
        k.box("g_leaf_L", (1.45, 0.08, 0.10), (-1.05, 7.9, 1.05), wood_g, rot=(0, 0, 28)),
        k.box("g_leaf_L2", (1.45, 0.08, 0.10), (-1.05, 7.9, 0.55), wood_g, rot=(0, 0, 28)),
        k.box("g_leaf_R", (1.45, 0.08, 0.10), (1.05, 8.05, 1.05), wood_g, rot=(0, 0, -34)),
        k.box("g_leaf_R2", (1.45, 0.08, 0.10), (1.05, 8.05, 0.55), wood_g, rot=(0, 0, -34)),
    ]
    for o in gate_parts:
        k.tag(o, "gate")

    # Lone distant figure on misty sunset pasture
    sil = k.silhouette_mat("distant_sil", (0.04, 0.04, 0.05))
    fig = k.hero("arjuna", (0.15, 15.5, 0.0), face=180, pose_name="stand", scale=1.05, tag_name="figure", silhouette=sil)
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Golden sunset backlight + soft overcast shadow fill
    k.sun(azimuth=178, elevation=9, color=(1.0, 0.68, 0.34), strength=5.2, angle=4.0)
    k.light("AREA", (0.0, -2.5, 3.0), color=(0.55, 0.65, 0.85), energy=320, size=5.0, target=(0, 3, 0.3)).visible_camera = False

    k.camera((0.0, -3.5, 1.45), (0.0, 10.0, 1.65), lens=32)
    k.post(mist=(12, 120, (0.86, 0.66, 0.50), 0.22), bloom=0.45, bloom_threshold=0.9, contrast=10, vignette=0.3)
