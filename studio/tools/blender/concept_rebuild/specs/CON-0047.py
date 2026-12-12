"""CON-0047 Garuda Worm's-Eye Wingspan Reveal: steep upward 28 mm hero angle from the Hastinapur palace roof as a giant
Garuda (primitives, no rig) rears skyward and spreads golden-bronze wings through shimmering gold sparks and bright
clouds, backlit white-gold by the sun behind it. Crimson banners and the tiled eave edge frame the bottom of the shot
for scale. Anime cel look (posterize + ink)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Garuda Worm's-Eye Wingspan Reveal"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Giant Garuda spreading golden-bronze wings skyward", src="description / required_assets (garuda wing rig)", tags=["garuda"], min=0.12),
    dict(item="Shimmering spark motes around the wings", src="description / required_assets (spark motes)", tags=["sparks"], min=0.002),
    dict(item="Bright cloud dome behind", src="description / required_assets (cloud dome)", tags=["clouds"], min=0.02),
    dict(item="Roof eave and crimson banners framing the bottom for scale", src="animation_requirements (banners) / style palette", tags=["roof", "banners"], min=0.01),
    dict(item="Worm's-eye 28 mm upward reveal", src="camera_plan", cam=dict(lens_max=30, pitch_min=35)),
    dict(item="Heavenly white-gold cloud backlight rimming the wings", src="lighting_plan", visual=True),
    dict(item="Mythic awe and scale: amber-gold, bronze, crimson; graphic anime punch", src="story_purpose / palette", visual=True),
]
# garuda min 0.12: the backlit wings are thin ribbons; clouds min 0.02: the wingspan covers most of the cloud dome
VISUAL = {5: "partial: bright white-gold cloud dome and sun behind, sparks shimmer, but the wings take a warm red-brown under-light rather than a white-gold rim and the clouds posterize grainy",
          6: "partial: worm's-eye wingspan over a crimson-bannered eave reads big and mythic; Garuda is primitives (no rig), body reads as a lacquered capsule, the eave band is heavy"}


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(47)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    sd = Vector((0.05, 0.6, 1.0)).normalized()
    k.world_sky(zenith=(0.35, 0.5, 0.8), horizon=(1.0, 0.85, 0.6), ground=(0.3, 0.25, 0.2), strength=1.0, sun_dir=sd,
                sun_color=(1.0, 0.92, 0.7), sun_glow=6.0, glow_size=0.012)
    k.sun(azimuth=180, elevation=58, color=(1.0, 0.9, 0.7), strength=3.0)

    G = Vector((0, 22, 27))
    g = A.garuda(k, tuple(G), span=46, face=180, pitch=18, bank=0, flap=0.4)
    bronze = k.mat("garuda_bronze", (0.28, 0.14, 0.05), 0.4, metal=0.6)
    gold = k.mat("garuda_wing_gold", (0.95, 0.65, 0.2), 0.3, metal=0.8, emit=(1.0, 0.6, 0.2), emit_strength=0.4)
    for i, sl in enumerate(g.material_slots):
        if sl.material and sl.material.name.endswith("_feather"):
            sl.material = bronze
        elif sl.material and sl.material.name.endswith("_edge"):
            sl.material = gold
    k.tag(g, "garuda")
    # warm bounce from below so the bronze undersides read against the bright sky
    k.light("SPOT", (0, 4, 2), color=(1.0, 0.85, 0.65), energy=8000, size=2, target=tuple(G), spot=60)
    k.light("AREA", (0, -3, 0.5), color=(1.0, 0.8, 0.6), energy=300, size=3, target=(0, 2.6, 3.3))
    k.light("POINT", tuple(G + Vector((0, 8, 6))), color=(1.0, 0.95, 0.8), energy=20000, size=6)

    k.tag(A.cloud_cards(k, (0, 55, 42), (90, 15, 40), 40, r=(14, 26), c1=(1.0, 0.85, 0.6), c2=(1.0, 0.98, 0.9),
                        strength=1.1, seed=4, squash=0.6)[0], "clouds")
    k.tag(k.motes(tuple(G), (22, 10, 14), n=260, r=(0.06, 0.16), color=(1.0, 0.8, 0.35), strength=8, seed=3, name="sparks"),
          "sparks")

    # palace roof eave and banners at the bottom edge of frame
    tile = k.mat("eave_tiles", (0.42, 0.26, 0.16), 0.7)
    k.tag(k.box("eave", (40, 2.0, 0.3), (0, 2.6, 3.3), tile, rot=(-14, 0, 0)), "roof")
    k.tag(k.box("eave_beam", (40, 0.3, 0.4), (0, 3.6, 3.4), k.mat("eave_wood", (0.3, 0.12, 0.05), 0.6)), "roof")
    crimson = k.mat("banner_crimson", (0.62, 0.03, 0.03), 0.7)
    pole = k.mat("pole", (0.12, 0.08, 0.05), 0.7)
    for j, (x, y) in enumerate(((-11.0, 8.0), (10.5, 9.0))):
        k.tag(k.cyl(f"pole{j}", 0.12, 14, (x, y, 4), pole, seg=8), "poles")
        top = Vector((x, y, 17.6))
        pts = [top + Vector((0.6 * i * (1 if x < 0 else -1), 0.35 * math.sin(i * 1.2 + j), -0.04 * i * i)) for i in range(8)]
        ws = [1.8, 1.8, 1.7, 1.6, 1.4, 1.2, 0.9, 0.5]
        k.tag(k.ribbon(f"banner{j}", [p - Vector((0, 0, w / 2)) for p, w in zip(pts, ws)], ws, crimson, up=(0, 1, 0)), "banners")
    k.tag(A.leaves(k, (0, 8, 6), (8, 4, 4), n=40, size=0.2, seed=2), "leaves")

    k.camera((0.0, -3.0, 1.2), (0, 24, 25.5), lens=28, roll=3)
    k.post(mist=(80, 300, (1.0, 0.9, 0.7), 0.25), bloom=0.4, bloom_threshold=1.2, posterize=12, ink=0.7, vignette=0.25,
           saturation=1.1, contrast=8)
