"""CON-0120 Vanaparva / Khandava forest clearing background painting & multi-plane depth. Hand-painted gouache/
watercolor 2D/3D hybrid: lush emerald valley, mossy boulder monoliths, foaming river rapids, distant misty karst peaks,
sunlit god-rays, and a crimson-cloaked foreground warrior dashing across the clearing."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vanaparva Forest Clearing and Multi-Plane Karst Depth"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground crimson-cloaked warrior dashing through the clearing", src="animation_requirements / palette", tags=["hero"], min=0.02),
    dict(item="Lush tropical banyan trees and foreground fern fronds", src="required_assets / style", tags=["trees"], min=0.10),
    dict(item="Mossy boulder monoliths framing the forest floor", src="original_shot_description / style", tags=["boulders"], min=0.06),
    dict(item="Foaming emerald river rapids crossing the clearing", src="style / palette", tags=["river"], min=0.03),
    dict(item="Distant cool slate-blue karst peaks wrapped in cyan mist", src="lighting_plan", tags=["peaks"], min=0.06),
    dict(item="Eye-level / slight low-angle wide multi-plane parallax framing", src="camera_plan", cam=dict(lens_max=35, z_max=2.0)),
    dict(item="Bright airy daylight with cyan depth haze, chartreuse foliage, emerald green, and crimson accent", src="lighting_plan / palette", visual=True),
]
VISUAL = {
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=0.05)
    k.world_sky(zenith=(0.24, 0.56, 0.78), horizon=(0.74, 0.9, 0.94), ground=(0.14, 0.28, 0.14), strength=1.15,
                sun_dir=(-0.3, 0.9, 0.45), sun_color=(1.0, 0.96, 0.8), sun_glow=1.6, glow_size=0.2)
    k.sun(azimuth=-140, elevation=42, color=(1.0, 0.95, 0.82), strength=4.2, angle=4.0)

    k.ground(size=350, c1=(0.12, 0.3, 0.1), c2=(0.24, 0.46, 0.14), scale=0.45, rough=0.88, bump=0.45)

    # Distant cool slate-blue karst peaks in misty cyan haze
    peak_m = k.mat_noise("karst_slate", (0.2, 0.28, 0.36), (0.34, 0.42, 0.48), scale=0.3, rough=0.9, bump=0.5)
    pk = k.mountains((0.0, 58.0, 0.0), width=110.0, height=32.0, depth=24.0, m=peak_m, seed=120, peaks=9)
    k.tag(pk, "peaks")

    # Multi-plane atmospheric cyan mist cards + sunlit god-rays
    A.haze_card("depth_mist1", (0.0, 26.0, 6.5), (75.0, 18.0), color=(0.72, 0.92, 0.96), alpha=0.26, rot=(90, 0, 0), strength=0.9)
    A.haze_card("depth_mist2", (0.0, 42.0, 10.0), (95.0, 24.0), color=(0.78, 0.94, 0.98), alpha=0.3, rot=(90, 0, 0), strength=1.0)
    k.light_rays((-12.0, 18.0, 22.0), (2.0, 4.0, 0.5), n=8, length=30, spread=9.0, width=(0.8, 2.4),
                 color=(0.95, 1.0, 0.78), strength=2.6, seed=5)

    # Lush tropical trees + foreground ferns
    bark_m = k.mat_noise("banyan_bark", (0.2, 0.14, 0.09), (0.32, 0.24, 0.15), scale=1.5, rough=0.9, bump=0.6)
    leaf_m = k.mat_noise("chartreuse_leaf", (0.14, 0.42, 0.1), (0.36, 0.62, 0.14), scale=0.8, rough=0.75, bump=0.3)
    TR = []
    for loc, h, cr, rts, sd in [
        ((-6.8, 7.5, 0), 14.0, 7.5, 16, 1),
        ((7.2, 10.0, 0), 15.0, 8.2, 18, 2),
        ((-10.5, 18.0, 0), 17.0, 9.0, 12, 3),
        ((11.0, 20.0, 0), 16.5, 8.5, 12, 4),
    ]:
        t, c = k.tree(loc, h=h, trunk_r=0.9, canopy_r=cr, bark=bark_m, leaf=leaf_m, seed=sd, roots=rts, name=f"tr_{sd}")
        TR += [t, c]
    fern_m = k.mat("fern_dark", (0.08, 0.24, 0.07), rough=0.7)
    TR.append(k.fern_card((-3.2, -3.5, -0.1), size=2.4, m=fern_m, rot=(82, 0, 18), seed=1, name="fernL"))
    TR.append(k.fern_card((3.4, -3.4, -0.1), size=2.6, m=fern_m, rot=(82, 0, -22), seed=2, name="fernR"))
    for o in TR:
        k.tag(o, "trees")

    # Mossy boulder monoliths framing the clearing
    moss_rock = k.mat_noise("mossy_rock", (0.16, 0.24, 0.14), (0.32, 0.42, 0.2), scale=0.8, rough=0.88, bump=0.6)
    BL = []
    rnd = random.Random(120)
    for bx, by, br, sc in [
        (-4.5, 3.2, 1.8, (1.4, 1.1, 0.85)), (4.8, 2.8, 2.0, (1.5, 1.2, 0.95)),
        (-8.2, 12.0, 3.2, (1.3, 1.0, 1.4)), (8.5, 14.0, 3.5, (1.4, 1.1, 1.3)),
        (-2.6, 5.2, 1.1, (1.2, 1.0, 0.7)), (2.4, 6.2, 1.2, (1.3, 0.9, 0.75)),
    ]:
        o = k.sphere(f"boulder_{bx}", br, (bx, by, br * 0.45), moss_rock, seg=12, scale=sc)
        k.displace(o, br * 0.18, 1.4, rnd.randint(1, 50))
        BL.append(o)
    for o in BL:
        k.tag(o, "boulders")

    # Foaming emerald river rapids
    rapids_m = k.mat_noise("emerald_rapids", (0.06, 0.42, 0.36), (0.2, 0.65, 0.52), scale=1.2, rough=0.1, bump=0.25)
    foam_m = k.mat("rapids_foam", (0.9, 0.98, 0.96), rough=0.4, emit=(0.85, 0.96, 0.95), emit_strength=0.45)
    RV = [
        k.ribbon("rapids", [(-16, 6.0, 0.08), (-5, 4.5, 0.08), (4, 5.8, 0.08), (16, 8.0, 0.08)], [3.6, 4.0, 4.2, 4.6], rapids_m, up=(0, 0, 1)),
        k.ribbon("foam_swirl", [(-9, 5.2, 0.12), (-2, 4.8, 0.12), (5, 5.6, 0.12), (12, 7.2, 0.12)], [0.6, 0.8, 0.7, 0.5], foam_m, up=(0, 0, 1)),
    ]
    for o in RV:
        k.tag(o, "river")

    # Foreground crimson-cloaked warrior dashing right across clearing
    h = k.hero("arjuna", (-1.1, -1.6, 0.0), face=80, pose_name="sword_draw", scale=1.0, tag_name="hero")
    crimson = k.mat("crimson_cloak", (0.82, 0.08, 0.1), rough=0.65)
    cloak = k.ribbon("hero_cloak", [(-1.25, -1.5, 1.42), (-1.95, -1.55, 1.32), (-2.75, -1.6, 1.15)],
                     [0.35, 0.55, 0.22], crimson, up=(0, 1, 0))
    k.tag(cloak, "hero")

    k.light("AREA", (-1.2, -3.5, 3.0), color=(1.0, 0.95, 0.82), energy=180, size=2.5, target=(-1.1, -1.6, 1.1))
    k.camera((-0.2, -6.4, 1.3), (0.3, 8.0, 2.3), lens=28)
    k.post(mist=(18, 120, (0.68, 0.88, 0.92), 0.35), bloom=0.45, kuwahara=5, saturation=1.15, contrast=8, vignette=0.18)
