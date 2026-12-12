"""REF-0305 as a Mahabharata frame (9:16): the Draupadi Swayamvara assembly at Panchala as a warm painted court frieze.
Crowned kings and bearded sages in tiered rows, Krishna standing in yellow silk at the centre, red hibiscus garlands,
a veena and drum musicians, a sacred brass lamp with a painted golden glow. Ravi Varma-like warm golden light, eye
level, gentle painterly finish. Original composition, our own figures."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Swayamvara Court Frieze at Panchala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna standing among the assembly (central deity figure)", src="start_beats / mahabharata_application", tags=["krishna"], min=0.03),
    dict(item="Crowned kings with gold mukut crowns in the rows", src="end_beats / blender_tasks", tags=["kings"], min=0.06),
    dict(item="Bearded sages with folded palms", src="middle_beats", tags=["sages"], min=0.04),
    dict(item="Red hibiscus garlands", src="middle_beats / blender_tasks", tags=["garlands"], min=0.004),
    dict(item="Musicians with veena and drum", src="end_beats / blender_tasks", tags=["music"], min=0.006),
    dict(item="Sacred lamp with golden glow", src="vfx_elements", tags=["lamp"], min=0.002),
    dict(item="Eye-level frieze perspective across the assembly", src="camera_angle", cam=dict(z_min=0.9, z_max=2.2)),
    dict(item="Warm golden temple glow, soft highlights on silk, skin and gold", src="lighting", visual=True),
    dict(item="Saffron gold, vermilion, emerald, sky blue, ivory silk, warm ochre; painted finish", src="palette / art_style", visual=True),
]
VISUAL = {7: "partial: warm golden glow everywhere with a lamp bloom, but it is one flat orange wash; no soft directional highlights on silk",
          8: "fail: vermilion, emerald and sky-blue accents and ivory are present, but skin/wood/gold merge into orange and the primitive seated figures read as toys, not Ravi Varma painting (no female rig, so no Draupadi)"}


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(305)
    k.render_setup(samples=20, style="painterly", exposure=-0.2)
    k.world_sky(zenith=(0.35, 0.25, 0.12), horizon=(0.6, 0.38, 0.16), strength=0.3)
    wood = k.mat_noise("teak", (0.22, 0.1, 0.04), (0.42, 0.24, 0.1), scale=6, rough=0.6, bump=0.4)
    goldm = k.mat("gold", (0.85, 0.55, 0.15), rough=0.3, metal=0.9)
    court = [k.box("back_wall", (12, 0.4, 9), (0, 6.5, 4.5), wood), k.box("floor", (12, 12, 0.1), (0, 1.0, -0.05), wood)]
    for i in range(4):   # tiered gallery steps
        court.append(k.box(f"tier{i}", (12, 1.2, 0.45 * (i + 1)), (0, 1.6 + i * 1.2, 0.225 * (i + 1)), wood))
    for i, x in enumerate((-3.2, 3.2)):
        court.append(k.pillar((x, 1.0, 0), h=7, r=0.25, m=goldm, name=f"pil{i}"))
    cloths = [k.mat("vermilion", (0.7, 0.06, 0.03), rough=0.8), k.mat("emerald", (0.03, 0.3, 0.12), rough=0.8),
              k.mat("skyblue", (0.2, 0.4, 0.75), rough=0.8)]
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        court.append(k.box(f"drape{i}", (1.0, 0.05, 2.6), (x * 1.3, 6.25, 3.9), cloths[i]))
    for o in court:
        k.tag(o, "court")
    silk = [k.mat(f"silk{i}", c, rough=0.6) for i, c in enumerate(((0.85, 0.8, 0.68), (0.85, 0.55, 0.1), (0.7, 0.08, 0.04),
                                                                   (0.04, 0.35, 0.15), (0.25, 0.45, 0.8)))]
    # tiered rows: kings (crowned) and sages, seated on the steps
    kings, sages = [], []
    hib = k.mat("hibiscus", (0.75, 0.03, 0.02), rough=0.7)
    garl = []
    for row in range(4):
        y = 1.6 + row * 1.2
        z = 0.45 * (row + 1)
        n = 6
        for i in range(n):
            x = -2.6 + 5.2 * i / (n - 1) + (0.4 if row % 2 else 0) + rnd.uniform(-0.1, 0.1)
            if abs(x) < 0.6 and row == 0:
                continue
            crowned = (i + row) % 2 == 0
            nm = f"fig{row}_{i}"
            obj = a4.sage(k, (x, y, z), face=rnd.uniform(-15, 15), seated=True, cloth=rnd.choice(silk), beard=not crowned,
                          look_up=rnd.uniform(0, 12), palms=not crowned or rnd.random() < 0.5, name=nm, seed=row * 10 + i, scale=1.3)
            if crowned:
                cr = k.cyl(nm + "_mukut", 0.1, 0.24, (x, y, z + 1.4), goldm, seg=8, r2=0.03)
                kings += [obj, cr]
                # hibiscus garland round the neck
                g = k.torus(nm + "_garland", 0.21, 0.045, (x, y - 0.04, z + 1.12), hib, seg=16, minor=6, rot=(20, 0, 0))
                garl.append(g)
            else:
                sages.append(obj)
    for o in kings:
        k.tag(o, "kings")
    for o in sages:
        k.tag(o, "sages")
    # long festoon garlands across the gallery
    court2 = [k.arch((-3.2, 1.0, 7.0), (3.2, 1.0, 7.0), 1.2, 0.35, m=goldm, name="torana")]
    for o in court2:
        k.tag(o, "court")
    for j, z in enumerate((4.6, 5.2)):
        pts = [(x, 4.0, z - 0.5 * math.sin(math.pi * (x + 3.5) / 7)) for x in [-3.5 + 0.5 * t for t in range(15)]]
        garl.append(k.ribbon(f"festoon{j}", pts, [0.07] * len(pts), hib, up=(0, 1, 0)))
    for o in garl:
        k.tag(o, "garlands")
    # Krishna standing at the centre front in yellow silk
    kr = k.hero("krishna", (0.0, 0.3, 0), face=-5, pose_name="stand", tag_name="krishna")
    # musicians on the floor at front: veena player and drummer
    mus = []
    v = a4.sage(k, (-0.95, -0.6, 0), face=20, seated=True, cloth=silk[2], beard=True, look_up=5, palms=False, name="vainika", seed=3)
    mus.append(v)
    mus.append(k.cyl("veena_dandi", 0.05, 1.3, (-1.25, -0.85, 0.35), wood, rot=(0, 70, 0)))
    mus.append(k.sphere("veena_gourd", 0.22, (-1.75, -0.85, 0.2), wood))
    mus.append(k.sphere("veena_gourd2", 0.16, (-0.55, -0.85, 0.75), wood))
    d = a4.sage(k, (1.0, -0.6, 0), face=-20, seated=True, cloth=silk[3], beard=False, look_up=0, palms=False, name="drummer", seed=4)
    mus.append(d)
    mus.append(k.cyl("mridanga", 0.17, 0.6, (0.75, -0.85, 0.35), k.mat("drum", (0.4, 0.15, 0.05), 0.5), rot=(0, 90, 0), r2=0.14))
    for o in mus:
        k.tag(o, "music")
    # sacred lamp with golden glow
    brass = k.mat("brass", (0.85, 0.55, 0.18), rough=0.3, metal=1.0)
    L = Vector((0.55, -1.4, 0))
    lamp = [k.cyl("lamp_stem", 0.04, 0.9, tuple(L), brass), k.cyl("lamp_dish", 0.18, 0.05, tuple(L + Vector((0, 0, 0.92))), brass, r2=0.08)]
    lamp.append(k.sphere("flame", 0.04, tuple(L + Vector((0, 0, 1.02))), k.emission("flame", (1.0, 0.6, 0.2), 40), scale=(1, 1, 2.2)))
    lamp.append(k.halo(tuple(L + Vector((0, 0, 1.04))), 0.18, color=(1.0, 0.65, 0.25), strength=3, face_to=(0, -6, 1.5), rings=0))
    for o in lamp:
        k.tag(o, "lamp")
    k.light("POINT", tuple(L + Vector((0, 0, 1.05))), color=(1.0, 0.6, 0.25), energy=60, size=0.05)
    k.light("AREA", (4.5, -4, 7), color=(1.0, 0.7, 0.35), energy=2500, size=3, target=(0, 2, 1.5))
    k.light("AREA", (-4, -4, 3), color=(1.0, 0.8, 0.55), energy=500, size=5, target=(0, 2, 1.5))
    k.sun(azimuth=-40, elevation=50, color=(1.0, 0.75, 0.4), strength=1.0)
    k.camera((0.2, -2.9, 1.45), (0, 3.0, 2.0), lens=24)
    k.post(kuwahara=5, bloom=0.4, bloom_threshold=0.9, vignette=0.25, saturation=1.15, contrast=6, tint=(1.0, 0.85, 0.65, 0.06))
