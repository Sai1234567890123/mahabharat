"""REF-0342 (reel, start beats): VFX set-extension breakdown, split vertically. Top 'After': the peak relit as a
brooding slate cliff under a storm sky, crowned with a ruined Himalayan hill fort and dark mountain shrine, fog cards
banding its flanks. Bottom 'Before': the same raw grassy mountain plate in flat bright daylight, with colourful
segmentation-mask patches laid over its ridge. Our own Indic fort/shrine, no text. Orthographic comparison camera.
9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Set Extension: Mountain Shrine, Before and After"
TARGET_CELL = None
CHECKLIST = [
    dict(item="After: ruined hill fort and mountain shrine atop the peak", src="art_style / mahabharata_application",
         tags=["citadel"], min=0.015, where="upper_half"),
    dict(item="After: brooding slate cliff under a storm-blue sky (top frame)", src="shot_scale / lighting",
         tags=["after_peak"], min=0.12, where="top"),
    dict(item="Before: raw sunlit grassy mountain plate (bottom frame)", src="shot_scale / start_beats",
         tags=["before_peak"], min=0.12, where="bottom"),
    dict(item="Multi-layer fog cards on the After cliff", src="vfx_elements", tags=["fog"], min=0.03),
    dict(item="Colourful segmentation masks revealed on the ridge", src="start_beats / vfx_elements",
         tags=["masks"], min=0.01),
    dict(item="Vertical split: After over Before with a divider", src="shot_scale", tags=["divider"], min=0.003),
    dict(item="Before flat bright daylight vs After deep cliff shadow, overcast sky, misty rim", src="lighting",
         visual=True),
    dict(item="Before olive green + pale sky; After slate grey, storm blue, moss charcoal, misty white", src="palette",
         visual=True),
]
VISUAL = {
    6: "partial: Before is flat bright daylight, After has a darker relit cliff with side shadow and misty bands; one shared sun so no true overcast relight",
    7: "pass: Before olive green under pale sky; After slate grey, storm blue sky, moss charcoal hill, misty white fog bands",
}

W, H = 60.0, 60.0 * 16 / 9           # frame size in metres (orthographic)
MID = H / 2


def peak(k, A3, z0, y0, rock, fore, tag, seed):
    """the same mountain shape for both panels: main peak, shoulder, foreground hill"""
    P = [A3.crag(k, (2, y0 + 40, z0), (26, 14, 40), rock, seed=seed, strength=0.2, size=0.22, name=tag + "_main"),
         A3.crag(k, (-17, y0 + 50, z0), (16, 10, 24), rock, seed=seed + 1, strength=0.2, size=0.22, name=tag + "_shoulder"),
         A3.crag(k, (5, y0 + 10, z0 - 4), (40, 8, 13), fore, seed=seed + 2, strength=0.06, size=0.3, name=tag + "_hill")]
    for o in P:
        k.tag(o, tag)
    return P


def build(k):
    import bpy
    import _agent3 as A3
    rnd = random.Random(342)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.55, 0.6), horizon=(0.7, 0.72, 0.72), strength=0.6)
    k.sun(azimuth=235, elevation=32, color=(1.0, 0.95, 0.88), strength=3.0)
    # ---- Before (bottom panel, near): bright olive grass plate under a pale sky
    grass = k.mat_noise("grass_plate", (0.33, 0.42, 0.14), (0.5, 0.56, 0.22), scale=0.15, bump=0.3)
    grass2 = k.mat_noise("grass_fore", (0.38, 0.48, 0.16), (0.55, 0.6, 0.25), scale=0.3)
    peak(k, A3, 0.0, 0.0, grass, grass2, "before_peak", 7)
    sky_b = k.emission("sky_before", (0.62, 0.78, 0.92), 1.0)
    k.tag(k.plane("sky_before", W + 6, MID, (0, 150, MID / 2), sky_b, rot=(90, 0, 0)), "sky_before")
    # segmentation masks: flat translucent ID patches over the ridge's right flank
    M = []
    cols = [(1.0, 0.1, 0.8), (0.0, 0.9, 1.0), (1.0, 0.9, 0.0), (0.2, 1.0, 0.3), (1.0, 0.35, 0.1)]
    for i in range(7):
        c = cols[i % len(cols)]
        x, z = 4 + (i % 3) * 7 + rnd.uniform(-1, 1), 10 + (i // 3) * 8 + rnd.uniform(-1, 1)
        M.append(k.plane(f"mask{i}", rnd.uniform(5, 8), rnd.uniform(4, 6), (x, -5, z),
                         k.emission(f"mask_m{i}", c, 1.2, alpha=0.55), rot=(90, 0, rnd.uniform(-20, 20))))
    for o in M:
        o.visible_shadow = False
        k.tag(o, "masks")
    # ---- After (top panel, far behind the Before sky card): slate cliff, ruined fort, shrine, fog, storm sky
    z0, y0 = MID + 1.0, 220.0
    slate = k.mat_noise("slate", (0.13, 0.15, 0.17), (0.28, 0.3, 0.31), scale=0.12, bump=0.7)
    moss = k.mat_noise("moss_charcoal", (0.08, 0.1, 0.08), (0.17, 0.19, 0.15), scale=0.3, bump=0.5)
    peak(k, A3, z0, y0, slate, moss, "after_peak", 7)
    stone = k.mat_noise("fort_stone", (0.2, 0.2, 0.21), (0.33, 0.33, 0.33), scale=1.5, bump=0.5)
    top = z0 + 37.0
    C = []
    C.append(k.box("fort_base", (20, 10, 5), (2, y0 + 36, top - 1.5), stone))
    for i, x in enumerate((-8, -2.5, 6.5, 11)):          # broken towers of uneven height
        hgt = (9, 6, 11, 5)[i]
        C.append(k.cyl(f"tower{i}", 1.7, hgt, (x, y0 + 34, top), stone, seg=10, r2=1.4, smooth=False))
        for j in range(5):                                # crenels, a few missing
            if (i + j) % 3:
                a = 2 * math.pi * j / 5
                C.append(k.box(f"cren{i}_{j}", (0.6, 0.6, 0.9), (x + math.cos(a) * 1.3, y0 + 34 + math.sin(a) * 1.3,
                                                                 top + hgt + 0.4), stone))
    C.append(k.box("wall_l", (6, 1, 4), (-5.2, y0 + 33, top + 2), stone))
    C.append(k.box("wall_r", (5, 1, 3), (8.7, y0 + 33, top + 1.5), stone))
    C.append(k.spire((2, y0 + 37, top + 2), h=14, r=3.0, m=stone, name="shrine"))
    for o in C:
        k.tag(o, "citadel")
    sky_a = k.emission("sky_after", (0.2, 0.25, 0.32), 1.0)
    k.tag(k.plane("sky_after", W + 6, MID + 2, (0, 400, MID + MID / 2), sky_a, rot=(90, 0, 0)), "sky_after")
    cloud = k.emission("storm_cloud", (0.34, 0.38, 0.44), 1.0, alpha=0.5)
    for i in range(5):
        o = k.sphere(f"storm{i}", 1, (rnd.uniform(-25, 25), 380, H - rnd.uniform(3, 12)), cloud,
                     scale=(rnd.uniform(10, 16), 2, rnd.uniform(3, 5)))
        o.visible_shadow = False
        k.tag(o, "sky_after")
    fogm = k.emission("fog_card", (0.85, 0.88, 0.9), 1.0, alpha=0.08)
    for i, (z, y) in enumerate(((z0 + 6, y0 - 2), (z0 + 15, y0 + 20), (z0 + 24, y0 + 30), (z0 + 3, y0 + 45))):
        for j in range(5):                     # stacked thin cards -> soft-edged fog band
            o = k.plane(f"fog{i}_{j}", W + 10, (4.5 + i) * (1 - j * 0.17), (rnd.uniform(-6, 6), y - j * 0.5, z), fogm,
                        rot=(90, 0, 0))
            o.visible_shadow = False
            k.tag(o, "fog")
    # cool rim from behind-left on the After cliff only (far away, falls off before the Before plate)
    k.light("SPOT", (-60, y0 + 120, top + 40), (0.75, 0.85, 1.0), 4.0e6, 2, target=(0, y0 + 30, top), spot=30)
    # divider bar
    k.tag(k.box("divider", (W + 6, 0.5, 0.45), (0, -40, MID + 0.5), k.emission("div_m", (0.95, 0.95, 0.95), 1.0)),
          "divider")
    cam = k.camera((0, -300, H / 2), (0, 0, H / 2), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = H
    k.post(contrast=6, vignette=0.1)
