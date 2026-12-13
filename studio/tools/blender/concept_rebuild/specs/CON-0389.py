"""CON-0389 Maya Sabha disorienting hall of mirrors & Kala (Time) cosmic clockwork: symmetrical botanical emerald moss
tunnel bursting with vibrant magenta floral arches, giant interlocking burnished brass clockwork gears, warm fairy
lights, and a bright glowing white portal slit at the center."""
import math
import random

TITLE = "Maya Sabha mirror tunnel: mossy floral arches, brass Kala gears & white portal"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical mossy emerald arches and vibrant magenta floral garlands", src="description / palette", tags=["floral_tunnel"], min=0.25),
    dict(item="Giant interlocking burnished brass clockwork gears framing the tunnel", src="description / palette", tags=["brass_gears"], min=0.10),
    dict(item="Bright glowing white celestial portal slit at the axial focal point", src="lighting / description", tags=["white_portal"], min=0.02, where="center"),
    dict(item="Warm dotted golden fairy-light motes along the mossy tunnel", src="lighting / description", tags=["fairy_lights"], min=0.008),
    dict(item="Centered symmetrical axial tunnel POV framing", src="camera", cam=dict(lens_max=30, z_min=1.2, z_max=2.4, pitch_min=-5, pitch_max=6)),
    dict(item="Warm tungsten spotlights on dark brass gears and magenta blooms against deep emerald moss", src="lighting", visual=True),
]
VISUAL = {5: "partial: warm tungsten light glints on the brass gears and magenta blooms in a dark tunnel, but the emerald moss reads only on arch rims, motes are busy and the portal blows out white"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A

    k.render_setup(samples=20, style="photoreal", exposure=-0.05)
    k.world_sky(zenith=(0.015, 0.04, 0.06), horizon=(0.04, 0.10, 0.14), ground=(0.01, 0.03, 0.02), strength=0.6)

    emerald = k.mat_noise("tun_emerald", (0.04, 0.16, 0.06), (0.10, 0.30, 0.10), scale=2.2, rough=0.82, bump=0.45)
    magenta = k.mat_noise("tun_magenta", (0.68, 0.06, 0.38), (0.94, 0.18, 0.56), scale=3.5, rough=0.55)
    brass = k.mat("kala_brass", (0.78, 0.54, 0.14), rough=0.26, metal=0.94)
    mirror_fl = k.mat("mirror_floor", (0.02, 0.05, 0.04), rough=0.04, spec=0.96)

    # Reflective symmetrical mirror floor + mossy floral arch tunnel
    fl = k.plane("mirror_walk", 28.0, 46.0, (0.0, 12.0, 0.0), mirror_fl)
    k.tag(fl, "floral_tunnel")

    rnd = random.Random(89)
    for i in range(6):
        y = -1.5 + i * 3.8
        a = k.arch((-4.2, y, 0.0), (4.2, y, 0.0), 4.6, 0.85, emerald, name=f"moss_arch{i}", pointed=0.6)
        k.tag(a, "floral_tunnel")
        for sx in (-1, 1):
            p = k.pillar((sx * 4.2, y, 0.0), h=2.6, r=0.42, m=emerald, name=f"tun_p{sx}_{i}")
            k.tag(p, "floral_tunnel")
            for bi in range(4):
                bx = sx * (3.6 - bi * 0.65)
                bz = 2.2 + bi * 0.72
                bl = k.sphere(f"bloom{sx}_{i}_{bi}", rnd.uniform(0.32, 0.52), (bx, y - 0.2, bz), magenta, seg=10, scale=(1.2, 0.8, 0.9))
                k.tag(bl, "floral_tunnel")

    # Giant interlocking burnished brass Kala clockwork gears: solid toothed discs facing the camera, framing the tunnel
    dark_brass = k.mat("kala_brass_dark", (0.30, 0.19, 0.05), rough=0.4, metal=0.9)

    def gear(gx, gy, gz, gr, n, phase, name):
        P = [k.cyl(name + "_disc", gr, 0.16, (gx, gy, gz), brass, seg=64, rot=(90, 0, 0)),
             k.torus(name + "_ring", gr * 0.62, gr * 0.06, (gx, gy - 0.18, gz), dark_brass, rot=(90, 0, 0), seg=48, minor=6),
             k.cyl(name + "_hub", gr * 0.18, 0.3, (gx, gy - 0.05, gz), dark_brass, seg=24, rot=(90, 0, 0))]
        for t in range(n):
            ang = 2 * math.pi * t / n + phase
            P.append(k.box(name + f"_t{t}", (gr * 0.16, 0.16, gr * 0.2),
                           (gx + math.cos(ang) * gr * 1.04, gy - 0.08, gz + math.sin(ang) * gr * 1.04), brass,
                           rot=(0, -math.degrees(ang) + 90, 0)))
        return k.join(P, name)

    for gi, (gx, gy, gz, gr, n) in enumerate((
        (-2.75, 0.4, 3.35, 1.25, 16), (2.75, 0.4, 3.35, 1.25, 16),
        (-1.35, 0.7, 4.25, 0.62, 9), (1.35, 0.7, 4.25, 0.62, 9),
        (-2.6, 0.5, 1.45, 0.72, 10), (2.6, 0.5, 1.45, 0.72, 10),
        (-2.3, 8.0, 3.2, 1.3, 16), (2.3, 8.0, 3.2, 1.3, 16),
        (0.0, 13.5, 4.6, 1.5, 18),
    )):
        k.tag(gear(gx, gy, gz, gr, n, 0.1 * gi, f"kala_gear{gi}"), "brass_gears")

    # Bright glowing white portal slit at far axial focal point
    portal = k.plane("white_portal", 2.2, 4.6, (0.0, 21.0, 2.3), k.emission("portal_w", (1.0, 0.98, 0.95), 8.0), rot=(90, 0, 0))
    p_halo = k.halo((0.0, 20.6, 2.3), 2.4, (0.95, 0.98, 1.0), 4.0, face_to=(0.0, -6.5, 1.75), rings=1, rays=12, name="p_bloom")
    k.tag(portal, "white_portal")
    k.tag(p_halo, "white_portal")

    # Warm dotted golden fairy-light motes along the mossy arches
    fairy = k.motes((0.0, 6.0, 2.8), (3.9, 8.5, 1.9), 260, (0.05, 0.09), (1.0, 0.78, 0.28), 12.0, seed=89, name="fairy_lights")
    k.tag(fairy, "fairy_lights")

    k.light("SPOT", (0.0, 2.0, 5.5), (1.0, 0.78, 0.36), 1800, 1.0, target=(0.0, 6.0, 2.0), spot=65.0)
    k.light("AREA", (0.0, 19.0, 2.5), (0.95, 0.98, 1.0), 3200, 3.0, target=(0.0, 4.0, 1.8))

    k.camera((0.0, -6.5, 1.75), (0.0, 18.0, 2.0), lens=24)
    k.post(mist=(10, 42, (0.04, 0.12, 0.10), 0.35), bloom=0.65, bloom_threshold=0.9, contrast=10, saturation=1.18, vignette=0.28)
