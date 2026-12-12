"""REF-0345 (reel, end beats): Krishna's flute on the Yamuna. Youthful blue-skinned Krishna (our rig, hue-tinted
blue, saffron scarf added from primitives) stands on a carved stone disc platform in a glowing turquoise river and
plays the bansuri; peacock-hued resonance ripples spread across the water, bioluminescent bokeh motes drift, and an
indigo canyon with violet foliage and a distant waterfall closes the frame. Warm golden rim from a low sun behind
him, cool indigo bounce from the water. Painterly stylised 3D. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Yamuna Dusk: Krishna's Bansuri"
TARGET_CELL = None
# flute min lowered to 0.0005: a 0.5 m bamboo flute is a thin sliver in a medium-wide 9:16 frame
CHECKLIST = [
    dict(item="Blue-skinned youthful Krishna playing the flute", src="end_beats / art_style", tags=["krishna"],
         min=0.05, where="center"),
    dict(item="Bansuri flute at his lips", src="end_beats", tags=["flute"], min=0.0005),
    dict(item="Carved stone disc platform in the river", src="end_beats", tags=["platform"], min=0.025),
    dict(item="Glowing peacock-hued resonance ripples on the water", src="end_beats / vfx_elements",
         tags=["ripples"], min=0.01),
    dict(item="Indigo canyon and violet forest behind, turquoise river", src="palette / start_beats",
         tags=["canyon"], min=0.1),
    dict(item="Floating bioluminescent bokeh motes", src="atmosphere / vfx_elements", tags=["motes"], min=0.002),
    dict(item="Cool indigo/turquoise water bounce with warm golden rim on blue skin and saffron", src="lighting",
         visual=True),
    dict(item="Sapphire/indigo, luminous turquoise, golden amber, saffron, iridescent violet", src="palette",
         visual=True),
]
VISUAL = {
    6: "partial: cool indigo key and turquoise water glow on blue skin read; the warm gold rim is weak and the saffron scarf is a thin strip",
    7: "partial: sapphire/indigo, luminous turquoise and peacock ripples, amber sky corner; the whole costume took the blue hue (rig texture shift), canyon reads as dark masses",
}


def build(k):
    import bpy
    from mathutils import Vector
    import moves
    import _agent3 as A3
    import _agent4 as D4
    rnd = random.Random(345)
    k.render_setup(samples=20, style="3d", exposure=0.6)
    k.world_sky(zenith=(0.05, 0.06, 0.25), horizon=(0.95, 0.6, 0.3), ground=(0.02, 0.05, 0.12), strength=1.0,
                sun_dir=(-0.2, 1.0, 0.12), sun_color=(1.0, 0.7, 0.35), sun_glow=0.7, glow_size=0.012)
    k.sun(azimuth=170, elevation=12, color=(1.0, 0.72, 0.4), strength=4.0)
    # river: rough turquoise-indigo water with bump (no displacement facets)
    water = k.mat("river", (0.0, 0.35, 0.45), 0.35, emit=(0.0, 0.4, 0.45), emit_strength=0.35)
    k.tag(k.plane("river", 300, 300, (0, 0, 0), water), "river")
    # carved stone disc platform with ring carvings
    stone = k.mat_noise("disc_stone", (0.3, 0.3, 0.36), (0.45, 0.44, 0.5), scale=3.0, bump=0.6)
    carve = k.mat("carve", (0.18, 0.18, 0.24), 0.8)
    P = [k.cyl("disc", 1.6, 0.4, (0, 0, -0.05), stone, seg=64),
         k.torus("disc_rim", 1.6, 0.06, (0, 0, 0.35), stone, seg=96, minor=8)]
    for r in (0.55, 1.0, 1.35):
        P.append(k.torus(f"carve{r}", r, 0.025, (0, 0, 0.35), carve, seg=96, minor=6))
    for i in range(16):
        a = 2 * math.pi * i / 16
        P.append(k.box(f"spoke{i}", (0.4, 0.04, 0.02), (math.cos(a) * 0.78, math.sin(a) * 0.78, 0.355), carve,
                       rot=(0, 0, math.degrees(a))))
    for o in P:
        k.tag(o, "platform")
    # Krishna: rig hue-tinted blue, arms raised to a flute held out to his right
    face = -20.0
    h = k.hero("krishna", (0, 0.1, 0.35), face=face, pose_name="stand", tag_name="krishna")
    moves.arm(h, "L", (0.25, -0.55, -0.55), (-0.55, -0.6, 0.55), (-0.9, -0.2, 0.1))
    moves.arm(h, "R", (0.55, -0.35, -0.5), (0.25, -0.6, 0.75), (0.6, -0.4, 0.2))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A3.tint_hero(h, (0.12, 0.28, 0.9), fac=0.55)
    hl = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    hr = (h.rig.matrix_world @ h.pb["hand_fk.R"].matrix).translation
    hd = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    d = (hr - hl).normalized()
    bamboo = k.mat("bamboo", (0.75, 0.55, 0.22), 0.4)
    mid = (hl + hr) / 2
    fl = D4.tube(k, [tuple(mid - d * 0.3), tuple(mid + d * 0.3)], 0.014, 0.013, bamboo, name="flute")
    k.tag(fl, "flute")
    # saffron scarf trailing from his shoulders on the breeze
    saffron = k.mat("saffron", (1.0, 0.42, 0.04), 0.6)
    sh = hd - Vector((0, 0, 0.3))
    pts = [tuple(sh + Vector((0.18, 0.05, 0))), tuple(sh + Vector((0.4, 0.3, -0.15))),
           tuple(sh + Vector((0.7, 0.55, -0.1))), tuple(sh + Vector((1.0, 0.8, -0.25)))]
    sc = k.ribbon("scarf", pts, [0.12, 0.16, 0.14, 0.05], saffron, up=(0, 0, 1))
    k.tag(sc, "krishna")
    # peacock-hued resonance ripples: thin emissive rings on the water
    R = []
    cols = [(0.0, 0.9, 0.8), (0.1, 0.5, 1.0), (0.2, 0.9, 0.3), (1.0, 0.75, 0.2), (0.6, 0.3, 1.0)]
    for i, r in enumerate((2.1, 2.7, 3.4, 4.2, 5.1, 6.1)):
        R.append(k.torus(f"ripple{i}", r, 0.03 + 0.008 * i, (0, 0, 0.02),
                         k.emission(f"ripple_m{i}", cols[i % len(cols)], 2.0), seg=128, minor=6))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "ripples")
    # indigo canyon walls with violet foliage, distant waterfall
    indigo = k.mat_noise("canyon_rock", (0.06, 0.06, 0.18), (0.14, 0.12, 0.3), scale=0.2, bump=0.6)
    violet = k.mat_noise("violet_leaf", (0.25, 0.06, 0.4), (0.45, 0.15, 0.6), scale=1.5)
    bark = k.mat("bark", (0.08, 0.05, 0.1), 0.9)
    C = [A3.crag(k, (-16, 40, 0), (12, 22, 26), indigo, seed=1, strength=0.12, size=0.35, name="cliffL"),
         A3.crag(k, (18, 46, 0), (14, 24, 30), indigo, seed=2, strength=0.12, size=0.35, name="cliffR"),
         A3.crag(k, (2, 90, 0), (40, 15, 18), indigo, seed=3, strength=0.1, size=0.35, name="cliffB")]
    for i, (x, y, z) in enumerate([(-11, 30, 10), (-14, 36, 16), (13, 34, 13), (16, 42, 20), (-9, 34, 0), (10, 36, 0)]):
        t = k.tree((x, y, z), h=8, trunk_r=0.5, canopy_r=4.5, bark=bark, leaf=violet, seed=i)
        C.append(t[0])
    for o in C:
        k.tag(o, "canyon")
    wf = A3.waterfall(k, (5, 78, 15), 0, 3.0, k.emission("falls_m", (0.6, 0.9, 1.0), 1.3), n=6, seed=1)
    k.tag(wf, "canyon")
    mo = k.motes((0, 3, 2.5), (5, 4, 2.2), n=120, r=(0.015, 0.045), color=(0.7, 1.0, 0.95), strength=3.0, seed=2)
    k.tag(mo, "motes")
    k.light("AREA", (1.6, -4.8, 2.4), (0.45, 0.55, 1.0), 450, 2, target=(0, 0, 1.3))
    k.light("SPOT", (-1.5, 5.0, 2.6), (1.0, 0.65, 0.3), 1600, 0.3, target=(0, 0.1, 1.6), spot=25)
    k.camera((1.1, -3.7, 1.45), (0, 0.2, 1.35), lens=42)
    k.post(bloom=0.35, kuwahara=3, vignette=0.25, contrast=8, saturation=1.1)
