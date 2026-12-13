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
    5: "pass: warm golden glow low behind the lone figure backlights the gate and rails while the black-green canopy frame stays deep and a soft cool fill keeps the damp trail readable",
    6: "partial: crisp frame-within-a-frame silhouettes, peach and slate-lavender cloud banks and low valley haze read serene, but tree trunks and banks are blocky and the meadow is mostly lost in the haze, so it is not truly photographic",
}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(207)
    k.render_setup(samples=20, style="photoreal", exposure=-0.15)
    k.world_sky(zenith=(0.24, 0.25, 0.42), horizon=(0.94, 0.58, 0.36), ground=(0.06, 0.08, 0.06),
                strength=0.95, sun_dir=(0, 1, 0.09), sun_color=(1.0, 0.72, 0.38), sun_glow=1.2, glow_size=0.008)

    # Damp rocky slate-gravel trail + meadow banks
    trail_m = k.mat_noise("wet_gravel", (0.04, 0.045, 0.05), (0.11, 0.11, 0.115), scale=4.0, rough=0.62, bump=0.55)
    bank_m = k.mat_noise("forest_bank", (0.03, 0.055, 0.03), (0.08, 0.12, 0.06), scale=2.0, rough=0.9, bump=0.45)
    meadow_m = k.mat_noise("misty_meadow", (0.16, 0.22, 0.12), (0.28, 0.34, 0.18), scale=0.8, rough=0.9)

    k.tag(k.plane("pasture_floor", 240, 240, (0, 60, -0.05), meadow_m), "trail")
    k.tag(k.ribbon("gravel_trail", [(0, -4, 0.02), (0.1, 4, 0.02), (-0.1, 10, 0.02), (0.2, 18, 0.02)],
                   [3.4, 2.8, 2.4, 2.2], trail_m, up=(0, 0, 1)), "trail")
    for side in (-1, 1):
        b = k.box(f"bank_{side}", (6.5, 16, 1.2), (side * 4.8, 3.0, -0.15), bank_m)
        k.tag(b, "trail")

    # damp stones lining the trail, grass on the banks and sage meadow grass past the gate
    import _agent3 as A3
    stone_m = k.mat_noise("damp_stone", (0.05, 0.055, 0.06), (0.16, 0.16, 0.17), scale=3.0, rough=0.45, bump=0.5)
    for side in (-1, 1):
        for o in A3.rocks(k, (side * 1.45, 2.5, 0.0), (0.25, 5.0), 9, r=(0.12, 0.3), m=stone_m, seed=70 + side, name=f"tstone{side}"):
            k.tag(o, "trail")
        g = k.grass((side * 4.2, 2.5), (2.4, 5.0), n=2500, h=(0.25, 0.6), m=k.mat("bank_grass", (0.05, 0.08, 0.035), rough=0.9),
                    seed=7 + side, name=f"bank_grass{side}")
        g.location.z = 0.44
        k.tag(g, "trail")
    k.tag(k.grass((0, 13.0), (9, 4.5), n=4000, h=(0.2, 0.5), m=k.mat("sage_grass", (0.22, 0.3, 0.15), rough=0.9), seed=17,
                  name="meadow_grass"), "trail")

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
        k.box("g_leaf_L", (1.45, 0.08, 0.10), (-1.05, 7.9, 1.05), wood_g, rot=(0, 0, 28)),
        k.box("g_leaf_L2", (1.45, 0.08, 0.10), (-1.05, 7.9, 0.55), wood_g, rot=(0, 0, 28)),
        k.box("g_leaf_R", (1.45, 0.08, 0.10), (1.05, 8.05, 1.05), wood_g, rot=(0, 0, -34)),
        k.box("g_leaf_R2", (1.45, 0.08, 0.10), (1.05, 8.05, 0.55), wood_g, rot=(0, 0, -34)),
        k.box("g_brace_L", (1.5, 0.07, 0.08), (-1.05, 7.9, 0.8), wood_g, rot=(0, 20, 28)),
        k.box("g_brace_R", (1.5, 0.07, 0.08), (1.05, 8.05, 0.8), wood_g, rot=(0, -20, -34)),
    ]
    # split-rail fences running off both sides of the gate
    for side in (-1, 1):
        for j in range(5):
            gate_parts.append(k.cyl(f"fpost_{side}_{j}", 0.07, 1.35, (side * (2.35 + j * 0.95), 7.5, 0), wood_g, seg=8))
        for zz in (0.45, 0.95, 1.28):
            gate_parts.append(k.box(f"frail_{side}_{zz}", (4.4, 0.07, 0.09), (side * 3.85, 7.45, zz), wood_g,
                                    rot=(0, 2 * side * (1 if zz > 0.9 else -1), 0)))
    for o in gate_parts:
        k.tag(o, "gate")

    # Lone distant figure on misty sunset pasture
    sil = k.silhouette_mat("distant_sil", (0.04, 0.04, 0.05))
    fig = k.hero("arjuna", (0.15, 15.5, 0.0), face=180, pose_name="stand", scale=1.05, tag_name="figure", silhouette=sil)
    fig.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Peach-amber and slate-lavender sunset cloud banks, low sage-valley mist over the pasture
    import _agent2 as A
    A.solid_clouds((0, 170, 34), (110, 10, 10), n=18, r=(8, 16), c1=(0.42, 0.4, 0.55), c2=(0.98, 0.66, 0.46), seed=207,
                   name="sunset_clouds", emit=0.9)
    for i, (yy, zz, a) in enumerate(((22, 0.7, 0.28), (34, 1.2, 0.3), (50, 1.8, 0.32))):
        A.haze_card(f"valley_mist{i}", (0, yy, zz), (90, 2.6), color=(0.95, 0.78, 0.6), alpha=a, rot=(90, 0, 0), strength=0.9)

    # Golden sunset backlight + soft overcast shadow fill
    k.sun(azimuth=178, elevation=9, color=(1.0, 0.68, 0.34), strength=5.2, angle=4.0)
    k.light("AREA", (0.0, -2.5, 3.0), color=(0.55, 0.65, 0.85), energy=120, size=4.0, target=(0, 5, 1))

    k.camera((0.0, -3.5, 1.45), (0.0, 10.0, 1.65), lens=32)
    k.post(mist=(14, 120, (0.86, 0.68, 0.52), 0.28), bloom=0.65, bloom_threshold=0.82, contrast=8, vignette=0.35)
