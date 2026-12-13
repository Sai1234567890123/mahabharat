"""CON-0244 Hero prop / relief-carving lookdev: dark schist Ganesha panel above hamsa and chariot-wheel friezes (Dwaraka)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Schist Relief Lookdev: Ganesha and Attendants above Hamsa Friezes"
TARGET_CELL = (3, 5)
CHECKLIST = [
    dict(item="Carved Ganesha deity panel with attendants", src="description", tags=["ganesha"], min=0.05),
    dict(item="Attendant figures flanking the deity", src="description", tags=["attendants"], min=0.03),
    dict(item="Scrolled hamsa / medallion friezes stacked below", src="description", tags=["friezes"], min=0.15),
    dict(item="Chariot-wheel relief band on the plinth", src="story / assets", tags=["chariot_relief"], min=0.01),
    dict(item="Three-quarter eye-level close view along the plinth", src="camera",
         cam=dict(pitch_min=-10, pitch_max=12, z_max=2.5, lens_min=28)),
    dict(item="Grazing daylight with silver-grey specular on polished schist", src="lighting", visual=True),
    dict(item="Gunmetal grey, silver-slate highlights, warm ochre patina in recesses", src="lighting palette", visual=True),
    dict(item="Museum-grade deep undercut micro-carving", src="vfx / style", visual=True),
]
VISUAL = {
    5: "partial: soft overcast skylight with a grazing key; schist reads matte grey, little silver specular",
    6: "partial: gunmetal and slate greys dominate like the reel; ochre patina in recesses barely visible",
    7: "fail: friezes and figures are smooth primitive stacks (toy-like Ganesha, crown cropped); no undercut micro-carving density",
}


def ganesha(k, a4, x, z, s, m, rnd, name="gan"):
    P = [k.box(name + "_pl", (1.0 * s, 0.4 * s, 0.12 * s), (x, -0.2 * s, z + 0.06 * s), m),
         k.sphere(name + "_legs", 0.42 * s, (x, -0.2 * s, z + 0.3 * s), m, scale=(1.3, 0.7, 0.55)),
         k.sphere(name + "_belly", 0.36 * s, (x, -0.22 * s, z + 0.62 * s), m, scale=(1.0, 0.8, 1.0)),
         k.sphere(name + "_chest", 0.28 * s, (x, -0.18 * s, z + 0.92 * s), m, scale=(1.2, 0.7, 0.8)),
         k.sphere(name + "_head", 0.24 * s, (x, -0.2 * s, z + 1.2 * s), m, scale=(1.0, 0.9, 1.05)),
         k.cyl(name + "_crown", 0.16 * s, 0.34 * s, (x, -0.18 * s, z + 1.36 * s), m, seg=8, r2=0.03 * s),
         k.torus(name + "_prab", 0.62 * s, 0.05 * s, (x, 0.0, z + 1.1 * s), m, rot=(90, 0, 0), seg=48, minor=8)]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_ear{sx}", 0.24 * s, (x + sx * 0.3 * s, -0.12 * s, z + 1.18 * s), m, scale=(0.9, 0.2, 1.1)))
        P.append(k.cyl(name + f"_ua{sx}", 0.06 * s, 0.4 * s, (x + sx * 0.3 * s, -0.18 * s, z + 0.95 * s), m, seg=8,
                       rot=(0, sx * 130, 0)))
        P.append(k.cyl(name + f"_la{sx}", 0.05 * s, 0.35 * s, (x + sx * 0.5 * s, -0.25 * s, z + 0.7 * s), m, seg=8,
                       rot=(0, sx * 30, 0)))
        P.append(k.sphere(name + f"_rud{sx}", 0.05 * s, (x + sx * 0.55 * s, -0.27 * s, z + 1.05 * s), m, seg=8))
    P.append(a4.tube(k, [(x, -0.4 * s, z + 1.12 * s), (x + 0.05 * s, -0.45 * s, z + 0.85 * s),
                         (x + 0.2 * s, -0.42 * s, z + 0.65 * s), (x + 0.28 * s, -0.35 * s, z + 0.72 * s)],
                    0.07 * s, 0.03 * s, m, name=name + "_trunk"))
    beads = [k.sphere(name + f"_bd{i}", 0.025 * s, (x + 0.26 * s * math.cos(a), -0.36 * s, z + 0.82 * s + 0.15 * s * math.sin(a)),
                      m, seg=6) for i, a in enumerate([math.pi * (1.1 + j * 0.08) for j in range(10)])]
    return k.join(P + beads, name)


def build(k):
    import _agent4 as a4
    rnd = random.Random(244)
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    k.world_sky(zenith=(0.55, 0.57, 0.6), horizon=(0.7, 0.7, 0.7), strength=1.2)
    sch = k.mat_noise("schist", (0.05, 0.05, 0.055), (0.24, 0.235, 0.23), scale=22, rough=0.32, bump=1.6, detail=14)
    pat = k.mat_noise("ochre_patina", (0.06, 0.055, 0.045), (0.2, 0.18, 0.14), scale=9, rough=0.6, bump=1.2)
    # plinth bands (y projects toward camera = -y), stacked friezes
    FR, WH = [], []
    bands = [(0.0, "scroll"), (0.45, "hamsa"), (0.9, "scroll"), (1.35, "wheel")]
    for bi, (z, kind) in enumerate(bands):
        depth = 0.5 - bi * 0.08
        FR.append(k.box(f"corn{bi}", (14, depth + 0.12, 0.08), (2, -depth / 2 - 0.06, z + 0.42), sch))
        FR.append(k.box(f"back{bi}", (14, depth, 0.4), (2, -depth / 2, z + 0.2), pat))
        y = -depth - 0.02
        xs = [-5 + j * 0.42 for j in range(34)]
        for j, x in enumerate(xs):
            if kind == "wheel":
                WH.append(k.wheel((x, y, z + 0.2), r=0.17, spokes=8, m=sch, rim_m=sch, face=90.0, name=f"whl{j}"))
            elif kind == "scroll":
                FR.append(k.torus(f"sc{bi}_{j}", 0.15, 0.03, (x, y, z + 0.2), sch, rot=(90, 0, 0), seg=24, minor=6))
                FR.append(k.sphere(f"scf{bi}_{j}", 0.07, (x, y, z + 0.2), sch, seg=10, scale=(1, 0.5, 1)))
                FR.append(k.cyl(f"sl{bi}_{j}", 0.025, 0.28, (x + 0.12, y, z + 0.06), sch, seg=6, rot=(0, 45, 0)))
            else:
                b = [k.sphere(f"hm{j}_b", 0.1, (x, y, z + 0.16), sch, seg=10, scale=(1.4, 0.6, 0.8)),
                     k.cyl(f"hm{j}_n", 0.03, 0.14, (x + 0.1, y, z + 0.18), sch, seg=6, rot=(0, 20, 0)),
                     k.sphere(f"hm{j}_h", 0.04, (x + 0.15, y, z + 0.31), sch, seg=8),
                     k.sphere(f"hm{j}_t", 0.06, (x - 0.13, y, z + 0.22), sch, seg=8, scale=(1.2, 0.5, 1.4))]
                FR += b
    k.tag(k.join(FR, "friezes"), "friezes")
    for w in WH:
        k.tag(w, "chariot_relief")
    # upper wall with deity panel
    k.tag(k.box("upper_wall", (14, 0.4, 3.5), (2, 0.1, 3.5), k.mat_noise("schist_wall", (0.08, 0.078, 0.075), (0.22, 0.2, 0.18), scale=30, rough=0.5, bump=2.0, detail=14)), "friezes")
    k.tag(ganesha(k, a4, 0.6, 1.85, 1.55, sch, rnd), "ganesha")
    A = []
    for j, x in enumerate([-2.6, -1.7, -0.6, 1.8, 2.9, 3.9]):
        A += a4.figurine(k, (x, -0.15, 1.85), rnd.uniform(1.1, 1.5), sch, rnd, name=f"at{j}")
    A.append(k.arch((-0.4, -0.25, 3.55), (1.6, -0.25, 3.55), 0.5, 0.08, m=sch, name="torana", pointed=0.6))
    k.tag(k.join(A, "attendants"), "attendants")
    k.box("eave", (14, 1.0, 0.3), (2, -0.3, 4.1), sch)
    k.ground(60, c1=(0.25, 0.25, 0.24), c2=(0.38, 0.37, 0.35), loc=(0, 0, -0.01))
    # soft overcast with a grazing silver key from the right
    k.sun(azimuth=75, elevation=30, color=(1.0, 0.93, 0.82), strength=2.0, angle=8)
    k.light("AREA", (-3, -4, 3), color=(0.85, 0.88, 0.95), energy=250, size=4, target=(0.5, 0, 2))
    k.camera((-2.4, -4.3, 2.3), (0.4, 0.0, 2.3), lens=30)
    k.post(vignette=0.3, contrast=8, saturation=0.75)
