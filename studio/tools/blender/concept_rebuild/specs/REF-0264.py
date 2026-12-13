"""REF-0264 Kunti and Karna by the Ganga at night: a high overhead look-down at dark water crowded with overlapping
round floating lanterns (terracotta red, slate blue, ochre, olive), a cluster of glowing golden lotus lamps at the
centre-right lighting two tiny figures standing on the bank, fireflies drifting (all beats: static tableau). The reel is
landscape; TARGET_CELL (1, 4) is a 9:16 strip of it, so the score is rough."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Kunti and Karna among the Ganga River Lanterns"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Overlapping coloured round lanterns on the water", src="start_beats / palette", tags=["lanterns"], min=0.3),
    dict(item="Glowing golden lotus lamps (krathongs)", src="start_beats / lighting", tags=["lotus_lamps"], min=0.01),
    dict(item="Two tiny figures beside the lamps", src="start_beats", tags=["figures"], min=0.0008),
    dict(item="Dark teal-olive water / bank", src="palette", tags=["water"], min=0.05),
    dict(item="Drifting golden sparkle motes", src="vfx_elements", tags=["motes"], min=0.0005),
    dict(item="Static high-angle overhead look-down", src="camera_angle", cam=dict(pitch_max=-45)),
    dict(item="Warm cream-gold lantern glows vs cool muted teal/olive night; painterly", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: dense overlapping muted lanterns (terracotta, slate blue, ochre, olive) over dark water with a warm cream-gold lotus-lamp glow, painterly; the two figures are too tiny to read (coverage just under the bar) and the lanterns read as flat discs more than paper lamps. Landscape reel: cell score rough"}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    cam = Vector((0, -6, 22))
    k.world_sky(zenith=(0.02, 0.04, 0.05), horizon=(0.03, 0.05, 0.05), strength=0.4)
    water = k.mat("river", (0.04, 0.08, 0.07), 0.3, spec=0.5)
    k.tag(k.plane("water", 80, 80, (0, 0, 0), water), "water")
    k.tag(k.sphere("bank", 1.0, (5, -6, -0.3), k.mat_noise("bank_m", (0.05, 0.06, 0.03), (0.12, 0.12, 0.05), scale=3), seg=16,
                   scale=(9, 4, 0.6)), "water")
    cols = [(0.3, 0.1, 0.06), (0.1, 0.13, 0.22), (0.3, 0.22, 0.08), (0.12, 0.16, 0.07), (0.22, 0.14, 0.16)]
    mats = [k.mat(f"lantern_m{i}", c, 0.6, emit=c, emit_strength=0.35) for i, c in enumerate(cols)]
    rim = k.emission("lantern_rim", (1.0, 0.8, 0.5), 2.0)
    rnd = random.Random(11)
    L = []
    for i in range(150):
        x, y = rnd.uniform(-10, 10), rnd.uniform(-9, 14)
        if (x - 4.6) ** 2 + (y + 4.5) ** 2 < 2.4 ** 2:   # keep the bank spot clear: stacked lanterns hid the two figures
            continue
        r = rnd.uniform(0.9, 1.8)
        z = 0.2 + i * 0.012
        L.append(k.sphere(f"lantern{i}", r, (x, y, z), mats[i % 5], seg=24, scale=(1, 1, 0.12)))
        L.append(k.torus(f"lantern_rim{i}", r * 0.95, 0.03, (x, y, z + 0.06), rim if i % 3 == 0 else mats[(i + 2) % 5], seg=32, minor=4))
    _s5.tag_all(k, L, "lanterns")
    gold = k.glow_falloff("lotus_glow", (1.0, 0.8, 0.45), 4, 1.3)
    core = k.emission("lotus_core", (1.0, 0.9, 0.65), 8)
    LT = []
    for i in range(7):
        p = Vector((2.5 + rnd.uniform(-2, 2), -2 + rnd.uniform(-1.2, 1.2), 1.2))
        LT.append(k.sphere(f"lotus{i}", 0.25, p, core, seg=12, scale=(1, 1, 0.6)))
        LT.append(k.sphere(f"lotus_halo{i}", 1.2, p, gold, seg=20, scale=(1, 1, 0.4)))
    for o in LT:
        o.visible_shadow = False
    _s5.tag_all(k, LT, "lotus_lamps")
    k.light("POINT", (2.5, -2, 2.5), color=(1.0, 0.75, 0.4), energy=400, size=1)
    fm = k.mat("figure_m", (0.3, 0.12, 0.08), 0.8)
    F = [_s5.figure(k, (4.3, -4.4, 0.2), fm, h=1.7, cloak=True, name="kunti"), _s5.figure(k, (5.0, -4.6, 0.2), fm, h=1.85, name="karna")]
    _s5.tag_all(k, F, "figures")
    k.tag(k.motes((0, 2, 2), (9, 9, 1.5), n=200, r=(0.03, 0.06), color=(1.0, 0.85, 0.5), strength=12, seed=3, name="motes"), "motes")
    k.camera(tuple(cam), (0.5, 1.5, 0), lens=30)
    k.post(bloom=0.6, bloom_threshold=0.9, kuwahara=5, vignette=0.4, saturation=1.1, contrast=8)
