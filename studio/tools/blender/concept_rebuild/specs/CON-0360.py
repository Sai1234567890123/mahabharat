"""CON-0360 Drona's Gurukul martial training (classic 90s cel-shaded fighting anime look): warrior in primary red
tunic and clean white hand-wraps throwing multi-hit curved white punch/mace smear arcs inside a sunlit ochre-yellow
wooden training hall with ring posts and full-frame white radial speed-lines."""
import math
import random

TITLE = "Gurukul training anime: red-tuniced warrior throwing white smear arcs & speed-lines"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior in primary red tunic and white wraps throwing fast strikes", src="description / palette", tags=["warrior"], min=0.05),
    dict(item="Sunlit ochre-yellow Gurukul training hall walls and floor", src="palette / lighting", tags=["gurukul_hall"], min=0.25),
    dict(item="Wooden training ring corner posts and ropes", src="description", tags=["ring_posts"], min=0.04),
    dict(item="Bold curved white multi-strike motion-smear arcs", src="vfx", tags=["smear_arcs"], min=0.015),
    dict(item="Crisp white radial speed-line impact streaks", src="vfx / art style", tags=["speed_lines"], min=0.01),
    dict(item="Slightly low dynamic training ring angle", src="camera", cam=dict(z_min=0.9, z_max=1.8, pitch_min=-5, pitch_max=10)),
    dict(item="Classic cel-shaded flat daylight contrast with primary red, clean white wraps, and ochre-yellow walls", src="palette", visual=True),
]
VISUAL = {6: "partial: flat sunny ochre hall, primary-red warrior with ink outline and bold white smear arcs read as cel anime; the white wraps are grey balls and the speed lines render as grey rods, not crisp white strokes"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.58, 0.72), horizon=(0.88, 0.78, 0.56), ground=(0.42, 0.34, 0.18), strength=1.0)
    k.sun(azimuth=-35, elevation=46, color=(1.0, 0.95, 0.84), strength=3.8)

    ochre_wall = k.mat_noise("gurukul_ochre", (0.74, 0.54, 0.18), (0.86, 0.66, 0.26), scale=2.5, rough=0.8)
    wood_fl = k.mat_noise("gurukul_wood", (0.36, 0.24, 0.12), (0.50, 0.35, 0.18), scale=3.0, rough=0.65)
    post_m = k.mat("ring_wood", (0.20, 0.12, 0.06), rough=0.75)
    rope_m = k.mat("ring_rope", (0.86, 0.84, 0.78), rough=0.7)

    # Sunlit ochre-yellow Gurukul hall walls, ceiling beams, and wooden floor
    hall_parts = [
        k.plane("ring_floor", 18.0, 18.0, (0.0, 2.0, 0.0), wood_fl),
        k.box("wall_back", (18.0, 0.5, 7.0), (0.0, 7.5, 3.5), ochre_wall),
        k.box("wall_right", (0.5, 18.0, 7.0), (6.5, 2.0, 3.5), ochre_wall),
        k.box("win_frame", (5.5, 0.6, 2.6), (1.0, 7.3, 3.4), k.emission("win_sun", (0.98, 0.94, 0.80), 4.0)),
    ]
    for o in hall_parts:
        k.tag(o, "gurukul_hall")

    # Training ring corner posts & taut ropes
    for px, py in ((-2.4, -0.6), (2.4, -0.6), (-2.4, 4.2), (2.4, 4.2)):
        post = k.cyl(f"rpost_{px}_{py}", 0.11, 1.55, (px, py, 0.0), post_m, seg=12)
        k.tag(post, "ring_posts")
    for rz in (0.55, 0.95, 1.35):
        r_back = k.cyl(f"r_b{rz}", 0.022, 4.8, (-2.4, 4.2, rz), rope_m, seg=8, rot=(0, 90, 0))
        r_right = k.cyl(f"r_r{rz}", 0.022, 4.8, (2.4, -0.6, rz), rope_m, seg=8, rot=(-90, 0, 0))
        k.tag(r_back, "ring_posts")
        k.tag(r_right, "ring_posts")

    # Warrior in primary red tunic and white hand-wraps throwing rapid strikes
    red_tunic = k.mat("primary_red", (0.78, 0.08, 0.06), rough=0.65)
    wraps_w = k.mat("white_wraps", (0.94, 0.94, 0.96), rough=0.7)
    bhima = k.hero("karna", (0.0, 1.4, 0.0), -42, "sword_draw", tag_name="warrior", silhouette=red_tunic)
    A.slim(bhima, 1)
    for side in ("L", "R"):
        hp = A.hand(bhima, side)
        wr = k.sphere(f"wrap_{side}", 0.09, tuple(hp), wraps_w, seg=10)
        k.tag(wr, "warrior")

    # Bold curved white multi-arm motion-smear arcs
    for ai, (r, a0, a1, pr) in enumerate(((0.95, -40, 110, (75, 15, -20)), (1.15, 20, 175, (85, -18, 15)), (0.85, -90, 45, (65, 28, 10)))):
        sm = k.smear((0.25, 1.3, 1.45), r, a0, a1, width=0.22, color=(0.98, 0.98, 1.0), strength=6.5, plane_rot=pr, name=f"punch_smear{ai}")
        k.tag(sm, "smear_arcs")

    # Crisp white radial speed-line flash streaks
    sp_m = k.emission("radial_speed", (1.0, 1.0, 1.0), 8.0)
    rnd = random.Random(60)
    for si in range(18):
        ang = 2 * math.pi * si / 18 + rnd.uniform(-0.08, 0.08)
        r0, r1 = 1.6, 3.8
        pts = [(0.2 + math.cos(ang) * r0, 3.2, 1.45 + math.sin(ang) * r0 * 0.65),
               (0.2 + math.cos(ang) * r1, 3.2, 1.45 + math.sin(ang) * r1 * 0.65)]
        ln = k.ribbon(f"spd{si}", pts, [0.02, 0.07], sp_m, up=(0, 1, 0))
        ln.visible_shadow = False
        k.tag(ln, "speed_lines")

    k.light("AREA", (-2.0, -2.5, 4.5), (1.0, 0.96, 0.88), 1600, 4.0, target=(0.0, 1.4, 1.3))
    k.camera((-0.9, -2.7, 1.2), (0.15, 1.5, 1.4), lens=32)
    k.post(posterize=8, ink=0.95, contrast=10, saturation=1.12, vignette=0.15)
