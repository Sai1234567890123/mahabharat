"""REF-0354 rebuilt as an original Mahabharata cosmology plate (9:16, painterly 2D): in deep cosmic black a great
pink lotus blooms and golden-skinned Brahma sits in meditation inside it (slight low, monumental framing). Three
glowing radial orbs hang around him as the colour-coded powers he draws on: electric-blue Space (Vishnu), blood-red
Time (Mahakaal) and radiant gold Power (Shakti), with floating cosmic bokeh embers. Brahma is the krishna rig
tinted gold (one head: the four-faced form is not modelled); no title text."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Brahma meditating in the cosmic lotus, drawing Space, Time and Power"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Golden-skinned Brahma meditating, centre frame", src="start_beats / middle_beats", tags=["brahma"], min=0.04,
         where="center"),
    dict(item="Great pink lotus blooming beneath him", src="start_beats", tags=["lotus"], min=0.05),
    dict(item="Three glowing radial energy orbs (Space blue, Time red, Power gold)", src="vfx_elements / middle_beats",
         tags=["orbs"], min=0.03),
    dict(item="Floating cosmic bokeh embers", src="vfx_elements", tags=["embers"], min=0.002),
    dict(item="Slight low-angle monumental framing", src="camera_angle", cam=dict(pitch_min=2, z_max=1.6)),
    dict(item="Radiant cosmic glows (pink lotus, cyan space, crimson rim, gold flash) in black void", src="lighting", visual=True),
    dict(item="Deep cosmic black, magenta-pink, electric blue, blood red, radiant gold; painterly 2D", src="palette / art_style",
         visual=True),
]
VISUAL = {5: "pass: black void with a glowing magenta-pink lotus, electric-blue, blood-red and gold orbs ringed in light, multicolour bokeh embers; crimson rim and gold key on Brahma",
          6: "partial: cosmic black, magenta, electric blue, blood red and gold all present with posterized painterly cel bands; Brahma reads bronze-brown rather than radiant gold (tinted krishna rig, single head: the four faces are not modelled)"}


def _padma(h):
    """seated cross-legged (padmasana), hands resting in the lap in dhyana mudra, head level"""
    from moves import arm
    h.move("torso", (0, 0.0, -0.62))
    h.move("foot_ik.L", (-0.22, -0.32, 0.12)); h.move("foot_ik.R", (0.22, -0.28, 0.08))
    for s in "LR":
        arm(h, s, (0.2, -0.25, -0.9), (-0.3, -0.85, 0.1), (-0.5, -0.7, 0.0))
    h.fingers("L", 25); h.fingers("R", 25)


def _lotus(k, loc, r, pink, pale, pod):
    P = [k.cyl("lotus_pod", r * 0.5, r * 0.18, (0, 0, r * 0.12), pod, seg=24)]
    for ring, (n, rr, tilt, m, sc) in enumerate(((12, r * 0.8, 72, pink, 1.0), (10, r * 0.62, 55, pink, 0.85),
                                                 (8, r * 0.42, 35, pale, 0.7))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring) / n
            p = k.sphere(f"lotus_pet{ring}_{i}", r * 0.38 * sc, (math.cos(a) * rr, math.sin(a) * rr, r * (0.18 + 0.12 * ring)), m,
                         seg=14, scale=(0.42, 1.0, 0.18))
            p.rotation_euler = (math.radians(tilt), 0, a - math.pi / 2)
            P.append(p)
    o = k.join(P, "lotus")
    o.location = loc
    return o


def build(k):
    import _agent5 as a5
    rnd = random.Random(354)
    k.POSES["padma_354"] = _padma
    k.render_setup(samples=16, style="anime", exposure=0.0)
    cam = (0.0, -5.6, 1.5)
    k.world_sky(zenith=(0.0, 0.0, 0.004), horizon=(0.015, 0.004, 0.02), ground=(0, 0, 0), strength=1.0, stars=0.6)
    pink = k.mat("lotus_pink", (0.95, 0.25, 0.5), 0.5, emit=(1.0, 0.25, 0.55), emit_strength=0.6)
    pale = k.mat("lotus_pale", (1.0, 0.7, 0.8), 0.5, emit=(1.0, 0.6, 0.75), emit_strength=0.3)
    pod = k.mat("lotus_pod", (0.95, 0.65, 0.2), 0.4)
    lo = _lotus(k, (0, 0, 0), 1.5, pink, pale, pod)
    k.tag(lo, "lotus")
    pads = k.mat("lotus_leaf", (0.04, 0.12, 0.1), 0.6)
    for i, (x, y) in enumerate(((-2.6, 0.8), (2.4, 1.2))):
        k.tag(k.cyl(f"pad{i}", 1.1, 0.04, (x, y, 0.05), pads, seg=32), "lotus")
    # Brahma: gold-tinted rig seated in the pod
    h = k.hero("krishna", (0, 0.05, 0.62), face=0, pose_name="padma_354", tag_name="brahma")
    a5.tint_hero(h, (1.0, 0.72, 0.18), fac=0.75)
    bpy_crown = k.mat("crown_gold", (1.0, 0.7, 0.2), 0.25, metal=1.0)
    import bpy
    bpy.context.view_layer.update()
    hd = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    k.tag(k.cyl("crown", 0.12, 0.3, (hd.x, hd.y, hd.z + 0.18), bpy_crown, seg=16, r2=0.04), "brahma")
    # three colour-coded orbs: Space (blue, left), Time (red, right), Power (gold, above and behind)
    orbs = []
    for name, c, p, r in (("space", (0.1, 0.55, 1.0), (-1.3, 1.2, 3.05), 0.45), ("time", (1.0, 0.05, 0.04), (1.3, 1.2, 3.05), 0.45),
                          ("power", (1.0, 0.72, 0.15), (0, 2.6, 3.75), 0.6)):
        orbs.append(k.sphere(f"orb_{name}_core", r * 0.45, p, k.emission(f"orb_{name}_m", c, 2.5), seg=24))
        orbs.append(k.sphere(f"orb_{name}_glow", r, p, k.glow_falloff(f"orb_{name}_g", c, 1.4, 1.6), seg=24))
        for j in range(2):
            t = k.torus(f"orb_{name}_ring{j}", r * (1.25 + 0.3 * j), 0.015, p, k.emission(f"orb_{name}_r{j}", c, 2.0),
                        rot=(90 + 20 * j, 15 * j, 0), seg=64, minor=6)
            orbs.append(t)
        k.light("POINT", p, color=c, energy=120, size=0.4)
    for o in orbs:
        o.visible_shadow = False
        k.tag(o, "orbs")
    # floating cosmic bokeh embers
    em = []
    for i, c in enumerate(((1.0, 0.4, 0.7), (0.3, 0.7, 1.0), (1.0, 0.75, 0.3))):
        em.append(k.motes((0, 2, 2.5), (4, 3, 3), n=40, r=(0.02, 0.06), color=c, strength=2.5, seed=10 + i, name=f"embers{i}"))
    for o in em:
        k.tag(o, "embers")
    # pink glow up from the lotus, gold key from the Power orb, crimson rim from behind
    k.light("POINT", (0, -1.2, 0.6), color=(1.0, 0.35, 0.6), energy=150, size=0.6)
    k.light("SPOT", (0, -5, 3.5), color=(1.0, 0.82, 0.5), energy=1600, size=0.5, target=(0, 0, 1.4), spot=30, blend=0.6)
    k.light("SPOT", (0.5, 3.5, 2.5), color=(1.0, 0.1, 0.08), energy=350, size=0.5, target=(0, 0, 1.3), spot=40, blend=0.5)
    k.camera(cam, (0, 0, 2.15), lens=50)
    k.post(posterize=10, ink=0.7, kuwahara=4, bloom=0.5, bloom_threshold=1.2, vignette=0.4, saturation=1.2, contrast=10)
