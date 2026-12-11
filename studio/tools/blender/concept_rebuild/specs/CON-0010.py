"""CON-0010 Moonlit Palace Hall Ambush (Hastinapur sabha): four armed sentries draw swords beneath warm wall diyas as an
agile intruder drops from the high moonlit stone arches. Low wide 24 mm symmetrical hall, cool indigo moonbeams vs
warm orange lamp pools. 2D anime / cel look."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Moonlit Palace Hall Ambush"
CHECKLIST = [
    dict(item="Four armed sentries drawing swords", src="description / assets", tags=["sentries"], min=0.03),
    dict(item="Drawn blades with smear arcs", src="description / animation", tags=["blades"], min=0.004),
    dict(item="Agile intruder dropping from the high arches", src="description / animation", tags=["intruder"], min=0.006, where="upper_half"),
    dict(item="Symmetrical stone arch hall", src="description / camera / assets", tags=["hall"], min=0.2),
    dict(item="Warm wall diyas", src="description / lighting", tags=["diyas"], min=0.001),
    dict(item="Billowing cloth ribbon on the intruder", src="animation / assets", tags=["ribbon"], min=0.002),
    dict(item="Low wide 24 mm symmetrical framing", src="camera", cam=dict(lens_max=26, z_max=1.2, pitch_min=5)),
    dict(item="Cool indigo moonbeams vs warm orange lamp pools", src="lighting", visual=True),
    dict(item="Tense, lethal nocturnal ambush in cel-shaded anime style", src="vfx / style", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "pass: indigo moonlit sky through open arches vs orange diya pools on the pillars", 8: "partial: symmetrical hall, sentries with cyan smear arcs read; intruder moved closer now passes (0.006) but is still a dark shape at the top under its smear and red ribbon, only just readable at thumbnail size"}


def build(k):
    import bpy
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.05), horizon=(0.06, 0.08, 0.2), ground=(0.02, 0.02, 0.04), strength=0.6,
                sun_dir=Vector((-0.3, 0.6, 0.75)).normalized(), sun_color=(0.75, 0.82, 1.0), sun_glow=6.0, glow_size=0.01,
                stars=0.6)
    k.sun(azimuth=150, elevation=55, color=(0.45, 0.55, 1.0), strength=2.6, angle=1.0)       # moonlight through the open arches
    stone = k.mat_noise("hall_stone", (0.3, 0.22, 0.17), (0.45, 0.34, 0.26), scale=3, rough=0.75)
    wall = k.mat_noise("hall_wall", (0.22, 0.15, 0.12), (0.32, 0.22, 0.17), scale=2, rough=0.8)
    H = k.hall(length=35, width=12, h=8, spacing=5, m=stone, wall_m=wall, arches=True, back_wall=True, roof=False)
    floor = k.ground(c1=(0.1, 0.07, 0.06), c2=(0.18, 0.13, 0.1), scale=1.5, rough=0.25, bump=0.05)
    for o in H:
        k.tag(o, "hall")
    # warm wall diyas on the inner face of each pillar
    lamp = k.emission("diya_flame", (1.0, 0.55, 0.15), 30)
    bowl = k.mat("diya_bowl", (0.5, 0.3, 0.12), 0.4, metal=0.6)
    D = []
    for side in (-1, 1):
        for i in range(7):
            y = i * 5
            x = side * (6 - 0.95)
            D.append(k.cyl(f"diya{side}_{i}", 0.16, 0.32, (x, y, 2.62), lamp, seg=8, r2=0.0))
            k.cyl(f"diyab{side}_{i}", 0.24, 0.1, (x, y, 2.52), bowl, seg=12, r2=0.14)
            if i < 5:
                k.light("POINT", (x - side * 0.3, y, 2.8), color=(1.0, 0.5, 0.15), energy=70, size=0.2)
    for o in D:
        k.tag(o, "diyas")
    # four sentries drawing swords, two pairs flanking the nave
    blade = k.mat("blade", (0.85, 0.88, 0.95), 0.15, metal=1.0)
    rnd = random.Random(4)
    src = None
    for i, (x, y, face) in enumerate(((-2.6, 7.0, 25), (2.6, 7.3, -25), (-3.6, 11.5, 15), (3.8, 11.8, -15))):
        if src is None:
            src = k.kit("krk_kaurava_soldier", (x, y, 0), face)
            s = src
        else:
            s = k.instance(src, (x, y, 0), face)
        k.tag(s, "sentries")
        sx = 1 if x < 0 else -1
        sw = k.sword((x + sx * 0.35, y - 0.2, 1.5), length=1.0, m=blade, rot=(rnd.uniform(-35, -15), sx * rnd.uniform(25, 45), 0),
                     name=f"sword{i}")
        k.tag(sw, "blades")
        sm = k.smear((x + sx * 0.3, y - 0.1, 1.6), 1.05, 20 if sx > 0 else 100, 120 if sx > 0 else 200, width=0.18,
                     color=(0.7, 0.85, 1.0), strength=7, plane_rot=(75, 0, rnd.uniform(-20, 20)), name=f"smear{i}")
        k.tag(sm, "blades")
    # intruder dropping from the arches, body tilted head-down in a twisting fall
    O = Vector((0.4, 7.4, 4.0))
    h = k.hero("arjuna", tuple(O), face=10, pose_name="sword_draw", tag_name="intruder")
    h.rig.rotation_euler = (math.radians(-30), math.radians(25), math.radians(10))
    bpy.context.view_layer.update()
    isw = k.sword(tuple(O + Vector((0.6, -0.5, 1.4))), length=0.95, m=blade, rot=(-60, 30, 0), name="intruder_sword")
    k.tag(isw, "intruder")
    red = k.mat("uttariya", (0.8, 0.05, 0.06), 0.5)
    rb = k.ribbon("ribbon", [O + Vector(v) for v in ((-0.1, 0.1, 1.0), (-0.8, 0.4, 1.9), (-1.5, 0.5, 2.4), (-2.4, 0.9, 3.1),
                                                      (-3.2, 1.0, 3.4))],
                  [0.22, 0.3, 0.32, 0.25, 0.08], red, up=(0, 1, 0.2))
    k.tag(rb, "ribbon")
    k.smear(tuple(O + Vector((0.3, -0.3, 0.8))), 1.3, -40, 120, width=0.22, color=(0.75, 0.9, 1.0), strength=8,
            plane_rot=(80, 20, 0), name="intruder_smear")
    k.light("SPOT", (-3, 16, 12), color=(0.6, 0.72, 1.0), energy=4000, size=0.5, target=tuple(O + Vector((0, 0, 1))), spot=20)
    k.light("SPOT", (3, 2, 1.5), color=(1.0, 0.55, 0.2), energy=1500, size=0.5, target=tuple(O + Vector((0, 0, 1))), spot=20)
    # moonbeams slanting in through the open arches, pooling on the floor
    for o in k.light_rays((-14, 34, 40), (1, 14, 0), n=7, length=40, spread=5, width=(0.3, 1.4), color=(0.5, 0.6, 1.0),
                          strength=0.5, seed=7):
        o.name = "moonbeam"
    k.camera((0.0, 0.0, 0.75), (0.0, 14.0, 5.0), lens=24)
    k.post(mist=(20, 50, (0.08, 0.1, 0.25), 0.4), bloom=0.8, bloom_threshold=0.8, posterize=9, ink=0.9, vignette=0.35,
           saturation=1.15)
