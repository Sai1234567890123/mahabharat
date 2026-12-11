"""REF-0299 middle beat: the finished hidden sanctum of Patala (Naga-loka shrine). A cool blue-white sunbeam drops
through an open skylight in the cavern roof, through drifting mist, onto concentric carved stone rings in still
water, flanked by hanging palms and warm torch-lit carved pillars. Low reverent view across the rings, 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Skylight Sanctum of Patala: Sunbeam on the Water Mandala"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Soaring limestone cavern with an open skylight hole in its roof", src="start / middle beats", tags=["cave"], min=0.3),
    dict(item="Vertical sunbeam slicing through mist from the skylight", src="middle_beats / lighting", tags=["sunbeam"], min=0.02),
    dict(item="Concentric carved stone rings in the water floor (mandala)", src="middle_beats / shot_scale", tags=["rings"], min=0.04),
    dict(item="Warm torch-lit carved pillars", src="end_beats", tags=["pillars"], min=0.03),
    dict(item="Hanging cavern palms and vines", src="middle_beats", tags=["palms"], min=0.02),
    dict(item="Flickering torches", src="lighting", tags=["torches"], min=0.001),
    dict(item="Low reverent camera looking across the rings toward the beam", src="camera_angle", cam=dict(z_max=2.5, pitch_min=4)),
    dict(item="Dual-temperature light: cool blue-teal skylight vs warm amber torchlight; slate-teal, ice white, moss, ochre, amber", src="lighting / palette", visual=True),
]
VISUAL = {7: "partial: cool teal water and pale skylight beam vs small warm torch glows; beam reads as a broad milky blob, pillars and palms barely read, torchlight too weak on stone"}


def build(k):
    import _agent4 as a4
    rnd = random.Random(4)
    k.render_setup(samples=20, style="3d", exposure=0.5)
    k.world_sky(zenith=(0.45, 0.65, 0.9), horizon=(0.75, 0.85, 0.95), strength=2.5)
    k.sun(azimuth=10, elevation=84, color=(0.8, 0.92, 1.0), strength=7.0, angle=1.0)
    lime = k.mat_noise("limestone", (0.12, 0.11, 0.09), (0.32, 0.26, 0.17), scale=0.8, rough=0.85, bump=0.9)
    moss = k.mat_noise("moss", (0.03, 0.07, 0.03), (0.09, 0.16, 0.06), scale=2.0, rough=0.9)
    # cavern: thick torus roof (its hole is the skylight) + ring of boulder walls
    roof = k.torus("roof", 21, 12, (0, 4, 25), lime, seg=48, minor=24)
    k.displace(roof, strength=3.0, size=4.0, seed=2)
    cave = [roof]
    for i in range(18):
        a = 2 * math.pi * i / 18
        r = rnd.uniform(19, 23)
        cave.append(k.sphere(f"wall{i}", rnd.uniform(6, 8), (math.cos(a) * r, 4 + math.sin(a) * r, rnd.uniform(3, 9)), lime, seg=24,
                             scale=(1.0, 1.0, 1.6)))
    for i in range(20):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(10, 16)
        cave.append(k.cyl(f"stal{i}", rnd.uniform(0.4, 1.2), rnd.uniform(3, 7), (math.cos(a) * r, 4 + math.sin(a) * r, 17), lime,
                          seg=8, r2=0.05, rot=(180, 0, 0)))
    for o in cave[1:]:
        k.displace(o, strength=1.0, size=2.0, seed=len(o.name))
    for o in cave:
        k.tag(o, "cave")
    k.tag(k.plane("cave_floor", 80, 80, (0, 4, -0.3), lime), "cave")
    # still water and the carved ring mandala
    water = k.mat("pool", (0.02, 0.07, 0.08), rough=0.03, spec=0.9)
    k.tag(k.plane("water", 34, 34, (0, 4, 0.0), water), "water")
    rings = []
    for i, R in enumerate((1.6, 3.4, 5.4, 7.6, 9.8)):
        rings.append(k.torus(f"ring{i}", R, 0.32, (0, 4, 0.05), lime, seg=96, minor=8, scale=(1, 1, 0.55)))
        for j in range(int(R * 5)):
            a = 2 * math.pi * j / int(R * 5)
            rings.append(k.box(f"ring{i}_c{j}", (0.18, 0.5, 0.22), (math.cos(a) * R, 4 + math.sin(a) * R, 0.2), lime,
                               rot=(0, 0, math.degrees(a))))
    rings.append(k.cyl("dais", 0.9, 0.5, (0, 4, 0), lime, seg=32))
    rings.append(k.sphere("lingam", 0.35, (0, 4, 0.75), k.mat("dark_stone", (0.03, 0.03, 0.035), rough=0.25), scale=(1, 1, 1.5)))
    for o in rings:
        k.tag(o, "rings")
    # the beam: soft fake shafts from the skylight down onto the dais + drifting mist motes in it
    for o in k.light_rays((0, 4, 34), (0, 4, 0), n=9, length=36, spread=3.5, width=(1.2, 3.0), color=(0.75, 0.9, 1.0), strength=0.6, seed=2,
                          name="sunbeam"):
        k.tag(o, "sunbeam")
    k.tag(k.motes((0, 4, 8), (3.5, 3.5, 8), n=500, r=(0.01, 0.03), color=(0.85, 0.95, 1.0), strength=4, seed=5, name="sunbeam_motes"),
          "sunbeam")
    # carved pillars with torches around the pool
    flame_m = k.emission("torch_flame", (1.0, 0.55, 0.15), 50)
    pil, tor = [], []
    for i in range(8):
        a = math.radians(-90 + (i + 0.5) * 360 / 8)
        x, y = math.cos(a) * 12, 4 + math.sin(a) * 12
        pil.append(k.pillar((x, y, 0), h=6.5, r=0.55, m=lime, bands=6, name=f"pillar{i}"))
        bx = x * 0.93
        by = 4 + (y - 4) * 0.93
        tor.append(k.cyl(f"torch_stem{i}", 0.06, 0.7, (bx, by, 4.2), k.mat("iron", (0.05, 0.04, 0.03), 0.5), r2=0.12))
        tor.append(k.sphere(f"torch_fire{i}", 0.2, (bx, by, 5.05), flame_m, scale=(0.8, 0.8, 1.6)))
        g = k.sphere(f"torch_glow{i}", 0.9, (bx, by, 5.0), k.glow_falloff(f"torch_glow_m{i}", (1.0, 0.45, 0.1), 2.5, 2.5), seg=16)
        g.visible_shadow = False
        tor.append(g)
        k.light("POINT", (bx, by, 5.2), color=(1.0, 0.5, 0.15), energy=500, size=0.3)
    for o in pil:
        k.tag(o, "pillars")
    for o in tor:
        k.tag(o, "torches")
    # palms on the rim and green vines hanging from the skylight edge
    pal = []
    for i, a in enumerate((-160, -125, -55, -20, 40, 140)):
        a = math.radians(a)
        pal.append(a4.palm(k, (math.cos(a) * 15.5, 4 + math.sin(a) * 15.5, 0), h=rnd.uniform(9, 13), m=moss, lean=rnd.uniform(-12, 12),
                           seed=i, name=f"palm{i}"))
    for i in range(40):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(9.5, 12)
        x, y = math.cos(a) * r, 4 + math.sin(a) * r
        L = rnd.uniform(4, 10)
        pal.append(k.ribbon(f"vine{i}", [(x, y, 16), (x + rnd.uniform(-0.3, 0.3), y, 16 - L * 0.5), (x, y, 16 - L)],
                            [0.25, 0.18, 0.05], moss, up=(math.cos(a), math.sin(a), 0)))
    for o in pal:
        k.tag(o, "palms")
    k.light("AREA", (0, 4, 15), color=(0.45, 0.75, 0.9), energy=3000, size=8, target=(0, 4, 0))
    k.camera((0.8, -7.5, 1.6), (0, 4, 3.6), lens=17, dof_target=(0, 4, 1), fstop=11)
    k.post(mist=(8, 40, (0.55, 0.72, 0.8), 0.35), bloom=0.7, bloom_threshold=0.9, vignette=0.3, contrast=8, saturation=1.1)
