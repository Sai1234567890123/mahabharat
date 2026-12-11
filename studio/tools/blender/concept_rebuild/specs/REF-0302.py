"""REF-0302 end beat as an original Indraprastha palace-temple view (9:16): symmetrical frame-within-frame through a
dark scalloped sandstone arch toward a sunlit cream-pink temple, its grand stepped entrance and tiered shikharas
with golden kalash finials against a clear azure sky, gold elephant sculptures with crimson trim in the courtyard."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Indraprastha Sabha Court through the Sandstone Arch"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark sandstone arch framing the view (frame-within-frame)", src="end_beats / camera_angle", tags=["arch"], min=0.15),
    dict(item="Tiered stone shikhara spires of the sunlit temple", src="middle/end beats", tags=["shikhara"], min=0.08),
    dict(item="Wide grand stepped temple entrance", src="start/middle beats", tags=["steps"], min=0.03),
    dict(item="Golden elephant sculptures in the courtyard", src="start_beats", tags=["elephants"], min=0.01),
    dict(item="Golden kalash finials on the spires", src="end_beats", tags=["kalash"], min=0.0008),
    dict(item="Clear azure sky above the temple", src="palette / atmosphere", tags=["sky"], min=0.05),
    dict(item="Symmetrical eye-level view", src="camera_angle", cam=dict(z_max=2.2)),
    dict(item="Bright crisp midday sun with clean hard shadows; cream-pink sandstone, azure sky, warm gold accents, dark arch shadow, crimson trim", src="lighting / palette", visual=True),
]
VISUAL = {7: "pass: crisp sun, clear azure sky, cream-pink sandstone temple framed by the dark scalloped arch with gold elephants on crimson-trimmed pedestals; shikharas are smooth stacked rings with no carved relief, courtyard paving reads too pale/flat, no fountain spray"}


def build(k):
    k.render_setup(samples=20, style="photoreal", exposure=-0.4)
    k.world_sky(zenith=(0.12, 0.3, 0.75), horizon=(0.55, 0.72, 0.92), ground=(0.4, 0.33, 0.28), strength=1.6)
    k.sun(azimuth=115, elevation=55, color=(1.0, 0.95, 0.86), strength=5.0, angle=1.0)
    sand = k.mat_noise("sandstone_pink", (0.5, 0.3, 0.24), (0.68, 0.46, 0.37), scale=2.0, rough=0.8, bump=0.35)
    dark = k.mat_noise("sandstone_dark", (0.05, 0.03, 0.02), (0.12, 0.07, 0.04), scale=2.5, rough=0.85, bump=0.5)
    gold = k.mat("gold", (1.0, 0.72, 0.3), rough=0.25, metal=1.0)
    crimson = k.mat("crimson_trim", (0.5, 0.03, 0.03), rough=0.5)
    pave = k.mat_noise("paving", (0.36, 0.26, 0.21), (0.5, 0.38, 0.3), scale=1.2, rough=0.7, bump=0.2)
    k.plane("court", 120, 160, (0, 50, 0), pave)
    # sky tag: a far dome behind everything (the world shows through the ID pass as nothing, so give it geometry)
    skym = k.emission("sky_dome", (0.2, 0.42, 0.85), 1.0)
    sky = k.sphere("sky_dome", 400, (0, 0, 0), skym, seg=32)
    sky.visible_shadow = sky.visible_diffuse = sky.visible_glossy = sky.visible_transmission = False
    k.tag(sky, "sky")
    # temple: plinth with a grand stair, main shikhara and two flanking spires
    st = []
    for i in range(12):
        st.append(k.box(f"step{i}", (16 - i * 0.2, 1.0, 0.3), (0, 24 + i * 0.9, 0.15 + i * 0.3), sand))
    st.append(k.box("plinth", (26, 14, 3.6), (0, 41, 1.8), sand))
    for o in st:
        k.tag(o, "steps")
    sp = [k.spire((0, 42, 3.6), h=30, r=5.2, m=sand, tiers=12, name="main_shikhara"),
          k.spire((-9, 39, 3.6), h=17, r=3.0, m=sand, tiers=9, name="shikhara_l"),
          k.spire((9, 39, 3.6), h=17, r=3.0, m=sand, tiers=9, name="shikhara_r"),
          k.box("mandapa", (12, 8, 6), (0, 35.5, 6.6), sand)]
    for x in (-4.5, -1.5, 1.5, 4.5):
        sp.append(k.pillar((x, 31.5, 3.6), h=5.0, r=0.4, m=sand, bands=5, name=f"mpillar{x}"))
    for o in sp:
        k.tag(o, "shikhara")
    ka = []
    for (x, y, h, r) in ((0, 42, 30, 5.2), (-9, 39, 17, 3.0), (9, 39, 17, 3.0)):
        top = 3.6 + h * 0.92 + r * 0.35
        ka.append(k.sphere(f"kalash{x}", r * 0.28, (x, y, top + r * 0.12), gold, scale=(1, 1, 1.2)))
        ka.append(k.cyl(f"kalash_tip{x}", r * 0.04, r * 0.3, (x, y, top + r * 0.25), gold, r2=0.005))
    for o in ka:
        k.tag(o, "kalash")
    # golden elephant sculptures with crimson trim on pedestals
    el = []
    e = k.kit("krk_war_elephant", (-5.6, 15, 1.2), face=25, scale=0.6, m=gold)
    el.append(e)
    el.append(k.instance(e, (5.6, 15, 1.2), face=-25, scale=0.6))
    for x in (-5.6, 5.6):
        el.append(k.box(f"ped{x}", (3.0, 4.2, 1.2), (x, 15, 0.6), sand))
        el.append(k.box(f"ped_trim{x}", (3.1, 4.3, 0.15), (x, 15, 1.15), crimson))
    for o in el:
        k.tag(o, "elephants")
    # foreground: dark scalloped sandstone arch in a thick wall
    ar = [k.box("pier_l", (2.0, 1.2, 9.0), (-3.3, -2.0, 4.5), dark),
          k.box("pier_r", (2.0, 1.2, 9.0), (3.3, -2.0, 4.5), dark),
          k.box("lintel", (8.6, 1.2, 2.2), (0, -2.0, 8.0), dark),
          k.arch((-2.3, -2.0, 4.6), (2.3, -2.0, 4.6), 2.0, 0.35, m=dark, name="arch_curve", pointed=1.0)]
    for i in range(11):
        a = math.pi * (i + 0.5) / 11
        ar.append(k.sphere(f"scallop{i}", 0.17, (-math.cos(a) * 2.2, -2.0, 4.6 + math.sin(a) * 1.9), dark, seg=12, scale=(1, 1.6, 1)))
    for sx in (-1, 1):
        for j in range(6):
            ar.append(k.box(f"spandrel{sx}_{j}", (1.0 - j * 0.15, 1.2, 0.45), (sx * (2.3 - (1.0 - j * 0.15) / 2 + 0.5 - 0.5), -2.0, 4.7 + 2.0 * (j + 0.5) / 6 + 0.9),
                            dark))
    ar.append(k.box("threshold", (8.6, 1.4, 0.25), (0, -2.0, 0.12), dark))
    for o in ar:
        k.tag(o, "arch")
    k.camera((0, -7.5, 1.6), (0, 30, 11.0), lens=22)
    k.post(bloom=0.15, bloom_threshold=1.5, vignette=0.2, contrast=8, saturation=1.1)
