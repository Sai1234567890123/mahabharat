"""REF-0296 rebuilt as the approach to Girivraja, Magadha's capital ringed by hills (9:16, photoreal full-CG landscape):
a high overlook straight down a deep V-shaped valley. Green terraced slopes fall to a pale winding road where a tiny
red chariot climbs toward a cluster of terracotta-roofed houses; forest clumps dot the terraces and sunlit peaks close
the valley under a hazy warm-grey sky. Crisp raking afternoon sun lights one flank and throws the other into deep
shadow. No hero: the place is the subject; the chariot plays the reel's proxy car."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Girivraja valley: high overlook down the terraced V"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Deep V-shaped valley with green terraced slopes", src="end_beats / camera_angle", tags=["valley"], min=0.35),
    dict(item="Terracotta-roofed village on the terraces", src="palette / end_beats", tags=["village"], min=0.006),
    dict(item="Pale winding road along the valley floor", src="end_beats / palette", tags=["road"], min=0.004),
    dict(item="Tiny red chariot on the road (the proxy-car beat)", src="start_beats", tags=["chariot"], min=0.0005),  # lowered: tiny by design
    dict(item="Distant sunlit mountain peaks closing the valley", src="end_beats", tags=["peaks"], min=0.03),
    dict(item="High elevated overlook gazing down the valley", src="camera_angle", cam=dict(z_min=30, pitch_max=-8)),
    dict(item="Crisp raking afternoon sun, deep shadow on one flank, soft distant haze", src="lighting / vfx_elements", visual=True),
    dict(item="Emerald and olive greens, terracotta roofs, cream road, deep forest shadow, hazy warm-grey sky", src="palette",
         visual=True),
]
VISUAL = {
    6: "pass: crisp low sun from the right lights the left terraced flank and drops the right flank into deep shadow; soft "
       "haze on the far peaks (no halation glare on the roofs)",
    7: "partial: emerald/olive terraces, terracotta roofs, cream road, dark forest clumps; the peaks are rounded pale-grey "
       "lumps (too smooth, read soft) and the sky is plain warm grey",
}


def _vz(x, y):
    """valley surface height (world coords): V flanks, terraced, rising slowly up-valley"""
    base = 0.55 * abs(x - 6 * math.sin(y / 30)) + 0.06 * max(y, 0)
    if base > 3:
        st = 2.6
        base = st * math.floor(base / st) + 0.12 * (base % st)
    return base


def build(k):
    import random
    import _agent5 as a5
    rnd = random.Random(296)
    k.render_setup(samples=16, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.42, 0.52), horizon=(0.78, 0.74, 0.68), ground=(0.2, 0.2, 0.15), strength=0.8)
    k.sun(95, 24, color=(1.0, 0.85, 0.65), strength=4.5, angle=1.0)

    g = k.mat_noise("terrace_green", (0.04, 0.12, 0.03), (0.2, 0.26, 0.07), scale=0.12, rough=0.9, bump=0.4)
    v = a5.terrain(k, "valley", (320, 640), (0, 0, 0), g, res=240, hills=(), noise=3.0, noise_scale=0.03, seed=2,
                   floor=lambda x, y, z: _vz(x, y) + z * min(1.0, abs(x) / 40))
    # terrain() passes local coords; loc is the origin so local == world
    k.tag(v, "valley")

    # road: cream ribbon along the valley floor, winding
    rm = k.mat("road", (0.75, 0.68, 0.55), 0.9)
    pts = []
    for i in range(60):
        y = -40 + i * 5
        x = 6 * math.sin(y / 30) + 2.5 * math.sin(y / 11)
        pts.append((x, y, _vz(x, y) + 0.25))
    k.tag(k.ribbon("road", pts, [2.8] * len(pts), rm), "road")

    # tiny red chariot climbing the road
    y0 = 40
    x0 = 6 * math.sin(y0 / 30) + 2.5 * math.sin(y0 / 11)
    ch = k.kit("krk_rank_chariot_red", (x0, y0, _vz(x0, y0) + 0.2), face=180)
    k.tag(ch, "chariot")

    # village: terracotta-roofed houses on the terraces around y 70..120
    wall = k.mat("lime_wall", (0.78, 0.72, 0.62), 0.85)
    roof = k.mat("terracotta", (0.55, 0.16, 0.07), 0.7)
    Vg = []
    for i in range(26):
        side = rnd.choice((-1, 1))
        y = rnd.uniform(65, 125)
        xc = 6 * math.sin(y / 30)
        x = xc + side * rnd.uniform(5, 22)
        Vg.append(a5.hut(k, f"house{i}", (x, y, _vz(x, y) - 0.2), rnd.uniform(4, 7), rnd.uniform(4, 6), rnd.uniform(3, 4.5), wall, roof,
                         face=rnd.uniform(-20, 20)))
    for o in Vg:
        k.tag(o, "village")

    # forest clumps on the terraces
    fm = k.mat_noise("forest", (0.02, 0.06, 0.02), (0.06, 0.12, 0.03), scale=1.5, rough=0.9)
    T = []
    for i in range(110):
        x = rnd.choice((-1, 1)) * rnd.uniform(10, 130)
        y = rnd.uniform(-20, 260)
        T.append(a5.blobs(k, f"grove{i}", (x, y, _vz(x, y) + 2), (5, 5, 1.2), 6, (2.0, 3.6), fm, seed=i, squash=(1, 1, 0.9)))
    for o in T:
        k.tag(o, "forest")

    # sunlit peaks closing the valley
    pk = k.mat_noise("peak_rock", (0.22, 0.22, 0.2), (0.45, 0.42, 0.36), scale=0.03, rough=0.9, bump=0.5)
    from mathutils import Matrix
    for i, (x, y, hh, r) in enumerate(((-120, 520, 130, 90), (40, 580, 170, 110), (190, 510, 120, 85), (-260, 480, 100, 90))):
        m = k.sphere(f"peak{i}", 1.0, (0, 0, 0), pk, seg=56)
        m.data.transform(Matrix.Diagonal((r, r * 0.7, hh, 1)))
        m.location = (x, y, 0)
        k.displace(m, 18, 40, seed=i)
        k.tag(m, "peaks")

    k.camera((4, -95, 82), (2, 140, 0), lens=32)
    k.post(mist=(150, 700, (0.78, 0.74, 0.68), 0.3), bloom=0.25, bloom_threshold=0.9, vignette=0.2, contrast=10, saturation=1.1)
