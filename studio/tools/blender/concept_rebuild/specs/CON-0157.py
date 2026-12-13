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
    6: "partial: slate storm sky, grey storm clouds, charcoal iron bell with gold band, scarlet cloak and two forked magenta bolts read; peaks are smooth stylised cones, the bell crack barely shows and the crimson hero is small against the bell",
}


def build(k):
    import _agent2 as A
    import _agent1 as A1
    import _agent3 as A3

    k.render_setup(samples=20, style="anime", exposure=0.1)
    # overcast slate storm sky (no sun disc)
    k.world_sky(zenith=(0.1, 0.13, 0.2), horizon=(0.36, 0.4, 0.5), ground=(0.06, 0.07, 0.1), strength=1.0)
    k.sun(azimuth=35, elevation=32, color=(0.85, 0.9, 1.0), strength=3.4, angle=2.5)

    k.ground(size=300, c1=(0.1, 0.11, 0.14), c2=(0.2, 0.21, 0.25), scale=0.45, rough=0.88, bump=0.45)

    # storm cloud masses low over the far peaks
    A.solid_clouds((0, 130, 48), (90, 8, 8), n=16, r=(7, 14), c1=(0.2, 0.23, 0.3), c2=(0.34, 0.37, 0.45), seed=157, emit=0.5)

    # High-altitude slate peaks (displaced crags sunk into the ground) and the rocky ridge ledge
    slate = k.mat_noise("ridge_slate", (0.13, 0.15, 0.19), (0.27, 0.29, 0.34), scale=0.45, rough=0.88, bump=0.65)
    snow = k.mat_noise("ridge_snow", (0.55, 0.6, 0.68), (0.75, 0.78, 0.84), scale=0.3, rough=0.9, bump=0.3)
    MT = []
    for i, (x, y, r, hgt) in enumerate([(-58, 70, 13, 30), (-30, 88, 15, 44), (-4, 104, 17, 56), (24, 84, 14, 40),
                                         (52, 72, 13, 32), (-75, 50, 9, 18), (78, 52, 10, 20)]):
        pk = k.cyl(f"peak{i}", r, hgt, (x, y, -3.0), slate, seg=28, r2=r * 0.06, smooth=True)
        k.displace(pk, hgt * 0.05, 5.0, 157 + i)
        MT.append(pk)
        cap = k.cyl(f"peak_snow{i}", r * 0.36, hgt * 0.36, (x, y - r * 0.05, -3.0 + hgt * 0.64 - 0.2), snow, seg=28, r2=r * 0.03)
        MT.append(cap)
    MT.append(k.box("ridge_ledge", (16.0, 7.0, 1.4), (0.0, 1.8, -0.55), slate, rot=(2, 0, 0)))
    for i, x in enumerate((-12, -7, 7.5, 12.5)):
        MT.append(A3.crag(k, (x, 15 + (i % 2) * 3, 0.0), (2.2, 1.8, 1.4 + (i % 2) * 0.7), slate, seed=60 + i))
    for o in MT:
        k.tag(o, "mountains")

    # Colossal shattered weathered iron temple bell, cracked, its chains snapped and drooping
    iron = k.mat_noise("bell_iron", (0.17, 0.18, 0.22), (0.32, 0.33, 0.37), scale=0.8, rough=0.45, metal=0.8, bump=0.4)
    gold = k.mat("bell_gold", (0.85, 0.6, 0.18), rough=0.35, metal=0.9)
    crack_m = k.emission("bell_crack", (0.02, 0.02, 0.03), 1.0)
    bx, by = 0.0, 9.0
    rot = (0, 5, -6)
    BL = [
        k.cyl("bell_body", 2.9, 4.2, (bx, by, -0.25), iron, seg=32, r2=1.55, rot=rot),
        k.torus("bell_lip", 2.9, 0.22, (bx, by, -0.25), iron, rot=rot, seg=48, minor=8),
        k.torus("bell_band", 2.4, 0.1, (bx + 0.1, by, 1.75), gold, rot=rot, seg=48, minor=8),
        k.sphere("bell_dome", 1.8, (bx + 0.37, by, 3.9), iron, seg=24, scale=(1, 1, 0.45)),
        k.torus("bell_crown", 0.5, 0.16, (bx + 0.42, by, 4.75), iron, rot=(90, 5, -6), seg=24, minor=8),
        A1.jag_stroke(k, [(bx - 0.5, by - 2.85, 0.1), (bx - 0.3, by - 2.7, 1.0), (bx + 0.05, by - 2.5, 1.9), (bx - 0.15, by - 2.25, 2.8)],
                      0.12, crack_m, amp=0.12, seed=3, name="bell_crack"),
    ]
    # shattered fragments on the ridge
    for i in range(6):
        BL.append(k.box(f"bell_shard{i}", (0.7 - i * 0.07, 0.5, 0.12), (bx - 3.2 + i * 1.2, by - 3.2 - (i % 2) * 1.1, 0.06), iron,
                        rot=(0, 15 * (i % 3), 30 * i)))
    # snapped chains: one hangs from the crown up out of frame, one droops to the ground
    for i in range(14):
        BL.append(k.torus(f"chain_up{i}", 0.26, 0.06, (bx + 0.42, by, 5.25 + i * 0.44), iron,
                          rot=(90 if i % 2 else 0, 0, 90 if i % 2 else 0), seg=16, minor=6))
    for i in range(10):
        BL.append(k.torus(f"chain_dn{i}", 0.24, 0.06, (bx - 2.0 - i * 0.38, by - 0.8, 3.6 - i * 0.36), iron,
                          rot=(90 if i % 2 else 0, 40, 0), seg=16, minor=6))
    for o in BL:
        k.tag(o, "bell")

    # Crimson-cloaked hero warrior on left with gold bracer & drawn blade
    h = k.hero("arjuna", (-1.9, 0.2, 0.0), face=80, pose_name="sword_draw", scale=1.0, tag_name="hero")
    crim = k.mat("scarlet_cloak", (0.82, 0.05, 0.07), rough=0.65)
    sw, _, _ = A.hold_sword(h, "R", length=1.15, m=k.mat("iron_sw", (0.75, 0.78, 0.82), rough=0.2, metal=0.95), name="hero_sw")
    cloak = k.ribbon("hero_scarlet", [(-2.0, 0.25, 1.48), (-2.55, 0.35, 1.3), (-3.15, 0.45, 0.95)],
                     [0.34, 0.5, 0.26], crim, up=(0, 1, 0))
    for o in (sw, cloak):
        k.tag(o, "hero")

    # Rival dark charcoal-iron warrior on right
    rival = k.kit("krk_kaurava_soldier", (1.85, -0.2, 0.0), face=-80, scale=1.12, m=k.mat("rival_iron", (0.1, 0.1, 0.12), rough=0.5, metal=0.7))
    k.tag(rival, "rival")

    # Magenta-violet forked sky lightning and forearm sparks
    LT = [
        A.bolt((-15, 44, 36), (-11, 42, 4), n=16, amp=1.4, width=0.75, color=(0.9, 0.3, 1.0), strength=3.0, seed=1, name="mbolt1"),
        A.bolt((17, 48, 38), (13, 46, 6), n=16, amp=1.4, width=0.7, color=(0.9, 0.3, 1.0), strength=3.0, seed=2, name="mbolt2"),
        A.embers((-1.5, 0.2, 1.3), (0.8, 0.4, 0.55), n=55, color=(0.92, 0.32, 1.0), strength=3.0, seed=157, streak=0.3),
    ]
    for o in LT:
        o.visible_shadow = False
        k.tag(o, "lightning")
    # drifting snow / ash flecks
    A.embers((0, 4, 2.5), (9, 5, 3), n=120, color=(0.85, 0.88, 0.95), strength=1.2, seed=9, name="snow")

    k.light("POINT", (-4.0, 12.0, 7.0), color=(0.82, 0.28, 1.0), energy=2600, size=1.0)
    k.light("AREA", (-1.5, -3.5, 2.0), color=(0.75, 0.85, 1.0), energy=150, size=2.5, target=(0, 0.3, 1.2))

    k.camera((0.0, -6.6, 0.8), (0.0, 4.0, 2.6), lens=26)
    k.post(mist=(25, 140, (0.32, 0.36, 0.44), 0.55), bloom=0.6, posterize=10, ink=0.85, contrast=12, saturation=1.1, vignette=0.24)
