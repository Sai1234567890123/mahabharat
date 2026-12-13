"""CON-0311 Panchala Swayamvara hall: slight low-angle medium close-up of a proud royal suitor in layered crimson
velvet and slate-gray fur mantle framed before an ornate circular carved gold throne relief and bright ivory
palace columns."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Swayamvara Hall: Royal Suitor Before Ornate Circular Gold Throne"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Proud royal suitor in crimson velvet and slate-gray fur shoulder mantle", src="original_shot_description / lighting_plan", tags=["suitor"], min=0.14, where="center"),
    dict(item="Ornate circular carved burnished-gold throne relief behind the suitor", src="original_shot_description / story_purpose", tags=["throne"], min=0.12),
    dict(item="Ivory palace hall columns and crimson drapery in bright daylight", src="lighting_plan", tags=["hall"], min=0.16),
    dict(item="Slight low-angle medium close-up framing", src="camera_plan", cam=dict(lens_min=40)),
    dict(item="Bright opulent palace lighting on royal crimson velvet, burnished gold relief, slate-gray fur, and ivory columns", src="lighting_plan", visual=True),
]
VISUAL = {4: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.28, 0.44, 0.68), horizon=(0.84, 0.78, 0.68), ground=(0.35, 0.3, 0.24), strength=1.35)
    k.sun(azimuth=35, elevation=42, color=(1.0, 0.92, 0.78), strength=3.4, angle=8)
    # bright ivory palace hall columns & crimson drapery
    ivory_m = k.mat_noise("ivory_palace", (0.72, 0.68, 0.6), (0.88, 0.84, 0.76), scale=1.5, rough=0.35, bump=0.2)
    crim_m = k.mat("royal_velvet", (0.48, 0.03, 0.04), rough=0.65)
    hall = [
        k.plane("palace_floor", 30, 30, (0, 4, 0), ivory_m),
        k.box("palace_back", (22.0, 0.8, 10.0), (0, 7.5, 5.0), ivory_m),
        k.pillar((-2.4, 4.5, 0), h=6.5, r=0.4, m=ivory_m, bands=5, name="sw_pil_l"),
        k.pillar((2.4, 4.5, 0), h=6.5, r=0.4, m=ivory_m, bands=5, name="sw_pil_r"),
        a4.drape(k, -3.6, -2.5, 6.2, 5.5, 4.8, crim_m, folds=5, depth=0.06, name="sw_drape_l"),
        a4.drape(k, 2.5, 3.6, 6.2, 5.5, 4.8, crim_m, folds=5, depth=0.06, name="sw_drape_r"),
    ]
    for o in hall:
        k.tag(o, "hall")
    # ornate circular carved burnished-gold throne relief behind the suitor
    gold_m = k.mat_noise("throne_gold", (0.68, 0.45, 0.1), (0.96, 0.74, 0.22), scale=8.0, rough=0.22, metal=0.95, bump=0.4)
    th = [
        k.box("throne_base", (1.8, 1.2, 0.5), (0, 0.5, 0.25), gold_m),
        k.box("throne_seat", (1.2, 0.9, 0.55), (0, 0.45, 0.75), crim_m),
        k.disc("throne_mandala", 1.15, (0, 1.05, 1.85), gold_m, rot=(90, 0, 0), seg=48),
        k.torus("throne_rim", 1.15, 0.08, (0, 1.02, 1.85), gold_m, rot=(90, 0, 0), seg=48, minor=8),
        k.torus("throne_inner", 0.78, 0.05, (0, 1.0, 1.85), gold_m, rot=(90, 0, 0), seg=36, minor=6),
    ]
    for i in range(12):
        a = 2 * math.pi * i / 12
        th.append(k.sphere(f"th_boss{i}", 0.075, (math.cos(a) * 0.96, 0.96, 1.85 + math.sin(a) * 0.96), gold_m, seg=10))
    for o in th:
        k.tag(o, "throne")
    # seated/poised royal suitor in crimson velvet, slate-gray fur mantle, & gold turban crown
    fur_m = k.mat_noise("slate_fur", (0.14, 0.15, 0.17), (0.32, 0.34, 0.38), scale=18.0, rough=0.92, bump=0.55)
    h = k.hero("karna", (0.0, 0.15, 0.0), -12, "stand", scale=1.02, tag_name="suitor")
    head = a4.head_point(h, 0.85)
    mantle = [
        a4.drape(k, -0.38, 0.38, 1.56, 0.85, 0.35, fur_m, folds=6, depth=0.06, name="fur_mantle"),
        k.torus("fur_collar", 0.22, 0.065, (0.0, 0.15, 1.52), fur_m, rot=(15, 0, 0), seg=24, minor=10),
        k.sphere("velvet_turban", 0.145, (head.x, head.y, head.z + 0.02), crim_m, seg=16, scale=(1.15, 1.15, 0.72)),
        k.torus("turban_band", 0.14, 0.02, (head.x, head.y, head.z - 0.02), gold_m, rot=(10, 0, 0), seg=24, minor=6),
    ]
    for o in mantle:
        k.tag(o, "suitor")
    k.light("AREA", (-1.5, -2.5, 2.4), color=(1.0, 0.94, 0.82), energy=220, size=2.0, target=(0, 0.2, 1.55))
    k.light("AREA", (1.8, -1.8, 2.2), color=(0.85, 0.9, 1.0), energy=120, size=2.5, target=(0, 0.2, 1.55))
    k.camera((0.18, -2.05, 1.38), (0.0, 0.2, 1.58), lens=48, dof_target=(0, 0.15, 1.58), fstop=4.0)
    k.post(mist=(8, 40, (0.82, 0.78, 0.7), 0.25), bloom=0.35, bloom_threshold=1.2, vignette=0.22, contrast=8, saturation=1.08)
