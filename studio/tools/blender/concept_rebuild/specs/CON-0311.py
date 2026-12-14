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
VISUAL = {4: "partial: bright high-key ivory hall, burnished gold circular throne, crimson turban and drapes read; the fur mantle is a dark slate collar ring and the rig's own saffron dhoti/gold armour stand in for crimson velvet robes"}


def _seated(h):
    """enthroned: hips dropped to seat height, knees forward, forearms on the armrests (same as _agent2's seated pose)"""
    from moves import arm
    h.move("torso", (0, 0.25, -0.48))
    h.move("foot_ik.L", (0.12, -0.25, 0)); h.move("foot_ik.R", (-0.12, -0.25, 0))
    arm(h, "L", (0.35, -0.1, -0.9), (0.2, -0.95, 0.0), (0.1, -1.0, 0.0))
    arm(h, "R", (0.35, -0.1, -0.9), (0.2, -0.95, 0.0), (0.1, -1.0, 0.0))
    h.fingers("L", 60); h.fingers("R", 60)


def build(k):
    import _agent4 as a4
    k.POSES.setdefault("seated", _seated)
    k.render_setup(samples=24, style="photoreal", exposure=-0.1)
    k.world_sky(zenith=(0.28, 0.44, 0.68), horizon=(0.84, 0.78, 0.68), ground=(0.35, 0.3, 0.24), strength=1.2)
    k.sun(azimuth=35, elevation=42, color=(1.0, 0.92, 0.78), strength=3.0, angle=8)
    ivory_m = k.mat_noise("ivory_palace", (0.66, 0.62, 0.54), (0.82, 0.78, 0.7), scale=1.5, rough=0.35, bump=0.2)
    crim_m = k.mat("royal_velvet", (0.48, 0.03, 0.04), rough=0.65)
    gold_m = k.mat_noise("throne_gold", (0.68, 0.45, 0.1), (0.96, 0.74, 0.22), scale=8.0, rough=0.4, metal=0.95, bump=0.4)
    fur_m = k.mat_noise("slate_fur", (0.035, 0.04, 0.045), (0.1, 0.105, 0.12), scale=30.0, rough=0.95, bump=0.7)
    # seated royal suitor (Karna rig) on a crimson cushion seat
    seat = k.box("throne_seat", (1.1, 0.8, 0.45), (0, 0.15, 0.22), crim_m)
    h = k.hero("karna", (0.0, 0.15, 0.0), face=-8, pose_name="seated", tag_name="suitor")
    import bpy
    bpy.context.view_layer.update()
    hp = a4.head_point(h, 0.5)
    neck = a4.head_point(h, 0.0)
    # bright ivory palace hall: back wall, columns either side of the throne, crimson drapery
    hall = [
        k.plane("palace_floor", 30, 30, (0, 4, -0.01), ivory_m),
        k.box("palace_back", (22.0, 0.8, 10.0), (0, 3.4, 5.0), ivory_m),
        k.pillar((-1.2, 1.4, 0), h=5.0, r=0.22, m=ivory_m, bands=5, name="sw_pil_l"),
        k.pillar((1.2, 1.4, 0), h=5.0, r=0.22, m=ivory_m, bands=5, name="sw_pil_r"),
        a4.drape(k, -2.6, -1.4, 4.2, 4.2, 2.6, crim_m, folds=5, depth=0.06, name="sw_drape_l"),
        a4.drape(k, 1.4, 2.6, 4.2, 4.2, 2.6, crim_m, folds=5, depth=0.06, name="sw_drape_r"),
    ]
    for o in hall:
        k.tag(o, "hall")
    # ornate circular carved burnished-gold throne relief behind the seated suitor's head
    cz = hp.z - 0.05
    th = [
        k.box("throne_base", (1.5, 1.1, 0.12), (0, 0.2, 0.06), gold_m),
        k.box("throne_back", (1.2, 0.12, 1.0), (0, 0.85, 0.5), gold_m),
        k.disc("throne_mandala", 0.9, (0, 0.95, cz), gold_m, rot=(90, 0, 0), seg=48),
        k.torus("throne_rim", 0.9, 0.06, (0, 0.92, cz), gold_m, rot=(90, 0, 0), seg=48, minor=8),
        k.torus("throne_inner", 0.6, 0.04, (0, 0.92, cz), gold_m, rot=(90, 0, 0), seg=36, minor=6),
    ]
    for i in range(12):
        a = 2 * math.pi * i / 12
        th.append(k.sphere(f"th_boss{i}", 0.05, (math.cos(a) * 0.76, 0.9, cz + math.sin(a) * 0.76), gold_m, seg=10))
    for o in th:
        k.tag(o, "throne")
    k.tag(seat, "throne")
    # slate-gray fur shoulder mantle and crimson velvet turban
    mantle = [
        k.torus("fur_collar", 0.2, 0.07, (neck.x, neck.y + 0.02, neck.z - 0.08), fur_m, rot=(8, 0, 0), seg=24, minor=10),
        k.sphere("fur_mantle", 0.3, (neck.x, neck.y + 0.12, neck.z - 0.3), fur_m, seg=20, scale=(1.05, 0.55, 0.6)),
        k.sphere("velvet_turban", 0.135, (hp.x, hp.y, a4.head_point(h, 0.75).z), crim_m, seg=16, scale=(1.1, 1.1, 0.7)),
        k.torus("turban_band", 0.13, 0.018, (hp.x, hp.y, a4.head_point(h, 0.62).z), gold_m, rot=(6, 0, 0), seg=24, minor=6),
    ]
    for o in mantle:
        k.tag(o, "suitor")
    k.light("AREA", (-1.5, -2.5, 2.4), color=(1.0, 0.94, 0.82), energy=200, size=2.0, target=hp)
    k.light("AREA", (1.8, -1.8, 2.2), color=(0.85, 0.9, 1.0), energy=90, size=2.5, target=hp)
    k.camera((0.15, -2.7, hp.z - 0.45), (0, 0.3, hp.z - 0.2), lens=50, dof_target=hp, fstop=4.0)
    k.post(mist=(8, 40, (0.82, 0.78, 0.7), 0.2), bloom=0.3, bloom_threshold=1.2, vignette=0.22, contrast=8, saturation=1.08)
