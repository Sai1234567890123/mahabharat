"""CON-0263 Bhagavad Gita / Brahmastra dream sequence: manga/graphic-novel monochrome ink-wash painting ruptured
by a blinding vertical column of golden heavenly radiance descending toward an inked battlefield over Ravana's
foreground ink-wash silhouette."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Monochrome Ink-Wash World Ruptured by Golden Divine Descent"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Foreground ink-wash antagonist silhouette framing the left edge", src="original_shot_description", tags=["antagonist"], min=0.06, where="left"),
    dict(item="Blinding vertical column of golden heavenly radiance rupturing the monochrome sky", src="lighting_plan", tags=["divine_beam"], min=0.04, where="right"),
    dict(item="Distant divine descent figure/emblem inside the golden beam", src="original_shot_description", tags=["descent"], min=0.003),
    dict(item="Monochrome ink-washed battlefield ridge and ruins", src="lighting_plan / style", tags=["ground"], min=0.14),
    dict(item="Wide-angle dramatic storyboard framing", src="original_shot_description / camera_plan", cam=dict(lens_max=28)),
    dict(item="High-contrast black-and-white ink wash punctuated solely by incandescent gold beams and crimson accents", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(263)
    k.render_setup(samples=18, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.06, 0.07), horizon=(0.74, 0.73, 0.69), ground=(0.08, 0.08, 0.08), strength=1.0)
    ink_light = a4.ink_hatch_mat("ink_ground", light_dir=(0.2, 0.8, 0.5), tone=0.18, scale=26.0,
                                 paper=(0.9, 0.89, 0.84), ink=(0.02, 0.02, 0.02))
    ink_dark = a4.ink_hatch_mat("ink_dark", light_dir=(0.2, 0.9, 0.2), tone=0.58, scale=32.0,
                                paper=(0.35, 0.35, 0.34), ink=(0.01, 0.01, 0.01))
    ink_sky = a4.ink_hatch_mat("ink_clouds", light_dir=(0.3, -0.4, 0.8), tone=0.28, scale=20.0,
                               paper=(0.82, 0.81, 0.78), ink=(0.03, 0.03, 0.03))
    # inked battlefield terrain & distant mountains
    g = k.plane("ink_earth", 260, 260, (0, 60, 0), ink_light)
    k.tag(g, "ground")
    mtn = k.mountains((0, 75, 0), width=140, height=24, depth=18, m=ink_dark, seed=263, peaks=9)
    k.tag(mtn, "ground")
    # ink-wash storm cloud masses parting around the beam
    for i, (cx, cy, cz, rx) in enumerate([(-12, 34, 16, 8), (-5, 36, 18, 6), (11, 35, 16, 7), (-18, 40, 12, 9)]):
        cl = k.sphere(f"ink_cloud{i}", rx, (cx, cy, cz), ink_sky, seg=18, scale=(1.5, 0.7, 0.6))
        k.displace(cl, strength=1.2, size=1.8, seed=i + 10)
        k.tag(cl, "ground")
    # distant silhouette soldiers facing the impact
    sold = k.soldier_line(-8, 1, 18, 8, "krk_kaurava_soldier", m=ink_dark, seed=3, face=180, tag_name="ground")
    # foreground over-the-shoulder ink-wash antagonist (Ravana/Duryodhana silhouette) on left
    ant = k.hero("karna", (-1.5, -0.35, -0.15), 160, "sword_draw", scale=1.22, tag_name="antagonist", silhouette=ink_dark)
    sw = k.sword((-1.1, -0.15, 1.05), length=1.45, m=ink_dark, rot=(-35, 15, 20), name="ant_sword")
    k.tag(sw, "antagonist")
    # blinding vertical column of golden heavenly radiance on the right-midground (y=26, x=2.4)
    gold_core = k.emission("gold_beam_core", (1.0, 0.86, 0.25), 22.0)
    gold_aura = k.glow_falloff("gold_beam_aura", (1.0, 0.72, 0.14), 5.5, 1.8)
    crimson_m = k.emission("crimson_accent", (0.9, 0.08, 0.05), 8.0)
    bx, by = 2.4, 26.0
    bm_objs = [
        k.cyl("beam_core", 0.9, 34, (bx, by, 0), gold_core, seg=24),
        k.cyl("beam_halo", 2.8, 34, (bx, by, 0), gold_aura, seg=24),
    ]
    bm_objs += k.shock_rings((bx, by, 0.08), (2.2, 4.2, 6.8), color=(1.0, 0.78, 0.18), strength=10.0, thick=0.08, name="beam_ring")
    bm_objs += k.light_rays((bx, by, 28), (bx, by, 0), n=8, length=28, spread=10, width=(0.4, 1.5),
                            color=(1.0, 0.82, 0.24), strength=2.0, seed=5)
    # selective crimson accent streaks near the impact base
    for i in range(4):
        a = -0.5 + i * 0.45
        bm_objs.append(k.ribbon(f"crim{i}", [(bx, by, 0.2), (bx + math.cos(a) * 5.0, by - 2.0, 0.4 + i * 0.2)],
                                [0.16, 0.02], crimson_m, up=(0, 0, 1)))
    for o in bm_objs:
        o.visible_shadow = False
        k.tag(o, "divine_beam")
    # descending divine figure/emblem inside the upper column
    desc = [
        k.kit("krk_pandava_archer", (bx, by - 0.5, 6.8), face=0, scale=1.5, m=gold_core),
        k.halo((bx, by + 0.2, 8.1), 1.6, color=(1.0, 0.9, 0.35), strength=14.0, face_to=(-0.5, -3.5, 1.4), rings=2, rays=8),
    ]
    for o in desc:
        o.visible_shadow = False
        k.tag(o, "descent")
    k.light("AREA", (bx, by - 3.0, 8.0), color=(1.0, 0.8, 0.28), energy=1800, size=4.0, target=(-1.5, -0.35, 1.4))
    k.camera((-0.4, -3.4, 1.3), (0.8, 22.0, 4.8), lens=22)
    k.post(posterize=8, ink=0.9, ink_color=(0.02, 0.02, 0.02), bloom=0.75, bloom_threshold=1.2,
           vignette=0.35, contrast=16, saturation=1.15)
