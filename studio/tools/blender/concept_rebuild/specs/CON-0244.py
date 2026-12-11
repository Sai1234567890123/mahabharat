"""CON-0244 Hero prop / relief-carving lookdev: dark schist Ganesha panel above hamsa and chariot-wheel friezes (Dwaraka)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Schist Relief Lookdev: Ganesha and Attendants above Hamsa Friezes"
CHECKLIST = [
    dict(item="Carved Ganesha deity panel with attendants", src="description", tags=["ganesha"], min=0.05),
    dict(item="Attendant figures flanking the deity", src="description", tags=["attendants"], min=0.03),
    dict(item="Scrolled hamsa / medallion friezes stacked below", src="description", tags=["friezes"], min=0.15),
    dict(item="Chariot-wheel relief band on the plinth", src="story / assets", tags=["chariot_relief"], min=0.01),
    dict(item="Three-quarter eye-level close view along the plinth", src="camera", cam=dict(pitch_min=-10, pitch_max=12, z_max=2.5, lens_min=28)),
    dict(item="Grazing daylight with silver-grey specular on polished schist", src="lighting", visual=True),
    dict(item="Gunmetal grey, silver-slate highlights, warm ochre patina in recesses", src="lighting palette", visual=True),
    dict(item="Museum-grade deep undercut micro-carving", src="vfx / style", visual=True),
]
TARGET_CELL = (3, 5)
VISUAL = {5: "partial: soft daylight from front-left with some sheen on the bands, but no true silver-grey specular grazing",
          6: "partial: grey stone and ochre recesses read; stone is too pale and clean, not gunmetal schist",
          7: "fail: figures are smooth blob primitives (Ganesha head cropped by frame); no undercut micro-carving density"}


def hamsa(k, loc, s, m, name):
    x, y, z = loc
    return [k.sphere(name + "_b", 0.09 * s, (x, y, z), m, seg=10, scale=(1.4, 0.6, 0.8)),
            k.cyl(name + "_n", 0.02 * s, 0.12 * s, (x + 0.1 * s, y, z + 0.02 * s), m, seg=6, rot=(0, 20, 0)),
            k.sphere(name + "_h", 0.035 * s, (x + 0.14 * s, y, z + 0.14 * s), m, seg=8),
            k.sphere(name + "_t", 0.05 * s, (x - 0.12 * s, y, z + 0.06 * s), m, seg=8, scale=(1.2, 0.5, 1.4))]


def ganesha(k, loc, s, m, name="ganesha"):
    import _agent4 as a4
    x, y, z = loc
    P = [k.box(name + "_pl", (0.9 * s, 0.4 * s, 0.12 * s), (x, y, z + 0.06 * s), m),
         k.sphere(name + "_legs", 0.32 * s, (x, y - 0.05 * s, z + 0.3 * s), m, seg=16, scale=(1.3, 0.7, 0.55)),
         k.sphere(name + "_belly", 0.3 * s, (x, y - 0.1 * s, z + 0.62 * s), m, seg=16, scale=(1.0, 0.8, 1.0)),
         k.sphere(name + "_chest", 0.24 * s, (x, y - 0.05 * s, z + 0.9 * s), m, seg=16, scale=(1.2, 0.7, 0.8)),
         k.sphere(name + "_head", 0.2 * s, (x, y - 0.1 * s, z + 1.18 * s), m, seg=16, scale=(1.0, 0.9, 1.05)),
         k.cyl(name + "_crown", 0.15 * s, 0.4 * s, (x, y - 0.05 * s, z + 1.3 * s), m, seg=10, r2=0.04 * s),
         k.disc(name + "_prab", 0.75 * s, (x, y + 0.12 * s, z + 1.05 * s), m, rot=(90, 0, 0), seg=32)]
    for sx in (-1, 1):
        P.append(k.sphere(name + f"_ear{sx}", 0.2 * s, (x + sx * 0.24 * s, y - 0.02 * s, z + 1.17 * s), m, seg=12, scale=(0.9, 0.2, 1.1)))
        P.append(k.cyl(name + f"_ua{sx}", 0.05 * s, 0.45 * s, (x + sx * 0.25 * s, y - 0.1 * s, z + 0.95 * s), m, seg=8, rot=(0, sx * 140, 0)))
        P.append(k.cyl(name + f"_la{sx}", 0.05 * s, 0.4 * s, (x + sx * 0.28 * s, y - 0.15 * s, z + 0.85 * s), m, seg=8, rot=(30, sx * 60, 0)))
        P.append(k.sphere(name + f"_tsk{sx}", 0.025 * s, (x + sx * 0.07 * s, y - 0.28 * s, z + 1.08 * s), m, seg=6, scale=(1, 1, 2.5)))
    P.append(a4.tube(k, [(x, y - 0.27 * s, z + 1.15 * s), (x + 0.02 * s, y - 0.33 * s, z + 0.95 * s),
                         (x + 0.1 * s, y - 0.33 * s, z + 0.75 * s), (x + 0.2 * s, y - 0.3 * s, z + 0.7 * s)], 0.06 * s, 0.03 * s, m,
                     name=name + "_trunk"))
    beads = [k.sphere(f"{name}_rud{i}", 0.025 * s, (x + math.sin(i / 13 * math.pi) * 0.22 * s - 0.11 * s + i * 0.017 * s,
                                                      y - 0.26 * s, z + 0.95 * s - math.sin(i / 13 * math.pi) * 0.25 * s), m, seg=6)
             for i in range(14)]
    return k.join(P + beads, name)


def build(k):
    import _agent4 as a4
    rnd = random.Random(244)
    k.render_setup(samples=20, style="photoreal", exposure=0.6)
    k.world_sky(zenith=(0.55, 0.57, 0.6), horizon=(0.7, 0.7, 0.7), strength=2.5)
    schist = k.mat_noise("schist", (0.07, 0.07, 0.075), (0.27, 0.265, 0.26), scale=14, rough=0.28, bump=1.0, detail=12)
    recess = k.mat_noise("ochre_patina", (0.1, 0.08, 0.05), (0.26, 0.2, 0.12), scale=8, rough=0.8, bump=0.6)
    L, X0, X1 = 12.0, -6.0, 6.0
    fr, wh = [], []
    fr.append(k.box("plinth_core", (L, 0.6, 2.0), (0, 0.3, 0.6), recess))
    # stacked mouldings: chariot-wheel band, scroll medallion band, hamsa band, each between projecting cornices
    bands = [(-0.2, "scroll"), (0.35, "hamsa"), (0.9, "scroll"), (1.35, "wheel")]
    for bi, (z, kind) in enumerate(bands):
        fr.append(k.box(f"corn{bi}", (L, 0.35, 0.07), (0, -0.12, z - 0.04), schist))
        fr.append(k.box(f"corn_t{bi}", (L, 0.3, 0.05), (0, -0.1, z + 0.46), schist))
        x = X0
        P = []
        while x < X1:
            if kind == "wheel":
                wh.append(k.wheel((x, -0.05, z + 0.21), r=0.18, spokes=8, m=schist, face=90, name=f"whl{bi}_{int(x * 10)}"))
                x += 0.5
            elif kind == "scroll":
                P.append(k.torus(f"sc{bi}_{int(x * 10)}", 0.16, 0.03, (x, -0.05, z + 0.21), schist, rot=(90, 0, 0), seg=24, minor=6))
                P.append(k.sphere(f"scf{bi}_{int(x * 10)}", 0.08, (x, -0.06, z + 0.21), schist, seg=10, scale=(1, 0.5, 1)))
                P.append(k.torus(f"sl{bi}_{int(x * 10)}", 0.07, 0.02, (x + 0.2, -0.05, z + 0.33), schist, rot=(90, 0, 0), seg=16, minor=5))
                x += 0.4
            else:
                P += hamsa(k, (x, -0.06, z + 0.2), 1.3, schist, f"hm{bi}_{int(x * 10)}")
                x += 0.36
        if P:
            fr.append(k.join(P, f"band{bi}"))
    for o in fr:
        k.tag(o, "friezes")
    for o in wh:
        k.tag(o, "chariot_relief")
    # deity register: niche back wall, Ganesha centre, attendants either side, more deity bays along the wall
    wall = k.box("upper_wall", (L, 0.5, 2.6), (0, 0.35, 3.1), recess)
    k.tag(wall, "friezes")
    att = []
    for bx in (-3.0, 0.0, 3.0):
        if bx == 0.0:
            k.tag(k.displace(ganesha(k, (bx, -0.05, 1.85), 1.1, schist), 0.015, 0.04), "ganesha")
        else:
            att += a4.figurine(k, (bx, -0.05, 1.85), 1.5, schist, rnd, name=f"dv{bx}")
        for sx in (-1, 1):
            att += a4.figurine(k, (bx + sx * 0.95, -0.03, 1.85), 0.95, schist, rnd, name=f"at{bx}_{sx}")
        k.tag(k.arch((bx - 1.3, -0.1, 3.4), (bx + 1.3, -0.1, 3.4), 0.5, 0.08, m=schist, name=f"torana{bx}", pointed=0.5), "friezes")
    k.tag(k.displace(k.join(att, "attendants"), 0.012, 0.03), "attendants")
    k.tag(k.box("eave", (L, 1.0, 0.15), (0, -0.3, 4.1), schist), "friezes")
    k.ground(size=60, c1=(0.25, 0.25, 0.24), c2=(0.38, 0.37, 0.35), loc=(0, 0, -0.75))
    # grazing late-afternoon sun from the right along the wall + soft overcast fill
    k.sun(azimuth=-55, elevation=35, color=(1.0, 0.93, 0.82), strength=3.0, angle=4.0)
    k.camera((-1.9, -2.9, 1.9), (0.6, 0.0, 2.15), lens=35)
    k.post(vignette=0.25, contrast=12, saturation=0.8)
