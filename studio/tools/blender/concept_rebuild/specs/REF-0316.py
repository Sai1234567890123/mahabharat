"""REF-0316 as a Mahabharata frame (9:16): the Pandavas' exile boat drifting up a sacred Himalayan gorge of the Ganga. From
water level, looking slightly up a towering wet limestone wall draped in moss and jungle, a thin silver waterfall plunges
hundreds of feet into dark slate-green mirror water, mist breathing at its foot; a small wooden boat with five figures gives
the scale. Soft overcast light, misty mountain walls behind. Photoreal."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Exile Boat beneath the Gorge Waterfall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Towering vertical limestone cliff walls", src="blender_tasks / end_beats", tags=["cliffs"], min=0.3),
    dict(item="Thin silver waterfall ribbon plunging down the cliff", src="end_beats / vfx", tags=["waterfall"], min=0.004),
    dict(item="Dark slate-green mirror river water", src="end_beats / palette", tags=["water"], min=0.15),
    dict(item="Moss / vine / jungle foliage on the cliff", src="blender_tasks", tags=["foliage"], min=0.03),
    dict(item="Mist dispersing at the cliff base", src="vfx", tags=["mist"], min=0.01),
    dict(item="Small Pandava exile boat for scale", src="mahabharata_application", tags=["boat"], min=0.001),
    dict(item="Water-level eye-line looking slightly up", src="camera_angle", cam=dict(z_max=3.0, pitch_min=3)),
    dict(item="Soft diffused overcast light; emerald and slate water, moss green, limestone tan-grey, cloud white",
         src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: soft overcast light, a towering moss-stained limestone wall with a thin silver waterfall into dark slate-green mirror water, mist at its foot and a tiny boat for scale; the moss clumps read as flat floating green pads and the vines as thin sticks, the water is more black than emerald, and the gorge is one wall rather than twin spires"}


def cliff(k, x0, x1, y, z1, m, rnd, name, depth=12.0, face=-1):
    """stratified cliff wall between x0 and x1: stacked slabs of jittered depth (horizontal strata, vertical fissures)"""
    P = []
    z = 0.0
    i = 0
    while z < z1:
        hh = rnd.uniform(3, 9)
        nx = int((x1 - x0) / 7) + 1
        for j in range(nx):
            w = (x1 - x0) / nx
            d = depth + rnd.uniform(-2.5, 2.5) - z * 0.02
            P.append(k.box(f"{name}{i}_{j}", (w * rnd.uniform(0.96, 1.08), d, hh * rnd.uniform(1.0, 1.15)),
                           (x0 + w * (j + 0.5), y - face * d / 2, z + hh / 2), m))
        z += hh
        i += 1
    return k.join(P, name)


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(316)
    k.render_setup(samples=20, style="photoreal", exposure=0.9)
    k.world_sky(zenith=(0.45, 0.5, 0.55), horizon=(0.75, 0.78, 0.8), ground=(0.2, 0.24, 0.22), strength=1.4)
    k.sun(azimuth=-20, elevation=50, color=(0.9, 0.93, 1.0), strength=2.0, angle=15)
    lime = k.mat_noise("limestone", (0.07, 0.1, 0.05), (0.42, 0.39, 0.33), scale=0.08, rough=0.55, bump=0.8)
    moss = k.mat_noise("moss", (0.03, 0.07, 0.02), (0.08, 0.15, 0.04), scale=3, rough=0.8, bump=0.6)
    # the big wall ahead (across the river) and the gorge side walls: dense displaced slabs (scale baked before displace)
    from mathutils import Matrix
    def slab(name, size, loc, rotz, seed):
        o = k.sphere(name, 1.0, (0, 0, 0), lime, seg=72)
        o.data.transform(Matrix.Diagonal((*size, 1.0)))
        k.displace(o, strength=4.0, size=9.0, seed=seed)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rotz))
        return k.tag(o, "cliffs") or o
    slab("wall_back", (50, 14, 260), (4, 86, 0), 0, 1)
    slab("buttress", (18, 14, 220), (-26, 74, 0), 10, 2)
    slab("wall_left", (70, 12, 200), (-52, 10, 0), -72, 3)
    slab("wall_right", (70, 12, 220), (54, 18, 0), 70, 4)
    # misty mountain walls beyond
    k.tag(k.mountains((0, 220, 0), 400, 260, depth=20, m=k.mat("far_walls", (0.38, 0.42, 0.44), 0.9), seed=3, name="far", peaks=6),
          "cliffs")
    # moss beards and jungle clumps clinging to ledges + hanging vines
    F = []
    for i in range(36):              # jungle clumps on ledges, rim and the waterline
        p = Vector((rnd.uniform(-36, 40), 72.5 + rnd.uniform(-1, 1), rnd.choice((rnd.uniform(1, 10), rnd.uniform(30, 120), 162))))
        r = rnd.uniform(3, 7)
        c = k.sphere(f"moss{i}", r, tuple(p), moss, seg=16, scale=(1.5, 0.6, 0.7))
        F.append(c)
    vine = k.mat("vine", (0.04, 0.09, 0.03), 0.8)
    for i in range(40):
        x = rnd.uniform(-38, 38); z = rnd.uniform(40, 150)
        F.append(k.ribbon(f"vine{i}", [(x, 71.0, z), (x + rnd.uniform(-1, 1), 70.8, z - rnd.uniform(10, 30))], [0.9, 0.2], vine,
                          up=(0, 1, 0)))
    k.tag(k.join(F, "foliage"), "foliage")
    # thin silver waterfall from the rim of the back wall into the river
    fy = lambda z: 86 - 14 * math.sqrt(1 - (z / 260) ** 2) - 3.5
    wf = k.ribbon("waterfall", [(6, fy(165), 165), (6.3, fy(110), 110), (6.0, fy(50), 50), (6.4, fy(0), 0)], [0.7, 0.9, 1.3, 2.0],
                  k.mat("falls", (0.85, 0.9, 0.92), rough=0.3, emit=(0.8, 0.86, 0.9), emit_strength=0.35), up=(0, 1, 0))
    k.tag(wf, "waterfall")
    # spray mist at its foot (soft see-through cards)
    for i in range(4):
        d = k.disc(f"spray{i}", 5 + i * 3, (6 + rnd.uniform(-3, 3), 64 - i * 2, 3 + i * 2),
                   a4.soft_glow(f"spray{i}_m", (0.85, 0.88, 0.9), 0.22, 1.6), rot=(90, 0, 0))
        d.scale = (1.4, 1, 0.6); d.visible_shadow = False
        k.tag(d, "mist")
    # mirror river
    water = k.mat("river", (0.01, 0.04, 0.03), rough=0.04, spec=0.6)
    k.tag(k.plane("water", 600, 600, (0, 100, 0.0), water), "water")
    # the exile boat: a slim wooden hull with five seated figures and a pole
    wood = k.mat("hull", (0.18, 0.1, 0.05), 0.7)
    cloth = k.mat("ochre_robes", (0.55, 0.32, 0.12), 0.8)
    B = [k.sphere("hull", 1.0, (0, 0, 0.15), wood, seg=16, scale=(4.2, 0.85, 0.35)),
         k.box("deck", (6.5, 1.4, 0.12), (0, 0, 0.42), wood)]
    for j in range(5):
        x = -2.4 + j * 1.2
        B.append(k.cyl(f"fig{j}", 0.24, 0.75, (x, 0, 0.45), cloth, seg=10, r2=0.15))
        B.append(k.sphere(f"head{j}", 0.13, (x, 0, 1.33), k.mat("skin", (0.35, 0.18, 0.09), 0.5), seg=10))
    B.append(k.cyl("pole", 0.04, 4.2, (3.2, 0, 0.4), wood, seg=6, rot=(0, -25, 0)))
    boat = k.join(B, "boat")
    boat.location = (-3, 22, 0.0)
    boat.rotation_euler = (0, 0, math.radians(18))
    k.tag(boat, "boat")
    k.camera((-2, -30, 1.6), (2, 60, 40), lens=24)
    k.post(mist=(40, 260, (0.66, 0.7, 0.72), 0.45), bloom=0.15, vignette=0.25, contrast=8, saturation=0.95)
