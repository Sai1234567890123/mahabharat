"""CON-0176 Surya Deva on the chariot wheel (STORY): medium-full mythic tableau, the sun god (Karna's rig stands in as
Surya, gold-armoured) braced in an alidha stride atop his great chariot wheel against an enormous red-amber solar orb,
ghostly white steeds charging left into umber smoke on glowing magenta reins, lotus blossoms at the wheel; slight
low heroic angle, painterly oil look (kuwahara)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Surya Deva Astride the Chariot Wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Surya Deva in a braced alidha stride (hero rig stand-in)", src="description", tags=["surya"], min=0.03),
    dict(item="Great chariot wheel under his feet", src="description", tags=["wheel"], min=0.03),
    dict(item="Enormous glowing red-amber solar orb behind him", src="description / lighting", tags=["sun"], min=0.12),
    dict(item="Ghostly white steeds charging left into smoke", src="description / vfx", tags=["horses"], min=0.04),
    dict(item="Glowing magenta energy reins", src="vfx_elements", tags=["reins"], min=0.003),
    dict(item="Billowing umber smoke around the horses", src="vfx_elements / atmosphere", tags=["smoke"], min=0.05),
    dict(item="Slight low heroic angle", src="camera_plan", cam=dict(z_max=2.5, pitch_min=0)),
    dict(item="Intense warm radial backlight from the orb, rim-lit figure, chiaroscuro smoke", src="lighting", visual=True),
    dict(item="Cadmium orange, saffron-gold, crimson, dark umber voids, magenta-pink accents; painterly", src="palette / style", visual=True),
]
VISUAL = {7: "pass: huge vermilion-amber orb backlights the figure and wheel, rim-lit gold and crimson, ghost horses glow pale against umber smoke",
          8: "partial: cadmium orange, gold, crimson silk, umber voids and magenta reins all present; crown tip touches the frame top, uttariya ribbon floats detached, Karna rig stands in for Surya (no Surya rig)"}
CAM = (1.0, -5.6, 2.0)


def build(k):
    import _agent3
    rnd = random.Random(11)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.015, 0.01), horizon=(0.25, 0.08, 0.03), ground=(0.04, 0.02, 0.01), strength=0.6)
    sun = k.emission("solar_orb", (1.0, 0.28, 0.04), 6.0)
    S = [k.sphere("sun_orb", 7.5, (1.0, 26, 6.5), sun, seg=48),
         k.sphere("sun_corona", 9.5, (1.0, 27, 6.5), k.glow_falloff("corona", (1.0, 0.45, 0.08), 5, 2.0), seg=48)]
    for o in S:
        k.tag(o, "sun")
    k.light("POINT", (1.0, 18, 6.5), color=(1.0, 0.45, 0.15), energy=40000, size=4)
    k.light("AREA", (-4, -6, 6), color=(1.0, 0.75, 0.45), energy=600, size=4, target=(1, 2, 3))   # warm fill on gold
    gold = k.mat("gold", (0.95, 0.62, 0.18), 0.3, metal=1.0)
    crim = k.mat("crimson_silk", (0.6, 0.04, 0.05), 0.5)
    k.tag(k.wheel((1.0, 2.0, 2.0), r=2.0, spokes=12, m=gold, rim_m=gold, face=90, name="wheel"), "wheel")
    k.tag(k.box("axle_stub", (0.3, 0.3, 0.3), (1.0, 2.0, 2.0), gold), "wheel")
    k.hero("karna", (1.0, 2.0, 3.95), face=-20, pose_name="braced", tag_name="surya", scale=1.6)
    _agent3.no_hero_subsurf()
    k.tag(k.ribbon("uttariya", [(1.4, 2.2, 6.5), (2.6, 2.6, 6.8), (3.7, 2.4, 6.2)], [0.1, 0.25, 0.15], crim, up=(0, -1, 0.2)), "surya")
    # ghostly steeds charging left
    pale = k.mat("ghost_horse", (0.85, 0.82, 0.9), 0.6, emit=(1.0, 0.75, 0.85), emit_strength=0.4)
    H = []
    for i, (x, y, z) in enumerate(((-2.2, 3.5, 0.6), (-4.4, 5.0, 1.2), (-6.4, 3.2, 0.3), (-8.0, 5.5, 1.5), (-3.6, 7.5, 1.8),
                                   (-9.5, 4.0, 0.8), (-6.8, 8.0, 2.2))):
        H.append(k.kit("krk_horse_white", (x, y, z + 2.6), face=-90 + rnd.uniform(-8, 8), scale=1.0, m=pale))
    for o in H:
        k.tag(o, "horses")
    mag = k.emission("reins", (1.0, 0.2, 0.75), 12)
    for i, (x, y, z) in enumerate(((-2.2, 3.5, 0.6), (-4.4, 5.0, 1.2), (-6.4, 3.2, 0.3), (-8.0, 5.5, 1.5))):
        k.tag(k.ribbon(f"rein{i}", [(1.4, 1.9, 5.6), ((x + 1.4) / 2, (y + 2) / 2, 4.4), (x + 0.6, y, z + 4.2)],
                       [0.03, 0.05, 0.03], mag, up=(0, -1, 0)), "reins")
    # umber smoke billows (solid painterly puffs), embers
    smoke = k.mat_noise("smoke", (0.05, 0.025, 0.015), (0.2, 0.09, 0.05), scale=1.2, rough=1.0, bump=0.3)
    P = []
    for i in range(26):
        x, y, z = rnd.uniform(-14, -1), rnd.uniform(5, 12), rnd.uniform(1.0, 6.0)
        o = k.sphere(f"puff{i}", rnd.uniform(1.0, 2.4), (x, y, z), smoke, seg=14, scale=(1.4, 1, 0.8))
        k.displace(o, 0.4, 1.2, i)
        P.append(o)
    for o in P:
        k.tag(o, "smoke")
    k.motes((-4, 4, 2.5), (10, 4, 3), n=120, r=(0.02, 0.05), color=(1.0, 0.55, 0.2), strength=10, seed=3, name="embers")
    lotus = k.mat("lotus_pink", (1.0, 0.45, 0.6), 0.5, emit=(1.0, 0.4, 0.6), emit_strength=0.5)
    for i, x in enumerate((-0.4, 0.3, 1.8, 2.5)):
        k.sphere(f"lotus{i}", 0.25, (x, 1.4, 0.15), lotus, seg=10, scale=(1, 1, 0.6))
    k.tag(k.plane("cloud_floor", 80, 60, (0, 10, 0), smoke), "smoke")
    k.camera(CAM, (-0.6, 6.0, 6.2), lens=35)
    k.post(mist=(16, 30, (0.35, 0.1, 0.04), 0.35), bloom=0.9, bloom_threshold=0.8, kuwahara=6, vignette=0.35,
           saturation=1.2, contrast=8)
