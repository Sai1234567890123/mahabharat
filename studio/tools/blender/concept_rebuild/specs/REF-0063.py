"""REF-0063 Surya Dev on the sun chariot (reel 9:16, painterly): Surya poised on the golden chariot rim holding pink
lotuses and glowing magenta reins that pull rearing white horses out of dark umber cloud, against a giant blazing
orange solar disc with soft corona. The Karna rig (gold armour, his father's sun emblem) stands in for Surya."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Surya Dev's Sun Chariot"
CHECKLIST = [
    dict(item="Surya poised on the chariot, serene, gold armour", src="start / end beats", tags=["surya"], min=0.02),
    dict(item="Giant orange solar disc behind him", src="start beats / lighting", tags=["sun"], min=0.2),
    dict(item="Rearing white horses emerging from dark clouds", src="start beats", tags=["horses"], min=0.02),
    dict(item="Glowing magenta reins", src="vfx_elements", tags=["reins"], min=0.002),
    dict(item="Golden chariot rim / wheel", src="start beats", tags=["chariot"], min=0.03),
    dict(item="Pink lotus props", src="start beats / blender_tasks", tags=["lotus"], min=0.0005),
    dict(item="Intense warm radial backlight rim-lighting Surya, pink scatter on horses", src="lighting", visual=True),
    dict(item="Painterly cadmium orange, saffron-gold, crimson, umber, magenta", src="palette / art_style", visual=True),
]
TARGET_CELL = (1, 3)
VISUAL = {6: "partial: giant sun disc backlights the chariot and the left horses catch pink fill; Surya himself is lit more from the front than rim-lit", 7: "partial: orange/saffron/umber/magenta read, painterly smoothing; sun is flat golden-orange not blazing cadmium, Surya (Karna rig stand-in) smaller than the reel's figure, horses are one kit mesh pitched up rather than rearing. 16:9 slides cut into tiny 9:16 cells: score rough"}


def build(k):
    import _s2
    import random
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.04, 0.02), horizon=(0.3, 0.12, 0.04), ground=(0.05, 0.03, 0.02), strength=1.0)
    cam = Vector((1.2, -4.6, 2.9))
    sun = k.sphere("sun_disc", 9.0, (2.5, 20, 6), k.emission("sun_m", (1.0, 0.28, 0.03), 1.6), seg=48)
    sun.visible_shadow = False
    k.tag(sun, "sun")
    cor = k.sphere("corona", 12.5, (2.5, 21, 6), k.glow_falloff("corona_m", (1.0, 0.4, 0.08), 1.5, 1.2), seg=48)
    k.sun(azimuth=170, elevation=15, color=(1.0, 0.55, 0.25), strength=6.0)
    k.light("AREA", (-6, -6, 4), color=(0.9, 0.4, 0.6), energy=1500, size=6, target=(-2, 2, 2))    # pink scatter
    k.light("AREA", (3, -8, 3), color=(1.0, 0.75, 0.5), energy=600, size=4, target=(1.5, 0, 2.5))  # front fill
    gold = k.mat("gold", (0.95, 0.62, 0.18), 0.3, metal=1.0)
    wh = k.wheel((1.5, 0.6, 0.0), r=1.8, m=gold, face=90)
    rim = k.box("chariot_rim", (2.4, 1.6, 0.25), (1.5, 0.8, 1.6), gold)
    _s2.tag_all(k, [wh, rim], "chariot")
    h = k.hero("karna", (1.5, 0.6, 1.72), face=-35, pose_name="stand", tag_name="surya")
    hand = _s2.hand(h, "L")
    hr = _s2.hand(h, "R")
    # white horses rearing out of the clouds to the left (pitched up)
    white = k.mat("horse_white_m", (0.9, 0.86, 0.85), 0.5)
    Hs = []
    for i, (x, y, z, f) in enumerate(((-3.5, 2.0, 1.2, 70), (-5.0, 3.8, 2.4, 65), (-4.2, 6.0, 3.6, 75))):
        o = k.kit("krk_horse_white", (x, y, z), face=f, scale=1.3, m=white)
        o.rotation_euler[1] = -0.55
        Hs.append(o)
    _s2.tag_all(k, Hs, "horses")
    cl = _s2.solid_clouds(k, (-5, 3, 0.5), (4, 3, 1.5), n=16, r=(1.5, 3.0), c1=(0.06, 0.035, 0.03), c2=(0.22, 0.12, 0.08),
                          seed=4, name="clouds", emit=0.3, squash=(1.3, 1.0, 0.8))
    # magenta reins from Surya's hand to the horses' heads
    mag = k.emission("reins_m", (1.0, 0.15, 0.6), 8.0)
    R = [k.ribbon(f"rein{i}", [hand, hand.lerp(Vector(p), 0.5) + Vector((0, 0, -0.3)), Vector(p)], [0.05, 0.05, 0.04], mag,
                  up=(0, 1, 0)) for i, p in enumerate(((-2.6, 2.0, 2.9), (-4.0, 3.8, 4.1), (-3.2, 6.0, 5.3)))]
    _s2.tag_all(k, R, "reins")
    pink = k.mat("lotus_m", (1.0, 0.45, 0.6), 0.5)
    lot = []
    for i, off in enumerate(((0.1, -0.25, 0.3), (0.25, -0.2, 0.5), (0.0, -0.3, 0.45))):
        c = hr + Vector(off)
        lot.append(k.sphere(f"lotus{i}", 0.14, tuple(c), pink, seg=10, scale=(1, 1, 0.7)))
        lot.append(_s2.beam(k, f"stem{i}", hr, c, 0.01, 0.01, k.mat("stem_m", (0.2, 0.4, 0.1))))
    _s2.tag_all(k, lot, "lotus")
    k.motes((0, 6, 4), (8, 4, 6), n=120, color=(1.0, 0.7, 0.3), strength=6, seed=2, name="sparks")
    k.camera(tuple(cam), (-0.4, 2, 2.9), lens=26)
    k.post(bloom=0.6, bloom_threshold=1.0, kuwahara=6, vignette=0.25, contrast=6, saturation=1.15)
