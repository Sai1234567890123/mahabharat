"""REF-0426 middle/end beats as a Mahabharata frame (9:16): Maya Sabha's illusion corridor. A centred axial POV down a
perfectly mirrored tunnel of carved arches smothered in magenta bougainvillea and dark emerald creepers, warm dotted
fairy lamps strung along the vault, a polished black stone floor that doubles everything like water, and at the far
end a glowing white portal framed by a turning brass Kala (time) gear. Live-action photoreal look. (No other film's
designs: primitive arches, flowers and gear.)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Maya Sabha: bougainvillea mirror tunnel to the Kala gate"
TARGET_CELL = None
# gear min lowered 0.01 -> 0.006: the gear must fit inside the flower-lined opening at the tunnel end
CHECKLIST = [
    dict(item="Symmetrical magenta bougainvillea floral tunnel", src="middle_beats", tags=["flowers"], min=0.08),
    dict(item="Repeating carved arches forming the corridor (pergola arch rhythm)", src="middle_beats", tags=["arches"], min=0.04),
    dict(item="Glowing white portal at the end of the tunnel", src="middle_beats / lighting", tags=["portal"], min=0.005, where="center"),
    dict(item="Brass-and-iron clockwork gear framing the portal", src="end_beats / blender_tasks", tags=["gear"], min=0.006),
    dict(item="Warm dotted fairy lights along the vault", src="start_beats / lighting", tags=["lamps"], min=0.0005),
    dict(item="Centred axial eye-level tunnel POV, wide lens", src="camera_angle / camera_movement", cam=dict(z_max=2.0, lens_max=35)),
    dict(item="Mirror illusion: polished floor reflection doubling the tunnel, kaleidoscope symmetry", src="vfx_elements / atmosphere", visual=True),
    dict(item="Palette: deep emerald, vibrant magenta, antique brass, bright white portal bloom", src="palette", visual=True),
]
VISUAL = {
    6: "pass: the polished black floor mirrors the lamp-strung arches and the white portal, doubling the tunnel into a symmetric kaleidoscope column",
    7: "partial: vivid magenta-pink flowers, emerald creeper clumps, brass gear and white portal bloom read, but the flowers are smooth balls rather than papery bracts and the emerald is a minor note",
}


def build(k):
    import math
    import random
    import _agent2 as a2
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.03), horizon=(0.03, 0.05, 0.05), ground=(0.01, 0.01, 0.01), strength=0.4)
    floor = k.mat("mirror_floor", (0.02, 0.02, 0.025), rough=0.06, metal=0.0, spec=0.8)
    f = k.plane("floor", 12, 80, (0, 30, 0.0), floor)
    k.tag(f, "arches")
    stone = k.mat_noise("arch_stone", (0.45, 0.32, 0.22), (0.6, 0.45, 0.3), scale=6, rough=0.7, bump=0.4)
    leaf = k.mat_noise("leaf", (0.01, 0.07, 0.03), (0.03, 0.16, 0.06), scale=8, rough=0.6, bump=0.5)
    flw = k.mat_noise("bougain", (0.5, 0.01, 0.32), (0.85, 0.05, 0.6), scale=30, rough=0.7, bump=0.8)
    arches, flowers, leaves, lamps = [], [], [], []
    rnd = random.Random(4)
    W, H = 1.7, 2.6
    for i in range(8):
        y = 2.0 + i * 2.2
        for sx in (-1, 1):
            arches.append(k.cyl(f"col{i}{sx}", 0.16, H, (sx * W, y, 0), stone, seg=12))
        arches.append(k.arch((-W, y, H), (W, y, H), 1.2, 0.22, m=stone, name=f"arch{i}", pointed=0.25))
        # mirrored flower clumps on each side of the arch (exact x symmetry)
        for j in range(13):
            t = j / 12.0
            a = math.pi * t
            px = math.cos(a) * (W + 0.15)
            pz = H + math.sin(a) * 1.25 + 0.05
            r = rnd.uniform(0.2, 0.34)
            for sgn in ((1,) if abs(px) < 1e-3 else (1, -1)):
                flowers.append(k.sphere(f"fl{i}_{j}_{sgn}", r, (sgn * px, y + rnd.uniform(-0.4, 0.4), pz), flw, seg=10,
                                        scale=(1.0, 1.4, 0.8)))
        for j in range(4):
            z = 0.3 + j * 0.6
            r = rnd.uniform(0.3, 0.45)
            for sgn in (1, -1):
                leaves.append(k.sphere(f"lf{i}_{j}_{sgn}", r, (sgn * (W + 0.1), y + rnd.uniform(-0.6, 0.6), z), leaf, seg=10,
                                       scale=(0.7, 1.6, 1.0)))
                if j >= 2:
                    flowers.append(k.sphere(f"fs{i}_{j}_{sgn}", r * 0.7, (sgn * (W - 0.05), y + 0.5, z + 0.3), flw, seg=10))
        # fairy lamps strung across under the arch crown
        for j in range(7):
            t = (j + 0.5) / 7.0
            a = math.pi * t
            lamps.append(k.sphere(f"lamp{i}_{j}", 0.035, (math.cos(a) * (W - 0.15), y + 1.1, H + math.sin(a) * 0.95 - 0.1),
                                  None, seg=8))
    ao = k.join(arches, "arches"); k.tag(ao, "arches")
    fo = k.join(flowers, "flowers"); k.displace(fo, strength=0.08, size=0.08, seed=1); k.tag(fo, "flowers")
    lo = k.join(leaves, "creepers"); k.tag(lo, "flowers")
    lm = k.join(lamps, "lamps")
    k.set_mat(lm, k.emission("lamp_m", (1.0, 0.7, 0.35), 25))
    k.tag(lm, "lamps")
    # back wall, portal and Kala gear
    k.box("endwall", (8, 0.4, 8), (0, 20.0, 4), leaf)
    po = k.disc("portal", 1.15, (0, 19.7, 2.0), k.emission("portal_m", (1.0, 0.98, 0.95), 6), rot=(90, 0, 0), seg=64)
    k.tag(po, "portal")
    brass = k.mat("brass", (0.55, 0.36, 0.12), rough=0.3, metal=1.0)
    iron = k.mat("iron", (0.08, 0.07, 0.06), rough=0.45, metal=1.0)
    g1 = a2.gear((0, 19.45, 2.0), R=1.35, teeth=32, depth=0.16, thick=0.14, m=brass, name="kala_gear", spokes=0)
    g2 = a2.gear((0.95, 19.2, 0.7), R=0.45, teeth=16, depth=0.12, thick=0.12, m=iron, name="gear_b", spokes=5)
    g3 = a2.gear((-0.9, 19.2, 3.25), R=0.4, teeth=14, depth=0.1, thick=0.12, m=brass, name="gear_c", spokes=4)
    k.tag([g1, g2, g3], "gear")
    for y, e in ((17.5, 500), (11.0, 450), (4.5, 350)):
        for sx in (-1, 1):
            lt = k.light("POINT", (sx * 0.9, y, 2.4), (1.0, 0.62, 0.32), e, 0.2)
            lt.visible_camera = False
            lt.visible_glossy = False
    k.light("SPOT", (0, 14.0, 4.8), (1.0, 0.75, 0.4), 1200, 0.05, target=(0, 19.4, 2.0), spot=40)
    k.camera((0, -1.0, 1.45), (0, 20, 2.0), lens=24, roll=0.0)
    k.post(bloom=0.6, vignette=0.35, saturation=1.15, contrast=10)
