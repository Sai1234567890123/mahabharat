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
VISUAL = {5: "partial: strong warm backlight behind the black-green canopy frame with a soft cool fill keeping the gravel trail readable; the sun itself is a pale haze glow, not a golden disc, and the sky has no peach/lavender cloud detail", 6: "partial: crisp silhouette framing of canopy, gate and lone figure with horizon mist reads serene, but the gate fences and trail banks are plain boxes and the sage meadow is lost in the haze, so it is not yet photographic"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(207)
    k.render_setup(samples=20, style="photoreal", exposure=-0.15)
    k.world_sky(zenith=(0.24, 0.25, 0.42), horizon=(0.94, 0.58, 0.36), ground=(0.06, 0.08, 0.06),
                strength=0.95, sun_dir=(0, 1, 0.09), sun_color=(1.0, 0.72, 0.38), sun_glow=0.7, glow_size=0.012)

    # Damp rocky slate-gravel trail + meadow banks
    trail_m = k.mat_noise("wet_gravel", (0.04, 0.045, 0.05), (0.11, 0.11, 0.115), scale=4.0, rough=0.62, bump=0.55)
    bank_m = k.mat_noise("forest_bank", (0.03, 0.055, 0.03), (0.08, 0.12, 0.06), scale=2.0, rough=0.9, bump=0.45)
    meadow_m = k.mat_noise("misty_meadow", (0.10, 0.16, 0.08), (0.20, 0.26, 0.12), scale=0.8, rough=0.9)

    k.tag(k.plane("pasture_floor", 240, 240, (0, 60, -0.05), meadow_m), "trail")
    k.tag(k.ribbon("gravel_trail", [(0, -4, 0.02), (0.1, 4, 0.02), (-0.1, 10, 0.02), (0.2, 18, 0.02)],
                   [3.4, 2.8, 2.4, 2.2], trail_m, up=(0, 0, 1)), "trail")
    for side in (-1, 1):
        b = k.box(f"bank_{side}", (6.5, 16, 1.2), (side * 4.8, 3.0, -0.15), bank_m)
        k.tag(b, "trail")

    # Overhanging dark tree canopy framing top, left, and right
    bark_d = k.mat("dark_bark", (0.02, 0.025, 0.02), rough=0.9)
    leaf_d = k.mat("dark_canopy", (0.015, 0.035, 0.02), rough=0.85)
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
        k.box("g_fence_L", (2.8, 0.12, 1.25), (-3.05, 7.5, 0.7), wood_g),
        k.box("g_fence_R", (2.8, 0.12, 1.25), (3.05, 7.5, 0.7), wood_g),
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
    k.light("AREA", (0.0, -2.5, 3.0), color=(0.55, 0.65, 0.85), energy=120, size=4.0, target=(0, 5, 1))

    k.camera((0.0, -3.5, 1.45), (0.0, 10.0, 1.65), lens=32)
    k.post(mist=(8, 60, (0.84, 0.66, 0.5), 0.42), bloom=0.65, bloom_threshold=0.82, contrast=8, vignette=0.35)
