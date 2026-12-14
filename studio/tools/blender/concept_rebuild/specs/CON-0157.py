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
    6: "partial: slate storm sky and clouds, a charcoal iron great bell with a glowing violet crack under a timber frame, the scarlet-cloaked duellist facing a dark iron rival and jagged violet bolts all read in crisp anime cel shading; the far peaks are rounded lumps rather than sharp high-altitude crags, and the fallen bells read as dark balls",
}


def bell(k, loc, h, m, name="bell", tilt=(0, 0, 0)):
    """temple bell: flared skirt, domed shoulder, lip ring and hanging loop (mouth down, base at loc)"""
    r = h * 0.48
    P = [k.cyl(name + "_skirt", r, h * 0.72, (0, 0, 0), m, seg=40, r2=r * 0.72),
         k.sphere(name + "_dome", r * 0.72, (0, 0, h * 0.72), m, seg=32, scale=(1, 1, 0.62)),
         k.torus(name + "_lip", r * 0.99, h * 0.045, (0, 0, h * 0.03), m, seg=48, minor=8),
         k.torus(name + "_band", r * 0.84, h * 0.025, (0, 0, h * 0.45), m, seg=48, minor=6),
         k.torus(name + "_loop", h * 0.1, h * 0.03, (0, 0, h * 1.2), m, rot=(90, 0, 0), seg=20, minor=6)]
    o = k.join(P, name)
    o.data.transform(__import__("mathutils").Euler(tuple(math.radians(a) for a in tilt)).to_matrix().to_4x4())
    o.location = loc
    return o


