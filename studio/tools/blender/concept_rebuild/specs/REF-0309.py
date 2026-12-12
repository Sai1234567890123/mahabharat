"""REF-0309 middle beat as a Mahabharata frame (9:16): the dark stone hypostyle Sabha hall of Hastinapura. Rows of
lathe-turned bell-and-star soapstone pillars, a concentric lotus coffer overhead, an elephant-plinth frieze along the
base, and perforated jali screens punching crisp white daylight beams across the charcoal basalt floor. Eye-level
hall perspective, architectural-photo realism."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Jali Light in the Dark Stone Sabha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Rows of lathe-turned bell-shaped stone pillars", src="start_beats / blender_tasks", tags=["pillars"], min=0.12),
    dict(item="Perforated jali window screens glowing with daylight", src="middle_beats", tags=["jali"], min=0.02),
    dict(item="Daylight shafts punching through the jali into the dark hall", src="vfx_elements / lighting", tags=["beams"], min=0.02),
    dict(item="Concentric carved lotus ceiling coffer", src="start_beats", tags=["coffer"], min=0.01),
    dict(item="Carved elephant plinth frieze along the base", src="end_beats", tags=["elephants"], min=0.004),
    dict(item="Dark hall perspective at eye level", src="camera_angle", cam=dict(z_min=1.0, z_max=2.2, lens_max=28)),
    dict(item="Stark dark interior with crisp white jali daylight beams", src="lighting", visual=True),
    dict(item="Charcoal basalt, slate-grey soapstone, crisp white window light", src="palette", visual=True),
]
VISUAL = {6: "partial: stark dark hall with light falling from the right-hand jali bays; the jali glow is soft grey and the daylight shafts are faint, not crisp white beams",
          7: "pass: charcoal basalt floor, slate-grey soapstone pillars, white light at the windows (the elephant frieze only just passes, 0.004)"}


def lathe_pillar(k, loc, h, m, name):
    x, y, z = loc
    P = [k.box(name + "_plinth", (1.3, 1.3, 0.5), (x, y, z + 0.25), m)]
    prof = [(0.5, 0.0), (0.38, 0.15), (0.48, 0.1), (0.3, 0.6), (0.42, 0.15), (0.55, 0.25), (0.42, 0.15), (0.3, 0.9),
            (0.36, 0.1), (0.5, 0.3), (0.36, 0.1), (0.28, 0.6), (0.6, 0.2), (0.75, 0.25)]
    zz = z + 0.5
    total = sum(p[1] for p in prof)
    sc = (h - 0.5) / total
    for i, (r, dh) in enumerate(prof):
        P.append(k.cyl(f"{name}_s{i}", r, dh * sc, (x, y, zz), m, seg=24, r2=prof[min(i + 1, len(prof) - 1)][0]))
        zz += dh * sc
    P.append(k.box(name + "_bracket", (1.7, 1.7, 0.3), (x, y, zz + 0.15), m))
    return k.join(P, name)


def build(k):
    import bpy
    import _agent4 as a4
    from mathutils import Vector
    rnd = random.Random(309)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.8, 0.85, 0.9), horizon=(0.9, 0.92, 0.95), strength=1.5)
    k.sun(azimuth=-75, elevation=28, color=(1.0, 0.96, 0.9), strength=8.0, angle=0.5)
    basalt = k.mat_noise("basalt", (0.02, 0.02, 0.022), (0.07, 0.068, 0.07), scale=5, rough=0.35, bump=0.3)
    soap = k.mat_noise("soapstone", (0.05, 0.05, 0.055), (0.16, 0.155, 0.15), scale=12, rough=0.4, bump=0.5)
    H, W = 5.0, 9.0
    shell = [k.box("floor", (W + 2, 30, 0.3), (0, 10, -0.15), basalt), k.box("ceiling", (W + 2, 30, 0.4), (0, 10, H + 0.2), soap),
             k.box("leftwall", (0.5, 30, H), (-W / 2 - 0.25, 10, H / 2), soap), k.box("backwall", (W + 2, 0.5, H), (0, 25, H / 2), soap)]
    # right wall: solid piers between jali screens
    jm = a4.jali_mat("jali_m", color=(0.12, 0.115, 0.11), scale=7, hole=0.3)
    J = []
    for i in range(6):
        y = -1 + i * 4.4
        shell.append(k.box(f"pier{i}", (0.6, 1.6, H), (W / 2 + 0.3, y, H / 2), soap))
        jl = k.plane(f"jali{i}", 2.8, H - 1.2, (0, 0, 0), jm, rot=(90, 0, 0))
        jl.location = (W / 2 + 0.3, y + 2.2, H / 2)
        jl.rotation_euler = (math.radians(90), 0, math.radians(90))
        J.append(jl)
        sky = k.plane(f"daylight{i}", 3.2, H, (0, 0, 0), k.emission("daylight_m", (1.0, 0.98, 0.95), 6.0))
        sky.location = (W / 2 + 1.6, y + 2.2, H / 2)
        sky.rotation_euler = (math.radians(90), 0, math.radians(90))
        sky.visible_shadow = False
        J.append(sky)
        k.light("AREA", (W / 2 + 3.0, y + 2.2, H + 0.5), color=(1.0, 0.97, 0.92), energy=6000, size=2.5, target=(-1.5, y + 1.0, 0))
        shell.append(k.box(f"sill{i}", (0.6, 2.8, 0.6), (W / 2 + 0.3, y + 2.2, 0.3), soap))
        shell.append(k.box(f"lintel{i}", (0.6, 2.8, 0.6), (W / 2 + 0.3, y + 2.2, H - 0.3), soap))
    for o in J:
        k.tag(o, "jali")
    for o in shell:
        k.tag(o, "hall")
    # pillar rows
    P = []
    for y in (2, 6.4, 10.8, 15.2, 19.6):
        for x in (-2.2, 2.2):
            P.append(lathe_pillar(k, (x, y, 0), H, soap, f"pil{x}_{y}"))
    for o in P:
        k.tag(o, "pillars")
    # concentric lotus coffer in the central bay
    C = []
    cc = Vector((0, 8.6, H - 0.05))
    for i, r in enumerate((1.9, 1.55, 1.2, 0.85, 0.5)):
        C.append(k.torus(f"coffer{i}", r, 0.1, tuple(cc - Vector((0, 0, i * 0.12))), soap, seg=48, minor=8))
    for i in range(12):
        a = 2 * math.pi * i / 12
        C.append(k.sphere(f"petal{i}", 0.3, tuple(cc + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, -0.5))), soap, scale=(1.4, 0.5, 0.3)))
    C.append(k.sphere("lotus_bud", 0.3, tuple(cc - Vector((0, 0, 0.7))), soap))
    for o in C:
        k.tag(o, "coffer")
    # elephant plinth frieze along the base of the left wall
    E = []
    for i in range(16):
        y = -2 + i * 1.6
        x = -W / 2 + 0.25
        E += [k.sphere(f"ele{i}", 0.45, (x, y, 0.55), soap, scale=(0.7, 1.0, 0.8)),
              k.sphere(f"eleh{i}", 0.26, (x + 0.12, y - 0.5, 0.65), soap),
              k.cyl(f"elet{i}", 0.06, 0.4, (x + 0.15, y - 0.55, 0.15), soap, r2=0.03)]
    k.tag(k.join(E, "elephants"), "elephants")
    # daylight beams through the jali (fake shafts: from outside the screens down across the floor)
    sd = Vector((-math.cos(math.radians(28)) * math.cos(math.radians(-75 + 180)), 0, -math.sin(math.radians(28))))
    for i in range(6):
        y = -1 + i * 4.4 + 2.2
        for o in k.light_rays((W / 2 + 6, y + 1.2, H + 2.4), (-1.0, y - 0.6, 0), n=3, length=12, spread=5, width=(0.5, 1.2),
                              color=(1.0, 0.97, 0.92), strength=0.25, seed=i, name=f"beam{i}"):
            k.tag(o, "beams")
    k.camera((-2.4, -3.5, 1.6), (2.4, 14, 1.9), lens=22)
    k.light("AREA", (0, 10, H - 0.3), color=(0.8, 0.85, 0.9), energy=600, size=8, target=(0, 10, 0))
    k.post(bloom=0.5, bloom_threshold=0.9, vignette=0.3, contrast=12, saturation=0.85)
