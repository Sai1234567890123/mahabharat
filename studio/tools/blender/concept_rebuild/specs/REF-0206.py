"""REF-0206 Nagapasha light-ring binding in the palace garden (reel 9:16, live-action mythological TV look): a gold-armoured
Arjuna stands braced between vermilion-and-gold garden pillars under red-blossomed trees while concentric glowing
light bands of a binding astra tighten round his torso and arms; bright warm courtyard daylight with heavy additive bloom
on the rings. Eye-level theatrical framing. Original staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Binding astra: light rings tighten in the palace garden"
TARGET_CELL = (3, 6)
CHECKLIST = [
    dict(item="Gold-armoured warrior bound, centred", src="middle_beats", tags=["arjuna"], min=0.08, where="center"),
    dict(item="Concentric glowing light bands around torso and wrists", src="vfx_elements / middle_beats", tags=["rings"], min=0.02),
    dict(item="Vermilion-and-gold garden pillars", src="start_beats / palette", tags=["pillars"], min=0.08),
    dict(item="Red-blossomed garden trees", src="start_beats", tags=["blossoms"], min=0.05),
    dict(item="Eye-level theatrical medium framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=8, lens_min=35)),
    dict(item="Bright warm courtyard daylight with additive bloom around the rings", src="lighting", visual=True),
    dict(item="Palette: vermilion red, ornate gold, emerald green, white-orange glow", src="palette", visual=True),
]
VISUAL = {5: "partial: heavy additive bloom on the three binding rings reads strongly, but the garden is now dim/olive rather than bright warm daylight",
          6: "partial: gold, emerald sash, white-orange glow present; vermilion only in the edge pillars and a few petals (trees cropped out); hedge reads murky green"}


def build(k):
    import math
    import random
    import _s1 as S
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.2, 0.3, 0.45), horizon=(0.5, 0.45, 0.4), ground=(0.15, 0.12, 0.1), strength=0.8)
    k.sun(-35, 50, (1.0, 0.85, 0.65), 2.2)
    k.ground(200, (0.12, 0.08, 0.05), (0.25, 0.16, 0.08), scale=1.0)
    k.box("hedge", (30, 2, 7), (0, 11, 3.5), k.mat_noise("hedge_m", (0.01, 0.05, 0.02), (0.05, 0.12, 0.04), scale=4, rough=0.9))
    h = k.hero("arjuna", (0, 0, 0), 0, "braced")
    # light-band restraints
    ring = k.emission("bind_ring", (1.0, 0.85, 0.45), 30)
    halo_m = k.glow_falloff("bind_glow", (1.0, 0.6, 0.15), 6, 1.5)
    R = []
    for i, z in enumerate((0.95, 1.15, 1.35)):
        R.append(k.torus(f"bind{i}", 0.42, 0.025, (0, 0, z), ring, seg=64, minor=6, rot=(0, 0, 0)))
        R.append(k.sphere(f"bind_glow{i}", 0.55, (0, 0, z), halo_m, seg=24, scale=(1, 1, 0.18)))
    for o in R:
        o.visible_shadow = False
    S.tag_all(R, "rings")
    k.light("POINT", (0, -0.6, 1.2), (1.0, 0.75, 0.35), 150, 0.3)
    # pillars and arches
    gold = k.mat("pillar_gold", (0.85, 0.55, 0.15), rough=0.3, metal=0.8)
    verm = k.mat("pillar_verm", (0.6, 0.06, 0.03), rough=0.5)
    P = []
    for i, (x, y) in enumerate(((-2.2, 1.5), (2.2, 1.5), (-2.6, 5), (2.6, 5), (-3.0, 9), (3.0, 9))):
        P.append(k.pillar((x, y, 0), h=5.5, r=0.32, m=verm if i % 2 == 0 else verm, bands=6, name=f"col{i}"))
        P.append(k.cyl(f"capital{i}", 0.42, 0.4, (x, y, 5.3), gold, seg=16))
        P.append(k.cyl(f"base{i}", 0.45, 0.35, (x, y, 0), gold, seg=16))
    P.append(k.box("lintel", (6.2, 0.5, 0.5), (0, 1.5, 5.9), gold))
    S.tag_all(P, "pillars")
    # red blossom trees behind
    rnd = random.Random(2)
    leaf = k.mat_noise("blossom", (0.55, 0.02, 0.03), (0.9, 0.15, 0.1), scale=3, rough=0.8)
    bark = k.mat("bark", (0.15, 0.08, 0.05), rough=0.9)
    B = []
    for i, (x, y) in enumerate(((-4.5, 7), (0.5, 12), (4.8, 8), (-1.8, 14))):
        B += list(k.tree((x, y, 0), h=6, trunk_r=0.25, canopy_r=2.6, bark=bark, leaf=leaf, seed=i, name=f"tree{i}"))
    B.append(k.motes((0, 6, 3.5), (5, 5, 3), n=120, r=(0.02, 0.04), color=(0.9, 0.1, 0.08), strength=0.5, seed=4, name="petals"))
    S.tag_all(B, "blossoms")
    k.camera((0.15, -3.3, 1.35), (0, 2, 1.25), lens=40)
    k.post(bloom=0.8, bloom_threshold=0.85, contrast=8, saturation=1.2, vignette=0.2, tint=(1.0, 0.9, 0.75, 0.1))
