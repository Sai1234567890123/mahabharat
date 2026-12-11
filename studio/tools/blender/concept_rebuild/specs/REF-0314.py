"""REF-0314 end beat as a Mahabharata frame (9:16): the dark stone colonnade of the Hastinapura council sabha, an exact
one-point view down repeating lathe-turned pillars and stepped beams toward a lamp-lit inner shrine. Diagonal
white-gold sunbeams slice in through the high side openings and pool on the floor, dust motes drifting in them;
concentric carved mandala coffers overhead. Austere, sacred chiaroscuro."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sunbeams in the Sabha Colonnade"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical rows of repeating dark stone pillars", src="end_beats / blender_tasks", tags=["pillars"], min=0.12),
    dict(item="Lit inner shrine at the vanishing point", src="end_beats", tags=["shrine"], min=0.004, where="center"),
    dict(item="Diagonal white-gold sunbeams slicing the interior", src="lighting / start_beats", tags=["sunbeams"], min=0.03),
    dict(item="Dust motes drifting in the beams", src="vfx", tags=["dust"], min=0.0005),
    dict(item="Concentric carved mandala ceiling coffers", src="middle_beats / blender_tasks", tags=["ceiling"], min=0.05, where="top"),
    dict(item="Exact one-point eye-level perspective down the colonnade", src="camera_angle", cam=dict(z_max=2.0, pitch_min=-5, pitch_max=8)),
    dict(item="High-contrast golden sun shafts across a dim interior", src="lighting", visual=True),
    dict(item="Deep umber shadow, warm bronze-gold sunlit stone, cool slate undersides", src="palette", visual=True),
]
VISUAL = {6: "pass: dim interior, sun patches slicing across the floor from the side openings, a bright shrine doorway at the vanishing point, fake golden shafts; the nearest shaft is a broad soft blob at the left and the coffers are mostly lost in shadow",
          7: "pass: deep umber shadow, warm bronze sunlit pillar turnings and floor patches, gold shrine glow; the cool slate undersides are barely there (shadows read warm black)"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(314)
    k.render_setup(samples=20, style="photoreal", exposure=1.1)
    k.world_sky(zenith=(0.2, 0.4, 0.8), horizon=(0.7, 0.75, 0.8), ground=(0.2, 0.17, 0.12), strength=0.4)
    k.sun(azimuth=-80, elevation=32, color=(1.0, 0.82, 0.55), strength=7.0, angle=1.0)
    st = a4.schist_mat("stone", dark=(0.04, 0.032, 0.025), light=(0.16, 0.12, 0.08), patina=(0.3, 0.2, 0.08), rough=0.35)
    floor = k.mat_noise("floor", (0.06, 0.05, 0.04), (0.14, 0.11, 0.08), scale=3, rough=0.4)
    k.box("floor", (12, 40, 0.4), (0, 16, -0.2), floor)
    H = 5.0
    # pillar rows
    for i in range(9):
        y = 2.0 + i * 3.4
        for sx in (-1, 1):
            k.tag(a4.lathe_pillar(k, (sx * 2.1, y, 0), H, st, name=f"pil{sx}_{i}"), "pillars")
        # stepped cross beams between pillar pairs
        k.tag(k.box(f"xbeam{i}", (5.4, 0.7, 0.45), (0, y, H + 0.55), st), "ceiling")
        # concentric coffer between beams
        cy = y + 1.7
        for j, r in enumerate((1.5, 1.15, 0.8, 0.45)):
            k.tag(k.cyl(f"coffer{i}_{j}", r, 0.22, (0, cy, H + 0.78 + j * 0.22), st, seg=24 if j else 16), "ceiling")
        k.tag(k.sphere(f"pendant{i}", 0.18, (0, cy, H + 0.72), st, seg=10), "ceiling")
    k.tag(k.box("roof", (7, 34, 0.4), (0, 15.5, H + 1.85), st), "ceiling")
    for sx in (-1, 1):
        k.tag(k.box(f"longbeam{sx}", (0.9, 34, 0.6), (sx * 2.1, 15.5, H + 0.45), st), "ceiling")
    # outer walls: right side solid, left side with tall openings between piers so the sun cuts in
    k.box("rwall", (0.5, 34, H + 2), (4.2, 15.5, (H + 2) / 2), st)
    for i in range(10):
        k.box(f"lpier{i}", (0.5, 1.6, H + 2), (-4.2, 0.3 + i * 3.4, (H + 2) / 2), st)
    k.box("lclere", (0.5, 34, 1.2), (-4.2, 15.5, H + 1.4), st)
    # inner shrine at the end: lamp-lit doorway with a gilded deity
    k.box("backwall", (9, 0.6, H + 2), (0, 32.5, (H + 2) / 2), st)
    k.box("door_frame", (3.0, 0.4, 4.2), (0, 32.0, 2.1), k.emission("lamp_glow", (1.0, 0.62, 0.25), 2.5))
    k.tag(k.box("door_dark", (2.4, 0.2, 3.7), (0, 31.8, 1.85), k.mat("sanctum", (0.03, 0.015, 0.005), rough=0.6)), "shrine")
    gold = k.mat("deity_gold", (0.9, 0.62, 0.22), rough=0.25, metal=1.0)
    f = a4.figurine(k, (0, 0, 0), 2.0, gold, rnd, name="deity")
    o = k.join(f, "deity")
    o.location = (0, 31.5, 0.3)
    k.tag(o, "shrine")
    k.tag(k.halo((0, 31.4, 1.9), 1.1, color=(1.0, 0.65, 0.25), strength=3, face_to=(0, 0, 1.6), rings=1, name="aureole"), "shrine")
    k.light("POINT", (0, 30.5, 1.5), color=(1.0, 0.6, 0.25), energy=200, size=0.3)
    for i in range(4):     # dim warm bounce down the nave so the coffers and pillar turnings read
        k.light("POINT", (0, 4 + i * 7, 3.2), color=(1.0, 0.75, 0.5), energy=70, size=1.0)
    # fake beam shafts: one per side opening, slanting down from upper left into the nave
    for i in range(4):
        y = 6.0 + i * 7.0
        for r in k.light_rays((-9, y - 1.0, 9.5), (1.5, y + 1.0, 0), n=2, length=14, spread=1.5, width=(0.25, 0.45),
                              color=(1.0, 0.82, 0.5), strength=0.6 - i * 0.08, seed=i, name=f"beam{i}"):
            k.tag(r, "sunbeams")
    k.tag(k.motes((0, 12, 2.5), (3.2, 10, 2.4), n=320, r=(0.006, 0.014), color=(1.0, 0.85, 0.55), strength=3, seed=2,
                  name="dust"), "dust")
    k.camera((0.0, -1.5, 1.6), (0.0, 30, 2.0), lens=26)
    k.post(bloom=0.5, bloom_threshold=1.0, vignette=0.3, contrast=10, saturation=1.0)
