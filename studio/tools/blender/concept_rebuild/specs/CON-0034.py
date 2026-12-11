"""CON-0034 Luminous Yantra Temple Tapasya: a warrior in still tapasya on a glowing emerald-gold floor yantra inside a
dark gunmetal stone colonnade, two carved dvarapala guardians flanking him, teal mist shafts falling from the roof;
low 35 mm dead-centre symmetrical frame. No seated-lotus pose exists: Arjuna kneels with joined hands."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Luminous Yantra Temple Tapasya"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior in meditative stillness at the centre of the yantra", src="description", tags=["arjuna"], min=0.02, where="center"),
    dict(item="Glowing circular floor yantra", src="description / assets (floor yantra)", tags=["yantra"], min=0.02),
    dict(item="Dark carved stone colonnade", src="description / assets (carved pillar hall)", tags=["colonnade"], min=0.15),
    dict(item="Carved guardian statues flanking him", src="description / assets (guardian statues)", tags=["guardians"], min=0.03),
    dict(item="Teal mist shafts from above", src="lighting_plan", tags=["shafts"], min=0.01),
    dict(item="Smooth low 35 mm frontal symmetrical camera", src="camera_plan / style camera_angle", cam=dict(lens_min=30, lens_max=40, z_max=1.3)),
    dict(item="Emerald-gold floor emissive key with teal mist, hard top rim", src="lighting_plan / style lighting", visual=True),
    dict(item="Gunmetal grey, pure black and saturated emerald/cyan-green emissives; austere nocturnal ritual mood", src="palette / vfx", visual=True),
]
VISUAL = {6: "partial: the emerald-gold yantra under-lights Arjuna and the guardians' plinths strongly, but the teal mist shafts read as solid opaque cones rather than soft mist and the top rim on him is weak", 7: "pass: gunmetal stone colonnade, black voids and saturated emerald with gold yantra lines; austere and ritual. He kneels in pranam (no seated-lotus pose exists) and is small in frame; the guardians are dark blocky masses"}


def build(k):
    import math
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.3)
    k.world_sky(zenith=(0.003, 0.006, 0.006), horizon=(0.01, 0.02, 0.02), strength=1.0)
    stone = k.mat_noise("gunmetal_stone", (0.05, 0.055, 0.06), (0.14, 0.15, 0.16), scale=3, rough=0.55, metal=0.3, bump=0.5)
    wall = k.mat_noise("hall_wall", (0.02, 0.022, 0.025), (0.06, 0.065, 0.07), scale=2, rough=0.8, bump=0.4)
    floor = k.mat_noise("hall_floor", (0.02, 0.025, 0.025), (0.07, 0.08, 0.08), scale=1.5, rough=0.25, metal=0.2, bump=0.2)
    k.tag(k.plane("floor", 60, 80, (0, 15, 0), floor), "colonnade")
    for o in k.hall(length=30, width=11, h=7, spacing=4.5, m=stone, wall_m=wall):
        k.tag(o, "colonnade")

    yc = Vector((0, 10, 0.02))
    em = k.emission("yantra_emerald", (0.1, 1.0, 0.45), 5.0)
    gd = k.emission("yantra_gold", (1.0, 0.75, 0.25), 4.0)
    Y = [k.disc("yantra_bed", 2.3, (yc.x, yc.y, 0.01), k.mat("yantra_bed_m", (0.01, 0.03, 0.02), 0.4))]
    for i, (R, m) in enumerate(((2.15, em), (1.85, gd), (1.55, em), (0.55, gd))):
        Y.append(k.torus(f"yantra_ring{i}", R, 0.035, tuple(yc), m, seg=96, minor=6, scale=(1, 1, 0.3)))
    for j in range(16):   # lotus petals between the rings
        a = 2 * math.pi * j / 16
        p0 = yc + Vector((math.cos(a) * 1.55, math.sin(a) * 1.55, 0))
        p1 = yc + Vector((math.cos(a + 0.2) * 1.85, math.sin(a + 0.2) * 1.85, 0))
        p2 = yc + Vector((math.cos(a - 0.2) * 1.85, math.sin(a - 0.2) * 1.85, 0))
        Y.append(k.ribbon(f"petal{j}", [p0, (p1 + p2) / 2 * 1.0], [0.03, 0.03], gd))
    for t in range(2):    # interlocking triangles (shatkona)
        pts = []
        for j in range(4):
            a = math.radians(90 + 180 * t + 120 * j)
            pts.append(yc + Vector((math.cos(a) * 1.45, math.sin(a) * 1.45, 0.005)))
        Y.append(k.ribbon(f"tri{t}", pts, [0.04] * 4, em))
    for s in range(4):    # square bhupura gates
        a = math.radians(90 * s)
        c, sn = math.cos(a), math.sin(a)
        p = [yc + Vector((c * 2.3 - sn * x, sn * 2.3 + c * x, 0.005)) for x in (-2.3, 2.3)]
        Y.append(k.ribbon(f"bhupura{s}", p, [0.04, 0.04], gd))
    for o in Y:
        o.visible_shadow = False
        k.tag(o, "yantra")
    g = k.sphere("yantra_glow", 2.4, tuple(yc), k.glow_falloff("yantra_glow_m", (0.15, 1.0, 0.5), 1.2, 2.2), seg=32,
                 scale=(1, 1, 0.12))
    g.visible_shadow = False
    k.tag(g, "yantra_glow")
    for a in range(4):
        r = math.radians(45 + 90 * a)
        k.light("POINT", (yc.x + math.cos(r) * 1.2, yc.y + math.sin(r) * 1.2, 0.15), color=(0.2, 1.0, 0.5), energy=90, size=0.3)
    k.light("POINT", (0, yc.y - 1.0, 0.1), color=(1.0, 0.75, 0.3), energy=60, size=0.3)
    k.light("SPOT", (0, yc.y + 0.6, 8.0), color=(0.8, 0.95, 1.0), energy=900, size=0.3, target=(0, yc.y, 1.0), spot=22)

    h = k.hero("arjuna", (0, yc.y, 0), face=0, pose_name="kneel")

    for sx in (-1, 1):
        gs = k.guardian_statue((sx * 3.6, yc.y + 2.5, 0), h=5.2, m=stone, face=0)
        k.tag(gs, "guardians")
        k.light("POINT", (sx * 3.6, yc.y + 0.5, 0.3), color=(0.15, 0.9, 0.5), energy=120, size=0.4)

    for sx in (-1, 1):
        S = A.open_rays(k, (sx * 1.8, yc.y + 1.5, 12), (sx * 1.0, yc.y, 0), n=4, length=13, spread=6, width=(0.4, 1.0),
                        color=(0.2, 0.85, 0.75), strength=0.6, seed=5 + sx, name=f"shaft{sx}")
        for o in S:
            k.tag(o, "shafts")

    k.camera((0, 3.4, 0.7), (0, yc.y + 2, 1.35), lens=35)
    k.post(mist=(6, 30, (0.05, 0.25, 0.22), 0.35), bloom=0.6, bloom_threshold=1.0, vignette=0.35, saturation=1.1, contrast=10)
