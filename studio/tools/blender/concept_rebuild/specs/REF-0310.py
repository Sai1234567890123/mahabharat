"""REF-0310 Hastinapura / Indraprastha royal court ceremonial density (9:16 vertical adaptation of REF-0310): rich
maximalist portrait of a caparisoned royal war elephant adorned with burnished gold forehead armor, crimson-turmeric
silk caparison, and gilded palace banners against a deep maroon #4A0E12 velvet court backdrop."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Royal Caparisoned Elephant: Burnished Gold & Maroon Court"
TARGET_CELL = (6, 3)
CHECKLIST = [
    dict(item="Caparisoned royal war elephant centered in ceremonial front-3/4 view", src="end_beats / blender_tasks", tags=["elephant"], min=0.22, where="center"),
    dict(item="Burnished gold forehead armor plate and gilded tusks", src="blender_tasks / palette", tags=["gold_armor"], min=0.04),
    dict(item="Vibrant crimson, turmeric gold, and peacock-cyan ceremonial cloth drapes", src="palette / blender_tasks", tags=["textiles"], min=0.06),
    dict(item="Deep maroon #4A0E12 court archway backdrop", src="palette / lighting", tags=["backdrop"], min=0.30),
    dict(item="Eye-level royal ceremonial showcase lens", src="camera_angle", cam=dict(lens_min=35)),
    dict(item="Rich studio court lighting over deep maroon, vermilion crimson, turmeric gold, and peacock cyan brocade", src="lighting / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=22, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.14, 0.015, 0.02), horizon=(0.24, 0.025, 0.03), ground=(0.08, 0.01, 0.01), strength=1.0)
    # deep maroon #4A0E12 velvet palace court archway backdrop
    maroon_m = k.mat_noise("deep_maroon", (0.14, 0.012, 0.018), (0.28, 0.028, 0.036), scale=2.5, rough=0.75)
    gold_m = k.mat_noise("brocade_gold", (0.72, 0.48, 0.1), (1.0, 0.78, 0.24), scale=12.0, rough=0.2, metal=0.95, bump=0.3)
    bk = [
        k.plane("court_floor", 24, 24, (0, 2, 0), maroon_m),
        k.box("maroon_wall", (14.0, 0.6, 12.0), (0, 4.8, 5.5), maroon_m),
        k.arch((-2.4, 3.8, 4.8), (2.4, 3.8, 4.8), 1.6, 0.35, gold_m, name="court_arch", pointed=1.0),
    ]
    for o in bk:
        k.tag(o, "backdrop")
    # royal war elephant centered
    ele_m = k.mat_noise("royal_elephant_skin", (0.09, 0.08, 0.08), (0.18, 0.16, 0.15), scale=8.0, rough=0.72, bump=0.5)
    el = k.kit("krk_war_elephant", (0.0, 1.2, 0.0), face=-12, scale=1.25, m=ele_m)
    k.tag(el, "elephant")
    # burnished gold forehead armor shield, crown & gilded tusk bands
    ga = [
        k.box("forehead_plate", (0.62, 0.12, 1.15), (-0.18, -0.38, 2.35), gold_m, rot=(18, 0, -12)),
        k.torus("tusks_ring_l", 0.1, 0.025, (-0.42, -0.68, 1.55), gold_m, rot=(45, 0, 0), seg=20, minor=6),
        k.torus("tusks_ring_r", 0.1, 0.025, (0.08, -0.78, 1.55), gold_m, rot=(45, 0, 0), seg=20, minor=6),
        k.cyl("howdah_crown", 0.35, 0.55, (0.0, 1.2, 4.45), gold_m, seg=12, r2=0.05),
    ]
    for o in ga:
        k.tag(o, "gold_armor")
    # vibrant crimson, turmeric gold & peacock cyan brocade drapes
    broc_m = a4.palette_mat("royal_brocade", [(0.82, 0.06, 0.06), (0.95, 0.68, 0.08), (0.04, 0.58, 0.68), (0.06, 0.52, 0.22)],
                            scale=6.0, kind="checker", rough=0.45, metal=0.35)
    tx = [
        a4.drape(k, -0.85, 0.85, 3.1, 1.6, 0.25, broc_m, folds=6, depth=0.06, name="caparison_front"),
        a4.drape(k, -2.5, -1.7, 5.2, 4.5, 3.6, broc_m, folds=4, depth=0.05, name="banner_l"),
        a4.drape(k, 1.7, 2.5, 5.2, 4.5, 3.6, broc_m, folds=4, depth=0.05, name="banner_r"),
    ]
    for o in tx:
        k.tag(o, "textiles")
    k.light("AREA", (-2.2, -3.5, 3.5), color=(1.0, 0.88, 0.68), energy=550, size=2.5, target=(0, 0.8, 2.2))
    k.light("AREA", (2.4, -2.5, 3.0), color=(1.0, 0.72, 0.42), energy=320, size=2.5, target=(0, 0.8, 2.2))
    k.camera((0.0, -4.8, 2.15), (0.0, 1.0, 2.35), lens=38)
    k.post(bloom=0.4, bloom_threshold=1.1, vignette=0.35, contrast=10, saturation=1.18)
