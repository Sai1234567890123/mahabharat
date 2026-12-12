"""REF-0120 Vanaparva forest trail: low eye-level glide down a mossy trail through dense tall forest, sun breaking through
the canopy in shafts and dapples, ferns brushing the lens, a steep thatched A-frame hermitage hut glowing amber from
within, Arjuna walking the trail ahead, a red prayer cloth tied to a trunk as the one hot accent."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vanaparva Trail: Dappled Glide Past the Hermitage"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dense forest of tall trunks lining the trail", src="middle beats / blender_tasks", tags=["trees"], min=0.2),
    dict(item="Mossy ferns and undergrowth in the foreground", src="start beats (032-033)", tags=["ferns"], min=0.05),
    dict(item="A-frame hermitage hut with warm amber interior glow", src="middle beats (044-059) / palette", tags=["hut"], min=0.01),
    dict(item="Lone walker on the trail (hiker beat)", src="end beats (067-073)", tags=["arjuna"], min=0.003),
    dict(item="Light shafts through the canopy", src="vfx_elements", tags=["shafts"], min=0.01),
    dict(item="Low eye-level trail POV", src="camera_angle", cam=dict(z_max=1.6, pitch_min=-5)),
    dict(item="Crisp midday dappled light, deep moss green, bark brown, amber glow, red accent", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: deep moss greens, bark trunks, amber-glowing A-frame hermitage, red prayer cloth and a lone walker on the trail match the palette; light is an even sky fill with faint fake shafts rather than crisp sun dapples on the floor, the foreground ferns are flat dark cards with a stripy look and the canopy is blobby low-poly"}


def build(k):
    import math
    import _agent2 as A
    rnd = random.Random(20)
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    k.world_sky(zenith=(0.35, 0.55, 0.85), horizon=(0.75, 0.82, 0.8), ground=(0.15, 0.2, 0.1), strength=1.0)
    k.sun(azimuth=150, elevation=55, color=(1.0, 0.93, 0.78), strength=5.0, angle=1.0)
    k.ground(size=300, c1=(0.08, 0.13, 0.04), c2=(0.2, 0.22, 0.1), scale=0.7, bump=0.5)
    soil = k.mat_noise("trail_m", (0.16, 0.12, 0.08), (0.28, 0.22, 0.15), scale=1.5, rough=0.95, bump=0.4)
    k.tag(k.ribbon("trail", [(0.2 * math.sin(y * 0.15), y, 0.02) for y in range(-2, 60, 2)],
                   [2.2] * 31, soil, up=(0, 0, 1)), "trail")
    bark = k.mat_noise("bark_m", (0.22, 0.16, 0.1), (0.45, 0.38, 0.28), scale=3, rough=0.9, bump=0.8)
    leaf = k.mat_noise("leaf_m", (0.05, 0.16, 0.03), (0.2, 0.38, 0.08), scale=2, rough=0.7, bump=0.4)
    T, C = [], []
    for i in range(46):
        side = 1 if i % 2 else -1
        x = side * rnd.uniform(2.2, 14)
        y = rnd.uniform(1, 70)
        hh = rnd.uniform(18, 28)
        T.append(k.cyl(f"trunk{i}", rnd.uniform(0.25, 0.55), hh, (x, y, 0), bark, seg=10, r2=0.12))
        for j in range(3):
            C.append(k.sphere(f"crown{i}_{j}", rnd.uniform(2.5, 4.5), (x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2),
                                                                     hh * rnd.uniform(0.75, 1.0)), leaf, seg=10, scale=(1, 1, 0.6)))
    k.tag(k.join(T, "trunks"), "trees")
    crowns = k.join(C, "canopy")
    k.displace(crowns, 1.2, 1.5, 3)
    k.tag(crowns, "trees")
    # ferns: foreground cards both sides plus undergrowth
    fern = k.mat("fern_m", (0.06, 0.22, 0.04), 0.6)
    for i, (x, y, s) in enumerate(((-1.2, 0.6, 1.6), (1.3, 0.9, 1.7), (-1.8, 2.5, 1.5), (1.9, 3.2, 1.6), (-2.4, 6, 1.6), (2.5, 8, 1.5))):
        k.tag(k.fern_card((x, y, 0), size=s, m=fern, rot=(0, 0, rnd.uniform(-30, 30)), seed=i), "ferns")
    for sx in (-1, 1):
        k.tag(k.grass((sx * 7.5, 22), (5.5, 22), n=6000, h=(0.15, 0.5), m=fern, seed=2 + sx, name=f"undergrowth{sx}"), "ferns")
    # A-frame hermitage hut off the trail with warm glow
    thatch = k.mat_noise("thatch", (0.25, 0.18, 0.08), (0.4, 0.3, 0.14), scale=6, rough=1.0, bump=0.6)
    hx, hy = 4.8, 20
    H = [k.box("roofL", (0.25, 6, 6.2), (hx - 1.55, hy, 2.6), thatch, rot=(0, -30, 0)),
         k.box("roofR", (0.25, 6, 6.2), (hx + 1.55, hy, 2.6), thatch, rot=(0, 30, 0))]
    k.tag(k.join(H, "hut"), "hut")
    k.tag(k.ribbon("gable", [(hx, hy - 2.9, 0), (hx, hy - 2.9, 5.3)], [6.2, 0.0], k.mat("gable_m", (0.06, 0.04, 0.03), 0.9),
                   up=(0, 1, 0)), "hut")
    glow = k.emission("hut_glow", (1.0, 0.55, 0.18), 3)
    k.tag(k.plane("hut_door", 1.4, 2.2, (hx, hy - 2.95, 1.1), glow, rot=(90, 0, 0)), "hut")
    k.tag(k.plane("hut_window", 1.0, 0.8, (hx, hy - 2.95, 3.0), glow, rot=(90, 0, 0)), "hut")
    k.light("POINT", (hx, hy - 1, 1.5), color=(1.0, 0.55, 0.2), energy=600, size=0.5)
    # Arjuna walking the trail ahead, red prayer cloth on a trunk
    k.hero("arjuna", (0.1, 11, 0), face=170, pose_name="stand")
    k.tag(k.plane("red_cloth", 0.5, 1.2, (-2.0, 5.0, 1.8), k.mat("red_cloth_m", (0.75, 0.04, 0.03), 0.6), rot=(90, 0, 15)), "red")
    # canopy shafts and dust motes in the sun
    for o in k.light_rays((3, 40, 30), (-1, 8, 0), n=8, length=40, spread=6, width=(0.2, 0.8), color=(1.0, 0.92, 0.7),
                          strength=0.35, seed=3):
        k.tag(o, "shafts")
    k.tag(k.motes((0, 8, 2), (4, 6, 2), n=150, r=(0.008, 0.02), color=(1.0, 0.95, 0.75), strength=4, seed=1), "motes")
    k.camera((0.15, -1.6, 1.3), (0, 18, 2.6), lens=24)
    k.post(mist=(15, 70, (0.6, 0.72, 0.55), 0.3), bloom=0.4, contrast=10, saturation=1.15, vignette=0.25)
