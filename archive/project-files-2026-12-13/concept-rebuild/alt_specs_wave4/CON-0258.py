"""CON-0258 Engineering-visualisation reference: half-built granite vimana inside its earth construction mound,
long earthen ramp, Kaveri-delta paddy patchwork, cyan schematic outline (Indraprastha by Maya / Vishwakarma)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Maya's Mound: The Vimana Rising inside its Earth Ramp"
TARGET_CELL = (5, 5)
CHECKLIST = [
    dict(item="Half-built stepped granite vimana in the mound", src="description", tags=["vimana"], min=0.02),
    dict(item="Engineering earth-mound burying the temple", src="camera", tags=["mound"], min=0.1),
    dict(item="Long earthen construction ramp", src="description", tags=["ramp"], min=0.01),
    dict(item="Kaveri delta paddy-field patchwork all around", src="camera / palette", tags=["paddy"], min=0.3),
    dict(item="Cyan schematic UI highlight on the summit", src="lighting / vfx", tags=["hologram"], min=0.001),
    dict(item="Aerial isometric drone view", src="camera / style", cam=dict(z_min=40, pitch_max=-20)),
    dict(item="Warm golden-ochre hazy sunlight over dusty earth", src="lighting", visual=True),
    dict(item="Terracotta earth, granite ochre, emerald/chartreuse paddies, bright cyan overlay", src="palette", visual=True),
]
VISUAL = {
    6: "partial: warm low sun with soft haze over the earth; reads as clean daylight, little dusty ochre haze",
    7: "pass: terracotta mound and ramp, ochre granite courses, emerald/chartreuse paddy patchwork, cyan summit outline; mound surface too smooth, no workers/sledges",
}


def build(k):
    rnd = random.Random(258)
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.35, 0.5, 0.7), horizon=(0.75, 0.7, 0.6), strength=1.0)
    # paddy patchwork
    greens = [(0.05, 0.25, 0.04), (0.1, 0.35, 0.05), (0.2, 0.4, 0.06), (0.04, 0.2, 0.06), (0.35, 0.38, 0.1), (0.3, 0.25, 0.08)]
    mats = [k.mat_noise(f"paddy{i}", tuple(c * 0.7 for c in g), g, scale=3, rough=0.8, bump=0.2) for i, g in enumerate(greens)]
    P = []
    x = -400
    while x < 400:
        w = rnd.uniform(25, 60)
        y = -300
        while y < 500:
            d = rnd.uniform(20, 55)
            if math.hypot(x + w / 2, y + d / 2) > 70:
                P.append(k.plane(f"pd{len(P)}", w - 1.2, d - 1.2, (x + w / 2, y + d / 2, 0.05), rnd.choice(mats)))
            y += d
        x += w
    k.tag(k.join(P, "paddy"), "paddy")
    k.ground(2000, c1=(0.25, 0.2, 0.1), c2=(0.35, 0.3, 0.15), scale=0.05)
    # earth mound
    earth = k.mat_noise("terracotta_earth", (0.3, 0.12, 0.05), (0.55, 0.33, 0.18), scale=0.3, rough=0.95, bump=0.8)
    mound = k.sphere("mound", 1.0, (0, 0, -6), earth, seg=64, scale=(68, 68, 20))
    k.displace(mound, strength=4.0, size=5, seed=2)
    k.tag(mound, "mound")
    # half-built stepped vimana (granite courses) cut into the mound top
    gran = k.mat_noise("granite_ochre", (0.38, 0.25, 0.13), (0.6, 0.45, 0.28), scale=0.6, rough=0.7, bump=0.6)
    V = []
    z = 10
    for i in range(6):
        s = 30 - i * 3.2
        V.append(k.box(f"course{i}", (s, s, 3.0), (0, 0, z + 1.5), gran))
        z += 3.0
    vim = k.join(V, "vimana")
    k.tag(vim, "vimana")
    # earthen ramp running out over the fields
    from mathutils import Vector
    a, b = Vector((-8, -8, 26)), Vector((-120, -70, 0))
    ramp = k.box("ramp", (10, (b - a).length, 3), (0, 0, 0), earth)
    ramp.location = (a + b) / 2
    ramp.rotation_euler = (b - a).to_track_quat("Y", "Z").to_euler()
    k.tag(ramp, "ramp")
    # cyan schematic outline around the summit course
    cy = k.emission("cyan_ui", (0.2, 0.95, 1.0), 12)
    top = z + 0.3
    s = 30 - 5 * 3.2 + 1.2
    H = [k.box("ui_n", (s, 0.8, 0.8), (0, s / 2, top), cy), k.box("ui_s", (s, 0.8, 0.8), (0, -s / 2, top), cy),
         k.box("ui_e", (0.8, s, 0.8), (s / 2, 0, top), cy), k.box("ui_w", (0.8, s, 0.8), (-s / 2, 0, top), cy)]
    k.tag(k.join(H, "hologram"), "hologram")
    k.sun(azimuth=-120, elevation=35, color=(1.0, 0.85, 0.6), strength=4.0, angle=2)
    k.camera((-45, -150, 115), (-10, 0, 8), lens=40)
    k.post(mist=(150, 500, (0.8, 0.72, 0.58), 0.3), vignette=0.2, contrast=8, saturation=1.1)
