"""CON-0295 Deccan granite batholith / Rishi Ashrama hilltop establishing shot: extreme wide elevated drone pullback
linking a tiny lone figure on a pale granite foreground ledge to a colossal rounded weathered granite monolith with
dark vertical water streaks above lush emerald Deccan hills and monsoon slate-silver storm clouds."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Deccan Granite Monolith: Drone Pullback Over Ashrama Ledge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal rounded granite monolith with weathered dark mineral streaks", src="original_shot_description / lighting_plan", tags=["monolith"], min=0.18),
    dict(item="Pale granite foreground ledge overlooking the forest drop", src="original_shot_description / lighting_plan", tags=["ledge"], min=0.08, where="bottom"),
    dict(item="Tiny lone figure standing on the pale granite ledge for scale", src="original_shot_description / camera_plan", tags=["figure"], min=0.002),
    dict(item="Lush emerald Deccan forest canopy and distant hills below", src="original_shot_description / lighting_plan", tags=["forest"], min=0.14),
    dict(item="Elevated wide aerial drone pullback perspective", src="camera_plan", cam=dict(z_min=8.0, lens_max=32)),
    dict(item="Soft overcast monsoon skylight with pale granite cream, charcoal rock striations, deep emerald canopy, and slate-silver clouds", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def build(k):
    rnd = random.Random(295)
    k.render_setup(samples=20, style="photoreal", exposure=0.1)
    k.world_sky(zenith=(0.28, 0.34, 0.4), horizon=(0.68, 0.72, 0.75), ground=(0.06, 0.16, 0.08), strength=1.35)
    k.sun(azimuth=50, elevation=48, color=(0.94, 0.96, 0.98), strength=2.6, angle=25)
    # lush emerald Deccan forest valley & distant hills
    em_m = k.mat_noise("deccan_emerald", (0.04, 0.14, 0.05), (0.1, 0.26, 0.09), scale=0.12, rough=0.82, bump=0.6)
    bark_m = k.mat("dec_bark", (0.1, 0.07, 0.04), rough=0.9)
    hills = [
        k.plane("valley_floor", 380, 380, (0, 60, -18.0), em_m),
        k.mountains((0, 110, -18.0), width=220, height=28, depth=35, m=em_m, seed=295, peaks=8),
    ]
    for i in range(14):
        tx, ty = rnd.uniform(-28, 28), rnd.uniform(12, 48)
        tr, ca = k.tree((tx, ty, -18.0), h=14, trunk_r=0.7, canopy_r=6.5, bark=bark_m, leaf=em_m, seed=i + 3)
        hills += [tr, ca]
    for o in hills:
        k.tag(o, "forest")
    # colossal rounded granite batholith monolith with vertical water streaks (axis_scale Z stretch)
    mono_m = k.mat_noise("batholith_granite", (0.12, 0.11, 0.11), (0.48, 0.44, 0.39), scale=0.15, rough=0.68, bump=0.75)
    mono = [
        k.sphere("monolith_dome", 22.0, (4.0, 56.0, -4.0), mono_m, seg=36, scale=(1.45, 1.0, 1.35)),
        k.sphere("monolith_shoulder", 14.0, (-16.0, 58.0, -9.0), mono_m, seg=24, scale=(1.2, 1.0, 0.9)),
    ]
    for o in mono:
        k.displace(o, strength=1.2, size=4.0, seed=295)
        k.tag(o, "monolith")
    # pale granite foreground ledge
    pale_m = k.mat_noise("pale_granite", (0.48, 0.45, 0.4), (0.72, 0.68, 0.6), scale=0.6, rough=0.75, bump=0.5)
    ledge = k.sphere("fg_granite_ledge", 7.5, (-3.5, 2.5, -2.2), pale_m, seg=24, scale=(1.5, 1.1, 0.4))
    k.displace(ledge, strength=0.35, size=1.4, seed=9)
    k.tag(ledge, "ledge")
    # tiny lone figure standing on the pale granite ledge
    k.hero("arjuna", (-3.2, 2.2, 0.65), 140, "stand", scale=1.0, tag_name="figure")
    k.camera((-7.5, -12.5, 10.5), (0.5, 38.0, 4.5), lens=24)
    k.post(mist=(28, 150, (0.64, 0.68, 0.72), 0.48), bloom=0.2, bloom_threshold=1.3, vignette=0.22, contrast=8, saturation=1.08)
