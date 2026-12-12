"""CON-0284 Clean 2D cel sakuga duel frame (Bhima vs. Duryodhana / Arjuna strike): medium-wide three-quarter dynamic
thrust of a single warrior in vivid crimson cape and emerald-gold armor against radial electric cobalt/cyan motion-streak
ribbons over a dark #1A1B1E graphic grid."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "2D Cel Sakuga Strike: Warrior on Cobalt-Cyan Speed-Line Backdrop"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dynamic thrusting warrior in vivid crimson cape and emerald-gold armor", src="original_shot_description / lighting_plan", tags=["warrior"], min=0.06),
    dict(item="Radial electric cobalt and cyan speed-line background streaks", src="lighting_plan", tags=["speed_lines"], min=0.22),
    dict(item="High-kinetic impact smear crescent and strike flash", src="camera_plan / vfx_elements", tags=["smear"], min=0.012),
    dict(item="Dark #1A1B1E graphic studio ground", src="lighting_plan", tags=["ground"], min=0.08),
    dict(item="Slight low-angle three-quarter dynamic thrust camera", src="camera_plan", cam=dict(z_max=1.2, lens_max=34)),
    dict(item="Hard two-tone cel rim lighting on crimson cape, emerald armor, gold trim over cobalt/cyan radial streaks", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(284)
    k.render_setup(samples=16, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.015, 0.016, 0.022), horizon=(0.02, 0.024, 0.035), ground=(0.015, 0.016, 0.02), strength=0.9)
    k.sun(azimuth=40, elevation=30, color=(1.0, 0.96, 0.9), strength=3.2, angle=2)
    # dark #1A1B1E floor
    bg_dark = k.mat("sakuga_dark", (0.018, 0.02, 0.026), rough=0.9)
    k.tag(k.plane("sakuga_floor", 30, 30, (0, 3, 0), bg_dark), "ground")
    # radial electric cobalt / cyan speed-line wall behind warrior
    cobalt_m = k.emission("streak_cobalt", (0.08, 0.32, 1.0), 3.2)
    cyan_m = k.emission("streak_cyan", (0.15, 0.88, 1.0), 4.5)
    white_m = k.emission("streak_white", (0.85, 0.96, 1.0), 6.0)
    sp = [k.plane("speed_wall", 28, 16, (0, 8.0, 2.5), bg_dark, rot=(90, 0, 0))]
    cx, cz = 0.3, 1.45
    for i in range(38):
        a = 2 * math.pi * i / 38 + rnd.uniform(-0.04, 0.04)
        r0 = rnd.uniform(0.9, 1.8)
        r1 = rnd.uniform(5.5, 10.5)
        m = white_m if i % 6 == 0 else (cyan_m if i % 2 == 0 else cobalt_m)
        sp.append(k.ribbon(f"streak{i}",
                           [(cx + math.cos(a) * r0, 7.6, cz + math.sin(a) * r0),
                            (cx + math.cos(a) * r1, 7.6, cz + math.sin(a) * r1)],
                           [0.02, rnd.uniform(0.14, 0.36)], m, up=(0, 1, 0)))
    for o in sp:
        o.visible_shadow = False
        k.tag(o, "speed_lines")
    # warrior lunging forward in emerald-gold armor & vivid crimson cape
    k.hero("karna", (0.0, 0.55, 0.0), -25, "sword_draw", scale=1.08, tag_name="warrior")
    em_m = k.mat("emerald_plate", (0.04, 0.56, 0.25), rough=0.28, metal=0.7)
    gold_m = k.mat("gold_trim", (0.95, 0.72, 0.18), rough=0.22, metal=0.92)
    crim_m = k.mat("vivid_crimson", (0.82, 0.04, 0.06), rough=0.55)
    gear = [
        k.sphere("em_pauldron_l", 0.18, (-0.28, 0.55, 1.52), em_m, seg=12, scale=(1.2, 0.9, 0.65)),
        k.sphere("em_pauldron_r", 0.18, (0.28, 0.55, 1.52), em_m, seg=12, scale=(1.2, 0.9, 0.65)),
        k.torus("gold_trim_ring", 0.2, 0.03, (0.0, 0.55, 1.5), gold_m, rot=(15, 0, 0), seg=20, minor=6),
        a4.drape(k, -0.5, 0.55, 1.5, 1.35, 0.85, crim_m, folds=5, depth=0.07, name="sakuga_cape"),
    ]
    for o in gear:
        k.tag(o, "warrior")
    # crisp anime impact smear & burst
    sm = [
        k.smear((0.25, 0.1, 1.38), 1.05, -55, 135, width=0.28, color=(0.4, 0.95, 1.0), strength=9.0, plane_rot=(72, 18, -20), name="strike_smear"),
        k.halo((0.45, -0.15, 1.32), 0.75, color=(1.0, 0.92, 0.55), strength=12.0, face_to=(-0.55, -2.6, 0.78), rings=1, rays=10, name="impact_flash"),
    ]
    for o in sm:
        o.visible_shadow = False
        k.tag(o, "smear")
    k.light("SPOT", (-2.2, -1.8, 2.6), color=(1.0, 0.92, 0.78), energy=450, size=0.2, target=(0, 0.55, 1.3), spot=45)
    k.light("AREA", (2.0, 2.5, 2.2), color=(0.15, 0.82, 1.0), energy=350, size=2.0, target=(0, 0.55, 1.3))
    k.camera((-0.55, -2.55, 0.78), (0.0, 0.6, 1.3), lens=28, roll=-8)
    k.post(posterize=7, ink=0.85, ink_color=(0.015, 0.015, 0.025), bloom=0.55, bloom_threshold=1.1,
           vignette=0.25, contrast=14, saturation=1.25)
