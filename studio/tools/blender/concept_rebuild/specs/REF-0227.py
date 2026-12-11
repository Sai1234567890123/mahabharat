"""REF-0227 Bhima's victory roar (reel rebuild, original scene): the reel's end beat (hero hoists his mace in a victory
roar after slamming a foe in a blinding blast) recast at Kurukshetra: monumental low ground-to-sky 9:16 frame of Bhima
(Karna's rig stands in, arms raised, primitive gada overhead) silhouetted against a blinding white-amber sun disc,
golden Kaurava fort spires behind, golden impact shockwave rings at his feet, a shattered enemy chariot and flung dark
soldier silhouettes; fiery orange backlight, cel-shaded (anime posterize + ink)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Bhima's Victory Roar before the Golden Fort"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Bhima hoisting his gada in a victory roar (hero rig stand-in), full-figure silhouette", src="end_beats / mahabharata_application", tags=["bhima"], min=0.03),
    dict(item="Great gada raised overhead", src="end_beats", tags=["gada"], min=0.004),
    dict(item="Blinding white/amber sun disc behind him", src="lighting", tags=["sun"], min=0.04),
    dict(item="Golden palace spires behind (Lanka gold recast as the Kaurava fort)", src="art_style / palette", tags=["spires"], min=0.04),
    dict(item="Golden impact shockwave rings at his feet", src="vfx_elements", tags=["shock"], min=0.01),
    dict(item="Smashed enemy chariot and dark enemy silhouettes", src="mahabharata_application / palette", tags=["wreck"], min=0.01),
    dict(item="Low monumental ground-to-sky angle", src="camera_angle", cam=dict(z_max=1.0, pitch_min=10)),
    dict(item="Fiery golden-orange backlight, stark black silhouettes, specular armour highlights", src="lighting", visual=True),
    dict(item="Palace gold, fiery sunset orange, bronze skin, dark silhouettes, white-gold flares; cel-shaded", src="palette / art_style", visual=True),
]
VISUAL = {}
CAM = (0.3, -4.2, 0.4)


def build(k):
    import _agent3
    rnd = random.Random(27)
    k.render_setup(samples=20, style="anime", exposure=-0.3)
    k.world_sky(zenith=(0.12, 0.035, 0.02), horizon=(1.0, 0.45, 0.1), ground=(0.2, 0.08, 0.03), strength=1.0)
    k.sun(azimuth=178, elevation=24, color=(1.0, 0.6, 0.25), strength=5.0, angle=3)
    S = [k.sphere("sun_disc", 13, (0.5, 62, 28), k.emission("sun_m", (1.0, 0.88, 0.6), 6), seg=48),
         k.sphere("sun_glow", 21, (0.5, 66, 28), k.glow_falloff("sun_glow_m", (1.0, 0.55, 0.12), 4, 2), seg=48)]
    for o in S:
        k.tag(o, "sun")
    k.ground(size=400, c1=(0.3, 0.14, 0.05), c2=(0.5, 0.26, 0.09), scale=0.5)
    gold = k.mat("palace_gold", (1.0, 0.62, 0.15), 0.35, metal=1.0)
    T = []
    for i, (x, y, h, r) in enumerate(((-16, 45, 30, 4.5), (-8, 52, 38, 5.0), (12, 50, 34, 4.6), (20, 44, 26, 4.0),
                                      (-24, 55, 22, 3.6), (4, 58, 26, 4.0))):
        T.append(k.spire((x, y, 0), h=h, r=r, m=gold, tiers=9, name=f"spire{i}"))
    T.append(k.box("fort_wall", (70, 3, 9), (0, 42, 4.5), gold))
    for o in T:
        k.tag(o, "spires")
    # Bhima (stand-in rig), arms raised with the gada overhead
    k.hero("karna", (0.0, 0.0, 0.0), face=-8, pose_name="arms_raised", tag_name="bhima", scale=1.3)
    _agent3.no_hero_subsurf()
    iron = k.mat("gada_bronze", (0.55, 0.35, 0.12), 0.3, metal=1.0)
    G = [k.cyl("gada_shaft", 0.05, 1.3, (0.65, -0.3, 2.95), iron, seg=10, rot=(0, 9, 0)),
         k.sphere("gada_head", 0.3, (0.76, -0.3, 3.75), iron, seg=20, scale=(1, 1, 1.25)),
         k.torus("gada_band", 0.29, 0.04, (0.76, -0.3, 3.75), gold, seg=32, minor=6)]
    for o in G:
        k.tag(o, "gada")
    # golden impact shockwave + slam flare at his feet
    sh = k.shock_rings((0, 0.3, 0.08), (1.2, 2.0, 2.8), color=(1.0, 0.7, 0.25), strength=8, thick=0.04, squash=0.9)
    for o in sh:
        k.tag(o, "shock")
    # smashed chariot and flung enemy silhouettes
    sil = k.silhouette_mat("sil", (0.03, 0.015, 0.01))
    W = [k.kit("krk_chariot_wreck", (-3.4, 5.0, 0), face=35, scale=1.6, m=sil),
         k.kit("krk_kaurava_soldier", (3.2, 7.0, 1.8), face=60, scale=1.0, m=sil),
         k.kit("krk_kaurava_soldier_b", (-2.0, 9.0, 3.2), face=-120, scale=1.0, m=sil)]
    W[1].rotation_euler = (math.radians(70), 0, math.radians(60))
    W[2].rotation_euler = (math.radians(-80), math.radians(20), math.radians(-120))
    for o in W:
        k.tag(o, "wreck")
    k.soldier_line(-30, 30, 30, 26, kind="krk_kaurava_soldier", m=sil, seed=3, tag_name="army")
    k.motes((0, 6, 3), (8, 6, 4), n=140, r=(0.02, 0.06), color=(1.0, 0.6, 0.15), strength=12, seed=4, name="embers")
    k.light("AREA", (0.5, -5, 2), color=(1.0, 0.55, 0.25), energy=120, size=3, target=(0, 0, 2))   # faint warm bounce
    k.camera(CAM, (0.1, 0.0, 2.1), lens=24)
    k.post(mist=(25, 70, (1.0, 0.5, 0.15), 0.35), bloom=0.6, bloom_threshold=0.9, posterize=9, ink=0.9, vignette=0.3,
           saturation=1.15, contrast=10)