def build(k):
    import random
    import _agent1 as a1
    import _agent2 as A

    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.07, 0.09, 0.15), horizon=(0.36, 0.40, 0.48), ground=(0.06, 0.07, 0.1), strength=1.0)
    k.sun(azimuth=30, elevation=35, color=(0.85, 0.9, 1.0), strength=3.4, angle=2.5)
    k.ground(size=300, c1=(0.07, 0.08, 0.11), c2=(0.14, 0.15, 0.19), scale=0.45, rough=0.9, bump=0.45)

    # storm clouds: solid painted slate masses over the peaks
    cl = A.cloud_bank((0.0, 70.0, 34.0), (60.0, 8.0, 5.0), n=16, r=(6, 12), m=k.mat("storm_cloud", (0.20, 0.22, 0.29), rough=1.0),
                      seed=157, squash=0.45, disp=2.0)

    # high-altitude slate ridge: a narrow rock spine for the duel, jagged peaks behind (displaced dense spheres)
    slate = k.mat_noise("ridge_slate", (0.10, 0.12, 0.16), (0.24, 0.26, 0.31), scale=0.6, rough=0.9, bump=0.7)
    snow = k.mat_noise("peak_snow", (0.55, 0.60, 0.70), (0.75, 0.80, 0.88), scale=0.4, rough=0.8, bump=0.3)
    MT = [a1.boulder(k, (0.0, 2.0, -0.6), (9.0, 3.2, 1.0), slate, seed=1, name="ridge_spine")]
    rnd = random.Random(157)
    for j, (x, y, sx, sz) in enumerate(((-34, 60, 9, 30), (-14, 75, 8, 38), (8, 66, 9, 32), (30, 58, 10, 28), (52, 72, 8, 34),
                                        (-55, 70, 9, 26))):
        MT.append(a1.boulder(k, (x, y, -4.0), (sx, 8, sz), snow if j in (1, 4) else slate, seed=10 + j, name=f"peak{j}"))
    for j in range(5):
        MT.append(a1.boulder(k, (rnd.uniform(-9, 9), rnd.uniform(-1, 5), 0.0), (rnd.uniform(0.4, 0.9), 0.6, rnd.uniform(0.3, 0.7)),
                             slate, seed=30 + j, name=f"ridge_rock{j}"))
    for o in MT:
        k.tag(o, "mountains")

    # the Ridge of Shattered Bells: a colossal cracked iron bell hung from a weathered timber frame, fallen bells around
    iron = k.mat_noise("bell_iron", (0.05, 0.055, 0.07), (0.14, 0.145, 0.16), scale=0.8, rough=0.45, metal=0.85, bump=0.4)
    wood = k.mat_noise("frame_wood", (0.10, 0.07, 0.05), (0.22, 0.16, 0.11), scale=1.0, rough=0.85, bump=0.5)
    crack = k.emission("bell_crack", (0.9, 0.3, 1.0), 2.5)
    BL = [bell(k, (0.0, 6.0, 1.6), 3.6, iron, name="great_bell", tilt=(0, 6, 0)),
          k.box("crack1", (0.10, 0.05, 1.9), (0.25, 4.55, 2.6), crack, rot=(0, 18, 0)),
          k.box("crack2", (0.07, 0.05, 0.9), (0.55, 4.58, 1.9), crack, rot=(0, -28, 0)),
          bell(k, (-5.0, 4.0, 0.75), 1.6, iron, name="fallen_bell1", tilt=(0, 95, 0)),
          bell(k, (5.0, 5.0, 0.9), 1.9, iron, name="fallen_bell2", tilt=(0, -100, 0))]
    for x in (-2.6, 2.6):
        BL.append(k.cyl(f"frame_post{x}", 0.22, 7.0, (x, 6.0, 0.0), wood, seg=10))
    BL.append(k.box("frame_beam", (6.6, 0.45, 0.45), (0.0, 6.0, 7.0), wood))
    for i in range(4):
        BL.append(k.torus(f"chain_{i}", 0.16, 0.045, (0.0, 6.0, 6.0 + i * 0.25), iron, rot=(0, 90 if i % 2 else 0, 0), seg=14, minor=6))
    for o in BL:
        k.tag(o, "bell")

    # crimson-cloaked hero (left, facing right) with gold bracer and drawn blade
    h = k.hero("arjuna", (-1.8, 0.2, 0.35), face=80, pose_name="sword_draw", scale=1.0, tag_name="hero")
    crim = k.mat("scarlet_cloak", (0.80, 0.05, 0.07), rough=0.65)
    sw, _, _ = A.hold_sword(h, "R", length=1.15, m=k.mat("iron_sw", (0.75, 0.78, 0.82), rough=0.2, metal=0.95), name="hero_sw")
    cloak = k.ribbon("hero_scarlet", [(-1.9, 0.3, 1.82), (-2.4, 0.45, 1.55), (-3.0, 0.6, 1.05)],
                     [0.32, 0.5, 0.26], crim, up=(0, 1, 0))
    for o in (sw, cloak):
        k.tag(o, "hero")

    # rival: dark iron-armoured warrior (right, facing left)
    rival = k.kit("krk_kaurava_soldier", (1.8, 0.3, 0.35), face=-80, scale=1.1, m=iron)
    k.tag(rival, "rival")

    # jagged magenta-violet lightning in the storm behind, sparks between the blades
    LT = [A.bolt((-9.0, 30.0, 24.0), (-6.0, 30.0, 3.0), n=14, amp=1.0, width=0.55, color=(0.9, 0.3, 1.0), strength=3.0, seed=1,
                 name="mbolt1", branches=3),
          A.bolt((10.0, 32.0, 25.0), (7.5, 32.0, 4.0), n=14, amp=1.0, width=0.55, color=(0.9, 0.3, 1.0), strength=3.0, seed=2,
                 name="mbolt2", branches=2),
          A.embers((0.0, 0.25, 1.5), (0.6, 0.3, 0.5), n=45, color=(0.95, 0.35, 1.0), strength=3.0, seed=157, streak=0.3)]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")

    k.light("POINT", (0.0, 14.0, 9.0), color=(0.82, 0.3, 1.0), energy=2500, size=1.0).visible_camera = False
    k.light("AREA", (-1.0, -4.0, 2.6), color=(0.8, 0.86, 1.0), energy=160, size=2.5, target=(0, 0.6, 1.3)).visible_camera = False

    k.camera((0.0, -5.4, 1.1), (0.0, 3.0, 2.6), lens=27)
    k.post(mist=(20, 110, (0.30, 0.33, 0.42), 0.35), bloom=0.4, posterize=10, ink=0.9, contrast=12, saturation=1.1, vignette=0.24)
