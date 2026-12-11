"""CON-0106 S1E01 The Scribe: Painterly Himalayan river torrent and sage in Badarikashrama. Classical chiaroscuro
oil-on-linen look: brooding slate-blue mountain walls vs radiant top-down heavenly shaft illuminating blazing white
water foam, with sage Vyasa in ochre/vermilion silhouette on a foreground rock ledge."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Badarikashrama Himalayan Torrent and Sage Lookdev"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sage figure in earthy/ochre robes with vermilion accent on rock ledge", src="style / palette", tags=["sage"], min=0.02),
    dict(item="Blazing white churning Himalayan waterfall cascade", src="lighting_plan / style", tags=["waterfall"], min=0.06),
    dict(item="Monumental weathered slate-blue Himalayan cliff gorge", src="style / palette", tags=["mountains"], min=0.20),
    dict(item="Radiant mist spray and heavenly light shaft", src="lighting / vfx_elements", tags=["spray"], min=0.015),
    dict(item="Low-angle monumental landscape perspective", src="camera_plan / style", cam=dict(lens_max=35, z_max=2.5, pitch_min=4)),
    dict(item="Chiaroscuro: deep slate-blue mountain shadow vs luminous ivory-white foam and warm ochre shaft", src="lighting_plan", visual=True),
    dict(item="Expressive oil-on-linen painterly impasto texture", src="art_style", visual=True),
]
VISUAL = {
    5: "pending: ready for L4 render",
    6: "pending: ready for L4 render",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="painterly", exposure=-0.05)
    k.world_sky(zenith=(0.05, 0.08, 0.16), horizon=(0.26, 0.33, 0.44), ground=(0.04, 0.05, 0.07), strength=0.9,
                sun_dir=(0.25, 0.85, 0.55), sun_color=(1.0, 0.9, 0.7), sun_glow=1.4, glow_size=0.2)
    k.sun(azimuth=150, elevation=48, color=(1.0, 0.92, 0.76), strength=3.5, angle=4.0)

    k.ground(size=300, c1=(0.06, 0.08, 0.11), c2=(0.14, 0.16, 0.2), scale=0.5, rough=0.85, bump=0.4)

    # Brooding slate-blue Himalayan cliffs framing the gorge
    cliff_m = k.mat_noise("himalaya_slate", (0.07, 0.1, 0.15), (0.18, 0.22, 0.28), scale=0.45, rough=0.88, bump=0.75)
    dark_m = k.mat_noise("charcoal_rock", (0.04, 0.05, 0.07), (0.1, 0.12, 0.15), scale=0.7, rough=0.92, bump=0.8)
    cl_l = A.cliff_wall((-12.0, 18.0, 14.0), size=(14, 12, 32), m=cliff_m, seed=1, name="cliffL", strength=2.8, noise=3.5)
    cl_r = A.cliff_wall((13.0, 22.0, 16.0), size=(16, 14, 36), m=cliff_m, seed=2, name="cliffR", strength=3.0, noise=3.5)
    peak = k.mountains((0, 48, 0), width=75, height=34, depth=20, m=cliff_m, seed=6, peaks=8)
    for o in (cl_l, cl_r, peak):
        k.tag(o, "mountains")

    # Foreground wet rock ledge for the sage
    ledge = k.box("ledge", (5.5, 4.0, 1.8), (-2.3, -2.5, 0.4), dark_m, rot=(4, -6, 12))
    k.tag(ledge, "ground")

    # Sage figure (Vyasa in Badarikashrama) with ochre robe + single vermilion shawl accent
    robe_m = k.mat("sage_robe", (0.58, 0.34, 0.12), rough=0.8)
    h = k.hero("krishna", (-2.1, -2.4, 1.25), face=135, pose_name="stand", scale=1.0, silhouette=robe_m, tag_name="sage")
    verm = k.mat("vermilion_accent", (0.78, 0.11, 0.07), rough=0.75)
    shawl = k.ribbon("sage_shawl", [(-2.35, -2.2, 2.75), (-2.1, -2.4, 2.65), (-1.8, -2.55, 2.15), (-1.95, -2.7, 1.75)],
                     [0.32, 0.36, 0.28, 0.18], verm, up=(0, 1, 0))
    for o in (h.rig, shawl):
        k.tag(o, "sage")

    # Churning Himalayan waterfall cascade & white impasto foam
    water_m = k.mat_noise("river_water", (0.12, 0.24, 0.32), (0.3, 0.48, 0.56), scale=1.5, rough=0.15, bump=0.45)
    foam_m = k.mat_noise("impasto_foam", (0.86, 0.88, 0.9), (1.0, 0.98, 0.94), scale=2.2, rough=0.65, bump=0.6)
    foam_em = k.mat("foam_bright", (0.95, 0.96, 0.94), rough=0.5, emit=(0.95, 0.94, 0.88), emit_strength=1.4)
    W = [
        k.ribbon("casc_main", [(2.5, 24.0, 16.0), (2.2, 18.0, 10.5), (1.6, 12.0, 5.2), (1.2, 6.0, 1.2), (0.8, 0.0, 0.15)],
                 [3.5, 4.2, 4.8, 5.4, 6.2], water_m, up=(0, 1, 0)),
        k.ribbon("foam_core", [(2.4, 23.4, 15.8), (2.0, 17.5, 10.2), (1.5, 11.6, 4.9), (1.1, 5.6, 1.1), (0.8, 0.2, 0.25)],
                 [2.2, 2.8, 3.2, 3.8, 4.6], foam_em, up=(0, 1, 0)),
    ]
    rnd = random.Random(106)
    for i in range(12):
        fx = rnd.uniform(-1.5, 4.0)
        fy = rnd.uniform(1.5, 16.0)
        fz = max(0.3, (fy - 2.0) * 0.65)
        W.append(k.sphere(f"foam_blob{i}", rnd.uniform(0.6, 1.4), (fx, fy, fz), foam_m, seg=10, scale=(1.4, 0.9, 0.6)))
    wj = k.join(W, "waterfall")
    k.tag(wj, "waterfall")

    # Radiant mist column + top-down heavenly light shaft
    rays = k.light_rays((4.5, 16.0, 26.0), (1.2, 10.0, 1.5), n=10, length=30, spread=7.0, width=(0.8, 2.4),
                        color=(1.0, 0.92, 0.74), strength=3.8, seed=3, name="shaft")
    mist = A.solid_clouds((1.5, 8.0, 2.8), (4.5, 3.5, 1.6), n=9, r=(1.4, 2.8), c1=(0.75, 0.8, 0.86),
                          c2=(0.95, 0.96, 0.95), seed=4, name="spray_clouds", emit=0.75)
    for o in rays + [mist]:
        k.tag(o, "spray")

    # Dramatic top-down shaft lighting
    k.light("SPOT", (4.5, 15.0, 25.0), color=(1.0, 0.93, 0.78), energy=26000, size=1.2, target=(1.4, 10.0, 2.5), spot=32)
    k.light("AREA", (-4.0, -4.5, 3.0), color=(0.35, 0.48, 0.7), energy=120, size=3.0, target=(-2.0, -2.0, 2.0))

    k.camera((-0.8, -7.8, 1.65), (0.6, 10.0, 5.2), lens=26)
    k.post(mist=(14, 110, (0.16, 0.22, 0.32), 0.42), bloom=0.45, kuwahara=7, contrast=12, saturation=1.08, vignette=0.28)
