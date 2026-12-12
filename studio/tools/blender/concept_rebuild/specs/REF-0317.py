"""REF-0317 as a Mahabharata frame (9:16): the approach to a cloud-shrouded rishi ashrama on the foothills of Meru. A
high drone view looking diagonally down at a narrow dark-forested ridge that pierces an unbroken sea of soft white-blue
cloud; on its summit a temple compound of warm gold-ochre gopuram spires, boundary walls, a pillared courtyard and a
tall golden dhvaja-stambha (flagpole), with a gentle warm sun glint on the spires. Photoreal."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Ashrama Island above the Cloud Sea"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Unbroken sea of soft white-blue cloud", src="start_beats / vfx", tags=["clouds"], min=0.3),
    dict(item="Narrow dark-green forested ridge piercing the clouds", src="start_beats / blender_tasks", tags=["ridge"], min=0.06),
    dict(item="Golden gopuram spires on the summit", src="end_beats", tags=["temple"], min=0.015, where="center"),
    dict(item="Boundary walls and pillared courtyard", src="end_beats / blender_tasks", tags=["walls"], min=0.006),
    dict(item="Temple flagpole (dhvaja-stambha)", src="end_beats", tags=["flagpole"], min=0.0004),
    dict(item="High aerial angle looking diagonally down", src="camera_angle", cam=dict(z_min=60, pitch_max=-15)),
    dict(item="Soft overcast diffusion with a gentle warm glint on the golden spires against cool cloud banks", src="lighting",
         visual=True),
    dict(item="Cool mist blue-white, silver-grey cloud, deep forest green, warm muted gold-ochre spires", src="palette", visual=True),
]
VISUAL = {6: "partial: soft diffuse sky light over cool blue-white cloud with a low warm sun glinting on the gold spires; the cloud sea reads as solid cotton lumps rather than soft vapour (no volumes, to save render time) and there is little atmospheric haze around the ridge",
          7: "pass: cool blue-white and silver-grey cloud, deep forest-green canopy, warm gold-ochre gopurams, vimana and walls; the gold is a little bright and saturated versus the muted ochre in the text"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Matrix
    rnd = random.Random(317)
    k.render_setup(samples=20, style="photoreal", exposure=0.4)
    k.world_sky(zenith=(0.35, 0.45, 0.62), horizon=(0.72, 0.78, 0.86), ground=(0.6, 0.65, 0.72), strength=1.3)
    k.sun(azimuth=-120, elevation=22, color=(1.0, 0.82, 0.6), strength=2.2, angle=6)
    # cloud sea: a soft billowy deck of squashed displaced lumps over a pale base sheet
    cloud = k.mat("cloud", (0.78, 0.82, 0.9), rough=1.0, spec=0.1)
    k.tag(k.plane("cloud_deck", 3000, 3000, (0, 0, 18), cloud), "clouds")
    C = []
    for i in range(130):
        x, y = rnd.uniform(-260, 260), rnd.uniform(-160, 520)
        if abs(x) < 40 and -110 < y < 150:
            continue
        r = rnd.uniform(15, 40)
        C.append(k.sphere(f"billow{i}", r, (x, y, 18 + rnd.uniform(-r * 0.25, 0.05 * r)), cloud, seg=16,
                          scale=(1.4, 1.1, 0.5)))
    cj = k.join(C, "billows")
    k.displace(cj, 5.0, 8.0, 2)
    k.tag(cj, "clouds")
    # the ridge: a narrow wooded spine running away from camera, summit at the near end
    rock = k.mat_noise("ridge_rock", (0.03, 0.04, 0.03), (0.08, 0.09, 0.06), scale=3, rough=0.9)
    sp = k.sphere("ridge", 1.0, (0, 0, 0), rock, seg=48)
    sp.data.transform(Matrix.Diagonal((34, 120, 62, 1.0)))
    k.displace(sp, 4.0, 14.0, 5)
    sp.location = (0, 20, -12)
    k.tag(sp, "ridge")
    leaf = k.mat_noise("canopy", (0.01, 0.035, 0.015), (0.04, 0.08, 0.03), scale=2, rough=0.85)
    T = []
    for i in range(700):
        y = rnd.uniform(-90, 135)
        half = 34 * math.sqrt(max(0.0, 1 - ((y - 20) / 120) ** 2))
        x = rnd.uniform(-half, half) * 0.95
        zr = 62 * math.sqrt(max(0.0, 1 - (x / 34) ** 2 - ((y - 20) / 120) ** 2)) - 12
        if zr < 14 or (abs(x) < 16 and abs(y - 20) < 22):
            continue
        T.append(k.sphere(f"tree{i}", rnd.uniform(3.0, 5.0), (x, y, zr + 1.5), leaf, seg=8, scale=(1, 1, 1.2)))
    k.tag(k.join(T, "forest"), "ridge")
    # summit: flatten a platform and build the temple compound around y=20
    zt = 62.0 - 12 - 2.0
    gold = k.mat("temple_gold", (0.62, 0.42, 0.14), rough=0.35, metal=0.7)
    ochre = k.mat("temple_ochre", (0.55, 0.38, 0.18), rough=0.7)
    k.tag(k.box("platform", (30, 40, 6), (0, 20, zt - 2), ochre), "walls")
    W = [k.box("wall_n", (30, 1.2, 3.0), (0, 40, zt + 2.2), ochre), k.box("wall_s", (30, 1.2, 3.0), (0, 0, zt + 2.2), ochre),
         k.box("wall_e", (1.2, 40, 3.0), (15, 20, zt + 2.2), ochre), k.box("wall_w", (1.2, 40, 3.0), (-15, 20, zt + 2.2), ochre)]
    for i in range(12):        # pillared cloister along the inner walls
        W.append(k.cyl(f"col_e{i}", 0.35, 3.2, (12.5, 3 + i * 3.1, zt + 0.7), ochre, seg=8))
        W.append(k.cyl(f"col_w{i}", 0.35, 3.2, (-12.5, 3 + i * 3.1, zt + 0.7), ochre, seg=8))
    W.append(k.box("cloister_e", (4, 38, 0.5), (13.3, 20, zt + 4.0), ochre))
    W.append(k.box("cloister_w", (4, 38, 0.5), (-13.3, 20, zt + 4.0), ochre))
    for o in W:
        k.tag(o, "walls")
    # two gopurams on the axis + the central vimana
    k.tag(a4.gopuram(k, (0, 0, zt + 0.7), 0.42, gold, storeys=7, name="gopuram_s"), "temple")
    k.tag(a4.gopuram(k, (0, 40, zt + 0.7), 0.34, gold, storeys=6, name="gopuram_n"), "temple")
    k.tag(k.spire((0, 22, zt + 0.7), h=16, r=4.5, m=gold, tiers=8, name="vimana"), "temple")
    # dhvaja-stambha in the court with a little saffron pennant
    k.tag(k.cyl("flagpole", 0.22, 12, (0, 10, zt + 0.7), gold, seg=8), "flagpole")
    k.tag(k.box("pennant", (2.2, 0.1, 1.0), (1.1, 10, zt + 12.0), k.mat("saffron", (0.85, 0.35, 0.05), 0.7)), "flagpole")
    # soft mist wisps parting around the ridge flanks
    for i in range(6):
        sx = rnd.choice((-1, 1))
        d = k.disc(f"wisp{i}", rnd.uniform(25, 40), (sx * rnd.uniform(30, 45), rnd.uniform(20, 160), rnd.uniform(22, 30)),
                   a4.soft_glow(f"wisp{i}_m", (0.88, 0.9, 0.95), 0.35, 1.5), rot=(0, 0, 0))
        d.scale = (0.6, 1.6, 1); d.visible_shadow = False
        k.tag(d, "clouds")
    k.camera((-75, -130, 150), (0, 22, zt + 4), lens=55)
    k.post(mist=(150, 900, (0.74, 0.8, 0.88), 0.45), bloom=0.25, vignette=0.25, contrast=8, saturation=1.0)
