"""CON-0308 Rangabhoomi / Sabha elder authority close-up (Drona / Bhishma / Kripa): eye-level tight extreme close-up
(forehead tilak to beard/shoulder) of a weathered guru in terracotta-saffron robes with salt-and-pepper beard and
crimson tilak, lit warmly against blurred dark slate-blue arena spectator bokeh."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sabha Elder Close-Up: Weathered Guru vs. Darkened Arena Crowd"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Tight close-up of bearded elder guru in terracotta-saffron robes", src="original_shot_description / lighting_plan", tags=["elder"], min=0.20, where="center"),
    dict(item="Bold crimson forehead tilak on the guru's brow", src="original_shot_description / lighting_plan", tags=["tilak"], min=0.002),
    dict(item="Blurred cool slate-blue arena spectator crowd behind", src="story_purpose / lighting_plan", tags=["crowd"], min=0.20),
    dict(item="Eye-level intense close-up portrait lens with shallow DOF", src="camera_plan / lighting_plan", cam=dict(lens_min=55, dof=True)),
    dict(item="Warm saffron-peach key light separating elder guru from cool darkened charcoal-indigo crowd bokeh", src="lighting_plan", visual=True),
]
VISUAL = {4: "partial: warm key on the elder against a dark charcoal-indigo blurred crowd reads; but the elder is a primitive sage (no elder rig exists), the robe washes to pale peach instead of terracotta-saffron, and the face is a toy-like sphere, far from a weathered live-action close-up"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(308)
    k.render_setup(samples=24, style="photoreal", exposure=0.15)
    k.world_sky(zenith=(0.04, 0.06, 0.12), horizon=(0.12, 0.16, 0.24), ground=(0.03, 0.04, 0.08), strength=1.0)
    k.sun(azimuth=40, elevation=45, color=(0.45, 0.58, 0.85), strength=1.2, angle=25)
    # cool charcoal-indigo darkened arena spectator crowd in soft background bokeh
    crowd_m = k.mat_noise("arena_spectator", (0.04, 0.05, 0.09), (0.12, 0.14, 0.22), scale=2.0, rough=0.85)
    cr = [k.box("arena_tiers", (18.0, 2.0, 6.0), (0, 6.5, 1.5), k.mat("tier_slate", (0.03, 0.04, 0.07), rough=0.9))]
    for row, y in enumerate((3.8, 5.0)):
        cr += k.soldier_line(-3.6, 3.6, y, 10, "krk_pandava_archer" if row == 0 else "krk_kaurava_soldier",
                             m=crowd_m, seed=308 + row, face=0, tag_name="crowd")
        for o in cr[-10:]:
            o.location.z = 0.25 + row * 0.45
    for o in cr:
        k.tag(o, "crowd")
    # elder guru (scaled sage head/shoulders + detailed crimson tilak & terracotta-saffron robe)
    skin_m = k.mat_noise("elder_skin", (0.42, 0.22, 0.12), (0.56, 0.32, 0.18), scale=12.0, rough=0.45, bump=0.25)
    robe_m = k.mat_noise("terracotta_saffron", (0.68, 0.24, 0.04), (0.88, 0.42, 0.08), scale=6.0, rough=0.75)
    beard_m = k.mat_noise("salt_pepper", (0.12, 0.12, 0.12), (0.55, 0.55, 0.53), scale=24.0, rough=0.7, bump=0.4)
    # build elder guru standing so his head-to-chest sits cleanly at z=1.45..1.85
    gu = a4.sage(k, (0.0, 0.0, 0.25), face=0, seated=False, skin=skin_m, cloth=robe_m, beard=True, look_up=0, palms=False, scale=1.18, name="elder_guru")
    # drape terracotta-saffron shoulder shawl + grey hair crown
    shawl = a4.drape(k, -0.3, 0.3, 1.9, 0.6, -0.2, robe_m, folds=5, depth=0.04, name="guru_shawl")
    beard_full = k.cyl("salt_beard", 0.1, 0.28, (0.0, -0.1, 2.09), beard_m, seg=14, r2=0.02, rot=(-168, 0, 0))
    # sage head centre z = 0.25 + 1.18 * (0.9 + 0.72) = 2.16; dark eyes and brows so the close-up reads as a face
    eye_m = k.mat("guru_eye", (0.02, 0.015, 0.012), rough=0.3)
    feats = [k.sphere(f"guru_eye{sx}", 0.016, (sx * 0.048, -0.122, 2.18), eye_m) for sx in (-1, 1)]
    feats += [k.box(f"guru_brow{sx}", (0.05, 0.012, 0.012), (sx * 0.05, -0.124, 2.205), beard_m) for sx in (-1, 1)]
    # terracotta robe over both shoulders (the sage body is bare-chested)
    feats.append(k.sphere("guru_robe_sh", 0.25, (0.0, 0.01, 1.885), robe_m, scale=(1.15, 0.68, 0.4)))
    for o in (gu, shawl, beard_full, *feats):
        k.tag(o, "elder")
    # bold crimson U-tilak on brow
    tilak_m = k.mat("crimson_tilak", (0.78, 0.04, 0.03), rough=0.4, emit=(0.5, 0.02, 0.02), emit_strength=0.4)
    tilak = k.box("guru_tilak", (0.032, 0.014, 0.075), (0.0, -0.128, 2.245), tilak_m)
    k.tag(tilak, "tilak")
    # warm saffron-peach key light on the guru
    k.light("AREA", (-0.85, -1.1, 2.35), color=(1.0, 0.82, 0.62), energy=45, size=0.9, target=(0, 0, 2.1))
    k.light("AREA", (0.95, -0.9, 2.2), color=(1.0, 0.74, 0.48), energy=20, size=1.1, target=(0, 0, 2.1))
    k.camera((0.05, -2.15, 2.06), (0.0, 0.0, 2.04), lens=72, dof_target=(0.0, -0.12, 2.12), fstop=1.8)
    k.post(mist=(3.0, 14.0, (0.06, 0.08, 0.16), 0.45), vignette=0.32, contrast=8, saturation=1.08)
