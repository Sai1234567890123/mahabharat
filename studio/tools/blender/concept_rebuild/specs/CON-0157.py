"""CON-0157 Mountain-ridge / Indrakila duel staging (Arjuna vs Kirata/Shiva or Bhishma vs Parashurama) at the
'Ridge of Shattered Bells'. High-contrast 2D cel-shaded anime: crimson-cloaked warrior facing a dark rival beside
a colossal shattered iron temple bell and chains on a stormy mountain ridge pierced by magenta-violet lightning."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Ridge of Shattered Bells High-Altitude Anime Duel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Crimson-cloaked warrior in taut duel stance with gold bracer", src="lighting_plan / style", tags=["hero"], min=0.025, where="left"),
    dict(item="Opposing rival warrior facing off across the mountain ridge", src="original_shot_description", tags=["rival"], min=0.02, where="right"),
    dict(item="Colossal shattered weathered iron temple bell and hanging chains", src="original_shot_description / style", tags=["bell"], min=0.08),
    dict(item="Neon magenta-violet storm lightning bolts and forearm sparks", src="style lighting / vfx_elements", tags=["lightning"], min=0.008),
    dict(item="High-altitude slate mountain ridge peaks and rocky ledge", src="lighting_plan / style", tags=["mountains"], min=0.14),
    dict(item="Low-angle widescreen mountain-ridge martial duel framing", src="camera_plan / style", cam=dict(lens_max=36, z_max=1.5, pitch_min=2)),
    dict(item="High-altitude slate storm sky vs scarlet-crimson cloak, charcoal iron, and neon violet lightning", src="palette / style", visual=True),
]
VISUAL = {
    6: "partial: slate storm sky, charcoal iron bell, scarlet cloak and two violet bolts read; a pale sun disc sits behind the bell, the far peaks read as floating faceted blobs and the bell has no visible crack",
}


def build(k):
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.08, 0.11, 0.18), horizon=(0.34, 0.38, 0.46), ground=(0.06, 0.07, 0.1), strength=1.0,
                sun_dir=(0.1, 1.0, 0.18), sun_color=(0.82, 0.88, 1.0), sun_glow=1.0, glow_size=0.012)
    k.sun(azimuth=35, elevation=30, color=(0.85, 0.9, 1.0), strength=3.6, angle=2.5)

    k.ground(size=300, c1=(0.08, 0.09, 0.12), c2=(0.16, 0.17, 0.2), scale=0.45, rough=0.88, bump=0.45)

    # High-altitude slate mountain ridge & craggy rock outcrop
    slate = k.mat_noise("ridge_slate", (0.12, 0.14, 0.18), (0.24, 0.26, 0.3), scale=0.45, rough=0.88, bump=0.65)
    MT = [
        k.mountains((0.0, 42.0, 0.0), width=95.0, height=30.0, depth=22.0, m=slate, seed=157, peaks=8),
        k.box("ridge_ledge", (14.0, 6.0, 1.4), (0.0, 1.2, -0.5), slate, rot=(2, 0, 0)),
    ]
    for o in MT:
        k.tag(o, "mountains")

    # Colossal shattered weathered iron temple bell & hanging chains
    iron = k.mat_noise("bell_iron", (0.07, 0.075, 0.09), (0.16, 0.165, 0.18), scale=0.8, rough=0.52, metal=0.82, bump=0.4)
    BL = [
        k.cyl("bell_body", 1.75, 2.4, (0.2, 4.8, 0.6), iron, seg=24, r2=1.05, rot=(14, -18, 12)),
        k.torus("bell_lip", 1.78, 0.16, (0.2, 4.8, 0.6), iron, rot=(14, -18, 12), seg=32, minor=8),
        k.cyl("bell_crown", 0.45, 0.6, (-0.55, 4.3, 2.95), iron, seg=16, rot=(14, -18, 12)),
    ]
    for i in range(6):
        BL.append(k.torus(f"chain_{i}", 0.22, 0.05, (-0.55 - i * 0.12, 4.3, 3.5 + i * 0.38), iron,
                          rot=(80 if i % 2 else 10, 0, 20), seg=16, minor=6))
    for o in BL:
        k.tag(o, "bell")

    # Crimson-cloaked hero warrior on left with gold bracer & drawn blade
    h = k.hero("arjuna", (-1.55, 0.2, 0.0), face=80, pose_name="sword_draw", scale=1.0, tag_name="hero")
    crim = k.mat("scarlet_cloak", (0.78, 0.06, 0.08), rough=0.65)
    sw, _, _ = A.hold_sword(h, "R", length=1.15, m=k.mat("iron_sw", (0.75, 0.78, 0.82), rough=0.2, metal=0.95), name="hero_sw")
    cloak = k.ribbon("hero_scarlet", [(-1.65, 0.25, 1.48), (-2.15, 0.35, 1.25), (-2.65, 0.45, 0.75)],
                     [0.32, 0.48, 0.22], crim, up=(0, 1, 0))
    for o in (sw, cloak):
        k.tag(o, "hero")

    # Rival dark charcoal-iron warrior on right
    rival = k.kit("krk_kaurava_soldier", (1.6, 0.4, 0.0), face=-80, scale=1.05, m=iron)
    k.tag(rival, "rival")

    # Magenta-violet storm lightning bolts & forearm energy sparks
    mag_em = k.emission("violet_lightning", (0.88, 0.24, 1.0), 3.0)  # anime: emission > ~3 clips to grey-white
    LT = [
        k.ribbon("mbolt1", [(-3.8, 14.0, 9.5), (-3.1, 14.0, 6.8), (-3.6, 14.0, 4.2), (-2.9, 14.0, 1.5)], [0.5, 0.36, 0.26, 0.12], mag_em, up=(0, 1, 0)),
        k.ribbon("mbolt2", [(3.6, 15.0, 10.0), (2.9, 15.0, 7.0), (3.4, 15.0, 4.4), (2.8, 15.0, 1.6)], [0.48, 0.34, 0.24, 0.12], mag_em, up=(0, 1, 0)),
        A.embers((-1.2, 0.2, 1.3), (0.9, 0.4, 0.6), n=55, color=(0.92, 0.32, 1.0), strength=3.0, seed=157, streak=0.3),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    k.light("POINT", (0.0, 10.0, 6.0), color=(0.82, 0.28, 1.0), energy=3600, size=1.0)
    k.light("AREA", (-1.5, -3.5, 2.0), color=(0.75, 0.85, 1.0), energy=130, size=2.5, target=(0, 0.3, 1.2))

    k.camera((-0.3, -5.6, 1.05), (0.1, 2.2, 1.9), lens=28)
    k.post(mist=(14, 95, (0.24, 0.28, 0.36), 0.38), bloom=0.75, posterize=9, ink=0.9, contrast=12, saturation=1.12, vignette=0.24)
