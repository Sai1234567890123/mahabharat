"""CON-0258 Maya's Indraprastha works as a documentary breakdown: high aerial isometric view of a 60 m granite vimana
rising out of an earthen construction mound with a long earth ramp, ringed by an emerald/chartreuse paddy patchwork,
a cyan schematic contour overlay outlining the summit shikhara, warm ochre haze over crisp daylight."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Raising the Vimana of Indraprastha: Aerial Engineering Breakdown"
TARGET_CELL = None
CHECKLIST = [
    dict(item="60 m granite vimana tower (the temple)", src="description", tags=["vimana"], min=0.04),
    dict(item="Earthen engineering mound and long construction ramp", src="description / camera_plan", tags=["ramp"], min=0.05),
    dict(item="Emerald/chartreuse paddy-field patchwork around the site", src="camera_plan / palette", tags=["paddy"], min=0.2),
    dict(item="Cyan schematic / hologram contour highlight on the summit shikhara", src="lighting / vfx", tags=["hologram"], min=0.004),
    dict(item="Construction props: sledges and stone blocks on the ramp", src="description", tags=["props"], min=0.002),
    dict(item="High aerial isometric camera", src="camera_plan / style", cam=dict(z_min=60, pitch_max=-25)),
    dict(item="Warm golden-ochre hazy sun over dusty earth, granite grey-ochre, emerald/chartreuse fields, bright cyan overlay", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: crisp warm sun over a terracotta construction mound and ramp with stone-laden sledges, emerald/chartreuse paddy patchwork and a bright cyan contour overlay on the granite vimana; the summit is cropped at the top edge, the ramp reads faintly, the tower is smooth stacked rings without granite courses, haze is light"}


def build(k):
    rnd = random.Random(258)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.3, 0.5, 0.8), horizon=(0.85, 0.75, 0.6), strength=1.3)
    k.sun(azimuth=40, elevation=38, color=(1.0, 0.85, 0.6), strength=4.5, angle=2)
    # paddy patchwork: a grid of slightly different green plots with earthen bunds
    greens = [(0.08, 0.3, 0.06), (0.2, 0.42, 0.06), (0.12, 0.35, 0.1), (0.3, 0.45, 0.08), (0.05, 0.22, 0.07)]
    pm = [k.mat(f"paddy{i}", c, rough=0.4) for i, c in enumerate(greens)]
    bund = k.mat("bund", (0.3, 0.2, 0.12), rough=0.9)
    k.plane("bunds", 600, 600, (0, 0, -0.05), bund)
    pd = []
    for ix in range(-8, 9):
        for iy in range(-8, 9):
            x, y = ix * 22 + rnd.uniform(-2, 2), iy * 22 + rnd.uniform(-2, 2)
            if abs(x) < 70 and abs(y) < 60:
                continue
            pd.append(k.plane(f"plot{ix}_{iy}", 20, 20, (x, y, 0), rnd.choice(pm), rot=(0, 0, rnd.uniform(-3, 3))))
    pj = k.join(pd, "paddy_fields")
    k.tag(pj, "paddy")
    # site: dusty earth ring, the mound and the long ramp
    earth = k.mat_noise("terracotta_earth", (0.35, 0.2, 0.1), (0.55, 0.35, 0.18), scale=0.15, rough=0.95, bump=0.4)
    k.tag(k.plane("site", 140, 120, (0, 0, 0.02), earth), "ramp")
    rp = [k.cyl("mound", 34, 30, (0, 0, 0), earth, seg=32, r2=16)]
    ramp = k.box("ramp", (12, 150, 4), (0, -80, 14), earth, rot=(-11.5, 0, 0))
    rp.append(ramp)
    for o in rp:
        k.displace(o, strength=0.8, size=2.0, seed=len(o.name))
        k.tag(o, "ramp")
    # the vimana: square granite tower rising out of the mound top
    gran = k.mat_noise("granite", (0.32, 0.27, 0.2), (0.55, 0.47, 0.36), scale=1.5, rough=0.8, bump=0.5)
    vi = [k.spire((0, 0, 24), h=40, r=9, m=gran, tiers=13, name="vimana")]
    k.tag(vi[0], "vimana")
    # cyan contour overlay hugging the shikhara top
    cy = k.emission("holo_cyan", (0.1, 0.9, 1.0), 6)
    ho = []
    for i in range(8):
        z = 33 + i * 4.0
        rr = 9.9 - 6.75 * i / 7 + 1.3
        ho.append(k.torus(f"holo{i}", rr, 0.22, (0, 0, z), cy, seg=8, minor=4, rot=(0, 0, 22.5)))
    ho.append(k.torus("holo_cap", 4.5, 0.25, (0, 0, 64), cy, seg=24, minor=4))
    for a in range(4):
        ang = math.radians(45 + a * 90)
        ho.append(k.ribbon(f"holo_edge{a}", [(math.cos(ang) * 11.4, math.sin(ang) * 11.4, 33), (math.cos(ang) * 4.6, math.sin(ang) * 4.6, 64)],
                           [0.35, 0.35], cy, up=(0, 0, 1)))
    for o in ho:
        o.visible_shadow = False
        k.tag(o, "hologram")
    # sledges hauling stone blocks up the ramp
    wood = k.mat("sledge_wood", (0.25, 0.14, 0.06), rough=0.7)
    pr = []
    for i in range(6):
        y = -40 - i * 16
        z = 14 + (y + 80) * math.tan(math.radians(11.5)) + 2.2
        pr.append(k.box(f"block{i}", (3.0, 3.0, 2.2), (rnd.uniform(-2, 2), y, z + 1.1), gran, rot=(-11.5, 0, 0)))
        pr.append(k.box(f"sledge{i}", (3.6, 4.0, 0.4), (pr[-1].location.x, y, z - 0.1), wood, rot=(-11.5, 0, 0)))
    for o in pr:
        k.tag(o, "props")
    k.camera((-95, -125, 105), (0, -12, 22), lens=42)
    k.post(mist=(120, 400, (0.8, 0.65, 0.45), 0.3), bloom=0.3, bloom_threshold=1.2, vignette=0.2, contrast=8, saturation=1.1)
