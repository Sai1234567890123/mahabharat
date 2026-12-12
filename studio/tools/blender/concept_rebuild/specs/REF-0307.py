"""REF-0307 Dwaraka night temple moon-silhouette (9:16 vertical adaptation of REF-0307): steep low-angle upward tilt
up a warm floodlit curvilinear Nagara/Jagannath temple shikhara crowned with an amalaka and Neel Chakra metal finial
silhouetted directly against a glowing full moon and dark palm fronds under a cloudy night sky."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Night Temple Shikhara: Neel Chakra Finial Against Full Moon"
TARGET_CELL = (8, 5)
CHECKLIST = [
    dict(item="Golden-floodlit stepped curvilinear temple shikhara rising from base", src="start_beats / blender_tasks", tags=["shikhara"], min=0.22),
    dict(item="Crowning amalaka and silhouetted Neel Chakra disc finial at the summit", src="end_beats / blender_tasks", tags=["finial"], min=0.008, where="upper_half"),
    dict(item="Glowing silver-white full moon aligned directly behind the temple crown", src="end_beats / lighting", tags=["moon"], min=0.03, where="upper_half"),
    dict(item="Dark palm frond silhouettes framing the lower/side edges", src="end_beats / atmosphere", tags=["palms"], min=0.03),
    dict(item="Steep low-angle upward night tilt", src="camera_angle", cam=dict(z_max=2.0, pitch_min=18, lens_max=32)),
    dict(item="Warm amber-gold architectural floodlights on stonework vs. cool silver-white moon and deep slate night sky", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.02, 0.04), horizon=(0.06, 0.075, 0.11), ground=(0.01, 0.012, 0.02),
                strength=0.9, stars=0.8)
    k.ground(size=180, c1=(0.02, 0.02, 0.025), c2=(0.05, 0.045, 0.04), scale=0.5, bump=0.5)
    # curvilinear Jagannath-style stepped shikhara + warm floodlit base arches
    stone_m = k.mat_noise("flood_sandstone", (0.36, 0.24, 0.12), (0.68, 0.48, 0.22), scale=1.2, rough=0.72, bump=0.65)
    dark_stone = k.mat_noise("top_stone", (0.16, 0.12, 0.08), (0.32, 0.24, 0.15), scale=1.5, rough=0.78, bump=0.6)
    sh = [
        k.box("temple_base", (10.5, 10.5, 4.5), (0, 14.0, 2.25), stone_m),
        k.spire((0.0, 14.0, 4.2), h=18.5, r=4.2, m=stone_m, tiers=12, name="jagannath_shikhara"),
        k.sphere("dome_amalaka", 1.85, (0.0, 14.0, 22.8), dark_stone, seg=24, scale=(1.0, 1.0, 0.45)),
    ]
    for o in sh:
        k.tag(o, "shikhara")
    # silhouetted Neel Chakra metal finial at the summit
    fin_m = k.mat("neel_chakra_metal", (0.04, 0.04, 0.045), rough=0.35, metal=0.9)
    fn = [
        k.cyl("finial_mast", 0.14, 2.2, (0.0, 14.0, 23.4), fin_m, seg=10),
        k.torus("neel_chakra_rim", 0.95, 0.08, (0.0, 14.0, 25.2), fin_m, rot=(90, 0, 0), seg=36, minor=6),
        k.torus("neel_chakra_in", 0.45, 0.05, (0.0, 14.0, 25.2), fin_m, rot=(90, 0, 0), seg=24, minor=6),
    ]
    for i in range(8):
        a = math.radians(i * 45)
        fn.append(k.ribbon(f"nc_sp{i}", [(0.0, 14.0, 25.2), (math.cos(a) * 0.95, 14.0, 25.2 + math.sin(a) * 0.95)],
                           [0.06, 0.04], fin_m, up=(0, 1, 0)))
    for o in fn:
        k.tag(o, "finial")
    # glowing full moon aligned directly behind the temple crown + soft night clouds
    moon_m = k.emission("full_moon", (0.94, 0.96, 1.0), 8.5)
    halo_m = k.glow_falloff("moon_glow", (0.72, 0.8, 0.95), 2.5, 2.0)
    mn = [
        k.disc("moon_disc", 6.2, (0.0, 46.0, 38.5), moon_m, rot=(90, 0, 0), seg=64),
        k.disc("moon_halo", 14.0, (0.0, 48.0, 38.5), halo_m, rot=(90, 0, 0), seg=48),
    ]
    for o in mn:
        o.visible_shadow = False
        k.tag(o, "moon")
    # dark palm silhouettes framing the sides
    palm_sil = k.silhouette_mat("night_palm", (0.015, 0.018, 0.018))
    p1 = a4.palm(k, (-5.8, 6.5, 0), h=13.5, m=palm_sil, lean=-12, seed=307, name="palm_l")
    p2 = a4.palm(k, (5.8, 7.0, 0), h=13.0, m=palm_sil, lean=10, seed=703, name="palm_r")
    for o in (p1, p2):
        k.tag(o, "palms")
    # warm amber-gold upward architectural floodlights on the shikhara
    k.light("SPOT", (-3.5, 6.5, 1.5), color=(1.0, 0.68, 0.22), energy=8500, size=1.0, target=(0, 14.0, 14.0), spot=48)
    k.light("SPOT", (3.5, 6.5, 1.5), color=(1.0, 0.68, 0.22), energy=8500, size=1.0, target=(0, 14.0, 14.0), spot=48)
    k.light("AREA", (0.0, 35.0, 34.0), color=(0.75, 0.84, 1.0), energy=12000, size=12.0, target=(0, 14.0, 23.0))
    k.camera((0.0, -5.5, 1.55), (0.0, 14.0, 14.5), lens=24)
    k.post(mist=(18, 120, (0.06, 0.075, 0.11), 0.45), bloom=0.65, bloom_threshold=1.0, vignette=0.35, contrast=10, saturation=1.08)
