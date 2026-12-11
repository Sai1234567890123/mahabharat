"""CON-0168 Look: a colossal lotus-crowned golden Gada towers into a blazing amber sky between dark cliff walls; Karna
stands tiny on the foreground cliff at bottom-left, looking up. Extreme wide, steep low angle."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Colossal Lotus-Crowned Gada Towers Over Karna"
TARGET_CELL = (0, 1)
CHECKLIST = [
    dict(item="Colossal lotus-crowned golden Gada with temple relief bands towering into the sky", src="description", tags=["gada"], min=0.08),
    dict(item="Tiny robed figure (Karna) on the foreground cliff, bottom-left", src="description", tags=["karna"], min=0.002, where="left"),
    dict(item="Foreground cliff and dark stone walls framing the shot", src="description / style", tags=["cliff"], min=0.15),
    dict(item="Starburst flare behind the Gada head", src="lighting", tags=["flare"], min=0.005),
    dict(item="Glowing solar energy trails streaming down from the Gada head", src="vfx", tags=["trails"], min=0.003),
    dict(item="Volumetric god-rays and drifting dust", src="style vfx", tags=["rays"], min=0.01),
    dict(item="Extreme wide steep low-angle upward tilt", src="camera", cam=dict(lens_max=24, pitch_min=20)),
    dict(item="Burnished gold, bronze, sandstone ochre, ivory clouds, sepia-amber sky", src="palette", visual=True),
]
VISUAL = {}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(5)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    head = Vector((6, 160, 150))
    k.world_sky(zenith=(0.35, 0.25, 0.15), horizon=(1.0, 0.75, 0.45), ground=(0.5, 0.4, 0.3), strength=1.2,
                sun_dir=(head - Vector((0, 0, 0))).normalized(), sun_color=(1.0, 0.85, 0.6), sun_glow=3, glow_size=0.08)
    k.sun(180, 55, color=(1.0, 0.8, 0.55), strength=4.0)
    # the Gada: carved golden shaft rising out of the cloud sea, banded relief, ribbed lotus head
    gold = k.mat_noise("gada_gold", (0.45, 0.28, 0.08), (1.0, 0.72, 0.3), scale=6, rough=0.3, metal=1.0, bump=1.0)
    bronze = k.mat_noise("bronze", (0.25, 0.13, 0.05), (0.55, 0.35, 0.15), scale=10, rough=0.35, metal=1.0, bump=1.0)
    x, y = head.x, head.y
    Y, S = 105.0, 0.62
    P = [k.cyl("shaft", 4.0, 130, (x, y, -10), gold, seg=32, r2=3.0)]
    for i in range(14):
        z = -5 + i * 9
        P.append(k.torus(f"band{i}", 3.9 - i * 0.06, 0.6, (x, y, z), bronze, seg=48, minor=10))
    P.append(k.sphere("knob", 8, (x, y, 118), gold, seg=32, scale=(1, 1, 0.7)))
    P.append(k.cyl("neck", 5.5, 10, (x, y, 122), bronze, seg=32, r2=9))
    P.append(k.sphere("head", 14, (x, y, 142), gold, seg=48, scale=(1, 1, 1.15)))
    for i in range(24):          # vertical ribs on the head
        a = 2 * math.pi * i / 24
        P.append(k.sphere(f"rib{i}", 3.2, (x + math.cos(a) * 12.5, y + math.sin(a) * 12.5, 142), bronze, seg=12, scale=(0.5, 0.5, 4.0)))
    for i in range(16):          # lotus crown petals
        a = 2 * math.pi * i / 16
        p = k.sphere(f"petal{i}", 4.5, (x + math.cos(a) * 9, y + math.sin(a) * 9, 162), gold, seg=16, scale=(0.5, 0.9, 1.6))
        p.rotation_euler = (math.radians(-30) * math.sin(a), math.radians(30) * math.cos(a), a)
        P.append(p)
    P.append(k.cyl("finial", 2.5, 14, (x, y, 160), gold, seg=16, r2=0.3))
    gada = k.join(P, "gada")
    piv = bpy.data.objects.new("gada_pivot", None); k.link(piv)
    piv.location = (x, y, 0)
    gada.parent = piv
    gada.matrix_parent_inverse = piv.matrix_world.inverted()
    piv.location = (x, Y, -4)
    piv.scale = (S, S, S)
    head = Vector((x, Y, -4 + 142 * S))
    k.tag(gada, "gada")
    # cloud tops below, sunlit ivory
    cm = k.mat("cloud", (0.95, 0.85, 0.7), 0.9)
    C = [k.sphere(f"cl{i}", rnd.uniform(10, 25), (rnd.uniform(-150, 170), rnd.uniform(60, 300), rnd.uniform(-30, -12)), cm, seg=16,
                  scale=(1.4, 1.0, 0.5)) for i in range(60)]
    k.join(C, "clouds")
    # foreground cliff (bottom-left) and dark stone walls framing both sides
    rock = k.mat_noise("rock", (0.05, 0.03, 0.02), (0.3, 0.2, 0.12), scale=2, rough=0.9, bump=1.0)
    W = [k.box("cliff_top", (14, 22, 30), (-6, 4, -15), rock)]
    for i, (p, r, sc) in enumerate([((-40, 60, 20), 30, (0.6, 1.6, 2.5)), ((60, 70, 30), 32, (0.6, 1.6, 3.0)),
                                    ((-30, 140, 40), 30, (0.8, 1.0, 3.0)), ((75, 150, 50), 35, (0.8, 1.0, 3.0)),
                                    ((-14, 10, 0), 8, (1, 1.5, 0.6))]):
        o = k.sphere(f"wall{i}", r, p, rock, seg=20, scale=sc)
        k.displace(o, r * 0.3, 1.2, i)
        W.append(o)
    for o in W:
        k.tag(o, "cliff")
    # Karna on the cliff edge, back to us, hand raised to the Gada
    k.hero("karna", (-6.0, 10.0, 0), 185, "arms_raised")
    import _agent3; _agent3.no_hero_subsurf()
    k.light("AREA", (-6, 15, 4), color=(1.0, 0.7, 0.4), energy=800, size=3, target=(-6, 10, 1.2))
    cam = Vector((-1.2, -5.0, 0.6))
    # flare, energy trails, rays, dust
    fl = k.halo(head + Vector((0, 10, 3)), 16, color=(1.0, 0.85, 0.55), strength=5, face_to=cam, rays=18, name="flare")
    k.tag(fl, "flare")
    gm = k.glow_falloff("trail_m", (1.0, 0.8, 0.4), 12, 1.0)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        p0 = head + Vector((math.cos(a) * 9, math.sin(a) * 9 - 7, rnd.uniform(-5, 5)))
        p1 = p0 + Vector((rnd.uniform(-5, 5), -rnd.uniform(4, 10), -rnd.uniform(30, 60)))
        t = k.ribbon(f"trail{i}", [p0, p0.lerp(p1, 0.5) + Vector((rnd.uniform(-4, 4), 0, 0)), p1], [0.8, 0.5, 0.0], gm, up=(0, 1, 0))
        t.visible_shadow = False; k.tag(t, "trails")
    for o in k.light_rays(head + Vector((0, 20, 10)), (-6, 10, 0), n=10, length=200, spread=10, width=(3, 14),
                          color=(1.0, 0.8, 0.5), strength=0.6, seed=2):
        k.tag(o, "rays")
    k.tag(k.motes((-2, 12, 6), (10, 10, 6), n=300, r=(0.01, 0.04), color=(1.0, 0.8, 0.5), strength=8, seed=3), "rays")
    k.camera(cam, (2.0, 40, 17.5), lens=18)
    k.post(mist=(80, 500, (0.85, 0.65, 0.42), 0.3), bloom=0.9, bloom_threshold=0.8, kuwahara=5, vignette=0.4,
           contrast=12, saturation=1.05, tint=(1.0, 0.85, 0.65, 0.12))
