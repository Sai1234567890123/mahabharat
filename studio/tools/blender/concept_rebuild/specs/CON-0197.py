"""CON-0197 OTS aerial rider POV wide shot: flying winged mount overlooking winding river valley and hilltop citadel."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Aerial Winged-Mount Rider POV Over River Valley"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Harnessed flying winged mount neck and wings in lower OTS foreground", src="description / camera", tags=["mount"], min=0.06, where="lower_third"),
    dict(item="Aerial rider seated gripping harness reins", src="description / camera", tags=["rider"], min=0.03),
    dict(item="Distant limestone hilltop citadel overlooking valley", src="description / palette", tags=["citadel"], min=0.006),
    dict(item="Lush emerald valley hills and winding teal river far below", src="description / lighting", tags=["valley"], min=0.25),
    dict(item="Wide handheld aerial banking POV framing", src="camera", cam=dict(lens_max=28)),
    dict(item="Misty golden-hour morning sun grazing emerald hills and hazy slate valley", src="lighting", visual=True),
    dict(item="Sweeping epic fantasy aerial look with valley haze and leather-bronze scales", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _dragon_mount(k, scale_m, wing_m, leather_m):
    parts = [
        k.sphere("mt_body", 0.55, (0, 0.3, -0.35), scale_m, seg=16, scale=(0.8, 1.8, 0.75)),
        k.cyl("mt_neck", 0.32, 1.5, (0, 1.0, -0.15), scale_m, seg=14, r2=0.22, rot=(-62, 0, 0)),
        k.sphere("mt_head", 0.28, (0, 2.35, 0.55), scale_m, seg=14, scale=(0.75, 1.4, 0.7)),
        k.cyl("mt_hornL", 0.04, 0.45, (-0.14, 2.45, 0.72), leather_m, seg=8, r2=0.01, rot=(45, -25, 0)),
        k.cyl("mt_hornR", 0.04, 0.45, (0.14, 2.45, 0.72), leather_m, seg=8, r2=0.01, rot=(45, 25, 0)),
        k.torus("mt_collar", 0.30, 0.05, (0, 1.15, 0.05), leather_m, rot=(28, 0, 0), seg=24, minor=8),
    ]
    for side in (-1, 1):
        pts = [(side * 0.35, 0.55, -0.1), (side * 1.65, 0.7, 0.42), (side * 3.1, 0.35, 0.25), (side * 4.2, -0.15, -0.05)]
        parts.append(k.ribbon(f"mt_wing_{side}", pts, [0.85, 1.15, 0.85, 0.25], wing_m, up=(0, 0, 1)))
        parts.append(k.cyl(f"mt_spar_{side}", 0.055, 3.8, (side * 0.35, 0.65, -0.05), scale_m, seg=8,
                           rot=(82, side * -82, 0)))
    return k.join(parts, "mount")


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.24, 0.45, 0.72), horizon=(0.82, 0.76, 0.62), ground=(0.12, 0.18, 0.14),
                strength=0.95, sun_dir=(-0.6, 0.8, 0.25), sun_color=(1.0, 0.86, 0.60), sun_glow=1.4, glow_size=0.22)

    # Lush emerald hills, winding river valley, and distant hazy ridges
    hill_m = k.mat_noise("emerald_hills", (0.06, 0.14, 0.06), (0.15, 0.26, 0.10), scale=0.08, rough=0.88, bump=0.4)
    ridge_m = k.mat_noise("slate_ridge", (0.14, 0.18, 0.24), (0.24, 0.28, 0.34), scale=0.05, rough=0.92, bump=0.3)
    river_m = k.mat("river_teal", (0.06, 0.26, 0.28), rough=0.08, spec=0.95)

    v_floor = k.plane("valley_floor", 320, 320, (0, 80, -18), hill_m)
    river = k.ribbon("river", [(-28, 12, -17.6), (-8, 28, -17.6), (6, 48, -17.6), (-4, 72, -17.6), (14, 110, -17.6)],
                     [4.5, 5.2, 5.8, 6.2, 7.0], river_m, up=(0, 0, 1))
    h1 = k.mountains((-32, 46, -18), 75, 16, depth=24, m=hill_m, seed=3, name="hills_L")
    h2 = k.mountains((34, 54, -18), 80, 18, depth=26, m=hill_m, seed=5, name="hills_R")
    far = k.mountains((0, 130, -18), 260, 34, depth=40, m=ridge_m, seed=8, name="far_mts")
    for o in (v_floor, river, h1, h2, far):
        k.tag(o, "valley")

    # Distant hilltop limestone citadel overlooking the river bend
    lime = k.mat_noise("citadel_stone", (0.52, 0.48, 0.40), (0.68, 0.62, 0.52), scale=0.5, rough=0.75, bump=0.2)
    bluff = k.cyl("citadel_bluff", 10.0, 13.5, (4.5, 58.0, -18.0), hill_m, seg=12, r2=6.5)
    cit_keep = k.spire((4.5, 58.0, -4.5), h=11.0, r=2.8, m=lime, tiers=6, name="citadel_spire")
    cit_wall = k.city_blocks((4.5, 58.0, -4.5), (4.5, 4.5), n=12, h=(2.2, 4.8), m=lime, seed=4, name="citadel_town")
    for o in (bluff, cit_keep, cit_wall):
        k.tag(o, "citadel")

    # Foreground harnessed dragon/Garuda mount + aerial rider
    scale_m = k.mat_noise("dragon_scale", (0.12, 0.08, 0.05), (0.24, 0.16, 0.09), scale=6.0, rough=0.45, metal=0.3, bump=0.4)
    wing_m = k.mat("wing_membrane", (0.18, 0.11, 0.07), rough=0.65)
    leather_m = k.mat("harness_leather", (0.10, 0.05, 0.025), rough=0.5)
    mount = _dragon_mount(k, scale_m, wing_m, leather_m)
    k.tag(mount, "mount")

    rider = k.hero("krishna", (0.0, 0.2, -0.08), face=175, pose_name="braced", scale=0.88, tag_name="rider")
    rider.turn("chest", "X", 18, keep=True)
    rider.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Soft golden morning sun from upper-left
    k.sun(azimuth=-48, elevation=24, color=(1.0, 0.88, 0.66), strength=4.2, angle=4.0)
    k.light("AREA", (-4.0, -2.0, 5.0), color=(0.85, 0.92, 1.0), energy=400, size=4.0, target=(0.0, 0.5, 0.5))

    k.camera((0.45, -1.65, 1.85), (1.2, 40.0, -2.5), lens=24, roll=-6)
    k.post(mist=(28, 150, (0.68, 0.74, 0.78), 0.55), bloom=0.35, bloom_threshold=0.9, contrast=6, vignette=0.2)
