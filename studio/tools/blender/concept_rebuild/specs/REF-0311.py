"""REF-0311 as a Mahabharata frame (9:16): looking up the carved outer wall of a Hoysala-style dark schist temple, the
kind of sanctum wall Indraprastha's sculptors would raise. Star-plan plinth mouldings, a hamsa and vine-scroll band,
a row of deity niches under makara arches, a crowded narrative frieze, lathe-turned pillars carrying madanika
bracket dancers under the overhanging eave, pale overcast sky above. Soft overcast light, deep crevice occlusion."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Madanika Brackets on the Schist Temple Wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Deity reliefs in niches under makara arches", src="start_beats", tags=["deities"], min=0.03),
    dict(item="Horizontal narrative and animal frieze bands", src="start_beats / middle_beats", tags=["friezes"], min=0.06),
    dict(item="Stepped star-plan plinth mouldings", src="start_beats / blender_tasks", tags=["plinth"], min=0.03),
    dict(item="Salabhanjika / madanika bracket dancers under the eave", src="middle_beats", tags=["madanika"], min=0.01),
    dict(item="Lathe-turned stone pillars", src="blender_tasks", tags=["pillars"], min=0.04),
    dict(item="Overhanging eave against pale overcast sky", src="lighting", tags=["eave"], min=0.03, where="upper_half"),
    dict(item="Low angle looking up at the towering wall", src="camera_angle", cam=dict(z_max=2.0, pitch_min=15)),
    dict(item="Diffused overcast daylight, strong occlusion in the carving and under the eaves", src="lighting", visual=True),
    dict(item="Charcoal slate grey, warm soapstone taupe, mossy olive, pale overcast grey", src="palette", visual=True),
]
VISUAL = {7: "pass: soft diffused overcast light, a deep shadow band under the eave and inside the niche, occlusion in the scroll bands (mild)",
          8: "partial: warm taupe-grey stone and pale overcast sky; the stone reads lighter than dark chloritic schist and the mossy olive undertone is barely there. Two lathe pillars dominate the frame, the madanika brackets are small at the top corners and the figures are simple primitive figurines, not deep-undercut relief"}


def lathe_pillar(k, loc, h, m, name):
    x, y, z = loc
    P = [k.box(name + "_plinth", (0.9, 0.9, 0.4), (x, y, z + 0.2), m)]
    prof = [(0.36, 0.0), (0.27, 0.15), (0.34, 0.1), (0.22, 0.6), (0.3, 0.15), (0.4, 0.25), (0.3, 0.15), (0.22, 0.9),
            (0.26, 0.1), (0.36, 0.3), (0.26, 0.1), (0.2, 0.6), (0.42, 0.2), (0.52, 0.25)]
    zz = z + 0.4
    sc = (h - 0.4) / sum(p[1] for p in prof)
    for i, (r, dh) in enumerate(prof):
        P.append(k.cyl(f"{name}_s{i}", r, dh * sc, (x, y, zz), m, seg=24, r2=prof[min(i + 1, len(prof) - 1)][0]))
        zz += dh * sc
    P.append(k.box(name + "_bracket", (1.2, 1.2, 0.25), (x, y, zz + 0.12), m))
    return k.join(P, name)


def build(k):
    import _agent4 as a4
    rnd = random.Random(311)
    k.render_setup(samples=20, style="photoreal", exposure=1.0)
    k.world_sky(zenith=(0.62, 0.65, 0.68), horizon=(0.78, 0.79, 0.8), ground=(0.2, 0.19, 0.17), strength=2.2)
    k.sun(azimuth=15, elevation=50, color=(0.95, 0.95, 1.0), strength=1.3, angle=45)
    st = a4.schist_mat("schist", dark=(0.055, 0.055, 0.055), light=(0.3, 0.27, 0.22), patina=(0.16, 0.17, 0.08),
                       rough=0.5, scale=3.0, patina_amt=0.7, ao_dist=0.3)
    k.ground(c1=(0.1, 0.1, 0.09), c2=(0.2, 0.19, 0.16), scale=1.0, rough=0.9)
    Y = 4.0  # wall front face
    k.tag(k.box("wall", (14, 1.2, 9.0), (0, Y + 0.6, 4.5), st), "deities")
    # stepped star-plan plinth: stacked courses with 45-degree star points
    for i in range(5):
        k.tag(k.box(f"course{i}", (15 - 0.25 * i, 1.2, 0.32), (0, Y - 0.55 + 0.1 * i, 0.16 + 0.32 * i), st), "plinth")
    for j in range(9):
        x = -6 + j * 1.5
        for i in range(3):
            k.tag(k.box(f"star{j}_{i}", (0.7 - 0.1 * i, 0.7 - 0.1 * i, 0.32), (x, Y - 0.75 + 0.08 * i, 0.16 + 0.32 * i), st,
                        rot=(0, 0, 45)), "plinth")
    # animal / scroll friezes above the plinth
    k.tag(a4.hamsa_frieze(k, -7, 7, Y - 0.25, 1.6, 0.8, st, name="hamsa"), "friezes")
    k.tag(a4.scroll_band(k, -7, 7, Y - 0.2, 2.05, 0.9, st, name="scroll1"), "friezes")
    # deity niches with makara arches
    for j, x in enumerate((-2.6, 0.0, 2.6)):
        f = a4.figurine(k, (0, 0, 0), 1.7, st, rnd, name=f"deity{j}")
        o = k.join(f, f"deity{j}")
        o.location = (x, Y - 0.35, 2.45)
        k.tag(o, "deities")
        for sx in (-1, 1):
            k.tag(k.box(f"pilaster{j}{sx}", (0.18, 0.3, 2.0), (x + sx * 0.85, Y - 0.15, 3.45), st), "deities")
        k.tag(k.arch((x - 0.85, Y - 0.2, 4.45), (x + 0.85, Y - 0.2, 4.45), 0.55, 0.16, st, name=f"makara{j}", pointed=1.0), "deities")
        k.tag(k.sphere(f"makarahead{j}a", 0.13, (x - 0.9, Y - 0.35, 4.55), st, seg=10, scale=(1.4, 1, 0.8)), "deities")
        k.tag(k.sphere(f"makarahead{j}b", 0.13, (x + 0.9, Y - 0.35, 4.55), st, seg=10, scale=(1.4, 1, 0.8)), "deities")
    # crowded narrative frieze band
    k.tag(k.box("narr_band", (14, 0.4, 0.95), (0, Y - 0.05, 5.6), st), "friezes")
    x = -6.8
    i = 0
    while x < 6.8:
        f = a4.figurine(k, (0, 0, 0), 0.8, st, rnd, name=f"narr{i}")
        o = k.join(f, f"narr{i}")
        o.location = (x, Y - 0.3, 5.15)
        k.tag(o, "friezes")
        x += 0.42
        i += 1
    k.tag(a4.scroll_band(k, -7, 7, Y - 0.25, 6.15, 0.8, st, name="scroll2"), "friezes")
    # overhanging eave (chhajja) and the roof courses above
    k.tag(k.box("eave", (15, 2.6, 0.28), (0, Y - 0.9, 7.05), st, rot=(-14, 0, 0)), "eave")
    k.tag(k.box("eave_lip", (15, 0.2, 0.35), (0, Y - 2.15, 6.75), st), "eave")
    k.tag(a4.hamsa_frieze(k, -7, 7, Y - 0.1, 7.5, 0.7, st, name="parapet"), "eave")
    k.tag(k.box("roofmass", (14, 2.0, 2.0), (0, Y + 0.6, 8.6), st), "eave")
    # lathe-turned pillars carrying madanika bracket dancers
    for sx in (-1, 1):
        px = sx * 1.3
        k.tag(lathe_pillar(k, (px, Y - 1.6, 0), 5.9, st, name=f"pillar{sx}"), "pillars")
        f = a4.figurine(k, (0, 0, 0), 1.25, st, rnd, name=f"madanika{sx}")
        o = k.join(f, f"madanika{sx}")
        o.location = (px + sx * 0.45, Y - 1.75, 5.15)
        o.rotation_euler = (math.radians(-12), math.radians(sx * 22), 0)
        k.tag(o, "madanika")
        k.tag(k.cyl(f"madcanopy{sx}", 0.35, 0.3, (px + sx * 0.65, Y - 1.85, 6.4), st, seg=10, r2=0.1), "madanika")
    # receding superstructure courses above the roof
    for i in range(5):
        w = 13 - i * 2.2
        k.tag(k.box(f"super{i}", (w, 1.6, 1.1), (0, Y + 1.0 + i * 0.5, 10.1 + i * 1.1), st), "eave")
        k.tag(a4.scroll_band(k, -w / 2, w / 2, Y + 0.15 + i * 0.5, 9.7 + i * 1.1, 0.6, st, name=f"superscroll{i}"), "eave")
    k.camera((0.0, -1.5, 1.0), (0.0, Y, 4.2), lens=22)
    k.post(vignette=0.2, contrast=8, saturation=0.85)
