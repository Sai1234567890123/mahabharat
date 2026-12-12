"""REF-0178 (reel: timelapse of a vibrant Indian acrylic wall mural, Radha-Krishna with cows in a sunlit forest, ending
on a room view with framed wooden shutters) as a Mahabharata frame: a finished Vrindavan fresco on a Hastinapura palace
gallery wall. Violet-blue Krishna plays the flute beside Radha in magenta and turquoise, garlanded cows and a calf
graze under emerald trees and marigold sunbeams, lotus and wildflowers at the foot; the painter's ladder still leans on
the wall and carved wooden shutters frame the room on the left. Krishna is the one rig, pressed flat into a low relief
and tinted violet-blue; Radha, the cows and the foliage are flat painted primitives. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vrindavan fresco on a Hastinapura gallery wall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Soft violet-blue Krishna playing the flute in the mural", src="art_style / end_beats", tags=["krishna"],
         min=0.03),
    dict(item="Radha in magenta and turquoise drapery beside him", src="start_beats / palette", tags=["radha"],
         min=0.01),
    dict(item="Garlanded cows and a calf", src="middle_beats / end_beats", tags=["cows"], min=0.02),
    dict(item="Lush emerald foliage, wildflowers and lotus", src="middle_beats / palette", tags=["foliage"], min=0.06),
    dict(item="Painted golden forest sunbeams inside the artwork", src="lighting / art_style", tags=["sunbeams"],
         min=0.01),
    dict(item="Room reveal: framed wooden shutters and the painter's ladder", src="end_beats / start_beats",
         tags=["shutters", "ladder"], min=0.008),
    dict(item="Bright diffuse gallery daylight on the wall, warm joyful mood", src="lighting / atmosphere",
         visual=True),
    dict(item="Turquoise, magenta, emerald, marigold, violet-blue on warm cream, painterly brushwork",
         src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: bright even daylight on a cream gallery wall, warm wood floor and shutters, joyful open mood",
    7: "partial: turquoise sky/river, magenta Radha, emerald canopies, marigold beams and border, violet-blue Krishna on cream; kuwahara reads as soft paint but Krishna is a tinted 3D rig in low relief, not brushwork",
}


def paint(k, name, c, emit=0.1, rough=0.9):
    """matte acrylic paint: diffuse with a touch of self-light so the colours stay saturated"""
    return k.mat(name, c, rough=rough, emit=c, emit_strength=emit, spec=0.1)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent3 as A3
    import _agent5 as A5
    rnd = random.Random(178)
    k.render_setup(samples=20, style="painterly", exposure=-0.6)
    k.world_sky(zenith=(0.85, 0.82, 0.76), horizon=(0.9, 0.86, 0.78), ground=(0.5, 0.42, 0.34), strength=0.4)
    cam = Vector((0.3, -5.7, 1.9))

    # ---------------------------------------------------------------- gallery room
    cream = k.mat("cream_wall", (0.86, 0.8, 0.68), rough=0.95, spec=0.1)
    floor_m = k.mat_noise("floor", (0.42, 0.26, 0.14), (0.3, 0.17, 0.09), scale=3.0, rough=0.6, bump=0.1)
    k.box("back_wall", (9, 0.3, 7), (0, 0.15, 3.5), cream)
    k.box("left_wall", (0.3, 8, 7), (-3.6, -3.8, 3.5), cream)
    k.box("floor", (9, 9, 0.2), (0, -4, -0.1), floor_m)
    k.box("ceiling", (9, 9, 0.2), (0, -4, 6.6), cream)
    # mural ground: warm cream gesso panel with a marigold painted border
    k.box("mural_gesso", (3.9, 0.02, 4.9), (0.3, -0.01, 3.05), paint(k, "gesso", (0.92, 0.86, 0.7), 0.15))
    bord = paint(k, "border", (0.95, 0.55, 0.05), 0.3)
    for nm, sz, lc in (("b_top", (4.1, 0.03, 0.12), (0.3, -0.03, 5.5)), ("b_bot", (4.1, 0.03, 0.12), (0.3, -0.03, 0.6)),
                       ("b_l", (0.12, 0.03, 5.0), (-1.75, -0.03, 3.05)), ("b_r", (0.12, 0.03, 5.0), (2.35, -0.03, 3.05))):
        k.box(nm, sz, lc, bord)

    # ---------------------------------------------------------------- painted forest (flat shapes on the wall)
    sky_p = paint(k, "sky_p", (0.25, 0.75, 0.78), 0.3)        # turquoise painted sky
    k.box("m_sky", (3.8, 0.01, 2.0), (0.3, -0.03, 4.4), sky_p)
    F = []
    greens = [paint(k, f"green{i}", c, 0.25) for i, c in enumerate(((0.01, 0.3, 0.1), (0.02, 0.42, 0.14),
                                                                   (0.05, 0.35, 0.06), (0.0, 0.22, 0.12)))]
    for i in range(26):                                     # tree canopies along the top
        x = rnd.uniform(-1.6, 2.2)
        z = rnd.uniform(4.0, 5.3)
        r = rnd.uniform(0.35, 0.7)
        F.append(k.sphere(f"canopy{i}", r, (x, -0.05 - i * 0.002, z), greens[i % 4], seg=16, scale=(1.2, 0.04, 0.8)))
    trunk = paint(k, "trunk_p", (0.35, 0.18, 0.08), 0.2)
    for i, x in enumerate((-1.3, 1.95)):
        F.append(k.box(f"trunk{i}", (0.22, 0.02, 2.8), (x, -0.06, 2.6), trunk))
    k.box("m_meadow", (3.8, 0.01, 2.3), (0.3, -0.03, 1.85), paint(k, "meadow", (0.15, 0.55, 0.15), 0.25))
    k.box("m_river", (3.8, 0.012, 0.55), (0.3, -0.04, 1.0), paint(k, "river", (0.1, 0.65, 0.75), 0.3))
    flowers = [paint(k, f"fl{i}", c, 0.4) for i, c in enumerate(((0.9, 0.08, 0.5), (0.98, 0.6, 0.05), (1, 0.9, 0.85),
                                                                 (0.75, 0.2, 0.85)))]
    for i in range(70):                                     # wildflowers along the meadow foot
        x = rnd.uniform(-1.6, 2.2)
        z = rnd.uniform(0.7, 1.6)
        F.append(k.sphere(f"flower{i}", rnd.uniform(0.04, 0.08), (x, -0.07, z), flowers[i % 4], seg=8,
                          scale=(1, 0.3, 1)))
    lotus = paint(k, "lotus", (0.98, 0.45, 0.65), 0.4)
    pad = paint(k, "pad", (0.05, 0.45, 0.25), 0.25)
    for i, x in enumerate((-1.2, -0.5, 0.9, 1.7)):          # lotus in the river
        F.append(k.sphere(f"pad{i}", 0.16, (x, -0.06, 0.92), pad, seg=12, scale=(1.4, 0.2, 0.45)))
        F.append(k.cyl(f"lotus{i}", 0.1, 0.18, (x, -0.075, 0.95), lotus, seg=8, r2=0.02))
    for i in range(10):                                     # leafy fronds at the sides
        x = -1.55 if i % 2 else 2.15
        z = 1.3 + i * 0.25
        F.append(k.sphere(f"frond{i}", 0.3, (x, -0.07, z), greens[(i + 1) % 4], seg=10, scale=(0.5, 0.04, 1.2)))
    for o in F:
        k.tag(o, "foliage")
    for nm in ("m_meadow", "m_river"):
        k.tag(bpy.data.objects[nm], "foliage")
    # painted marigold sunbeams slanting through the canopy
    beam_m = k.emission("beam_p", (1.0, 0.62, 0.1), 1.0, alpha=0.7)
    for i, x in enumerate((-0.9, 0.0, 0.9, 1.7)):
        b = k.box(f"sunbeam{i}", (0.16 + 0.04 * i, 0.005, 3.4), (x, -0.085, 3.0), beam_m, rot=(0, 18, 0))
        b.visible_shadow = False
        k.tag(b, "sunbeams")

    # ---------------------------------------------------------------- painted cows (flat primitives) with garlands
    cow_w = paint(k, "cow_w", (0.96, 0.93, 0.86), 0.2)
    cow_s = paint(k, "cow_s", (0.55, 0.32, 0.15), 0.2)
    garland = paint(k, "garland", (1.0, 0.5, 0.02), 0.4)
    horn = paint(k, "horn", (0.3, 0.2, 0.12), 0.2)
    C = []
    for i, (x, z, s, d) in enumerate(((1.55, 1.55, 1.0, -1), (-1.05, 1.45, 0.9, 1), (0.85, 1.25, 0.6, -1))):
        y = -0.1
        C.append(k.sphere(f"cow{i}_body", 0.42 * s, (x, y, z + 0.4 * s), cow_w, seg=16, scale=(1.5, 0.15, 0.8)))
        C.append(k.sphere(f"cow{i}_spot", 0.15 * s, (x + 0.15 * s, y - 0.02, z + 0.45 * s), cow_s, seg=10,
                          scale=(1.3, 0.2, 0.9)))
        C.append(k.sphere(f"cow{i}_head", 0.17 * s, (x + d * 0.68 * s, y, z + 0.6 * s), cow_w, seg=12,
                          scale=(1.3, 0.2, 0.9)))
        C.append(k.torus(f"cow{i}_garland", 0.14 * s, 0.03 * s, (x + d * 0.5 * s, y - 0.03, z + 0.45 * s), garland,
                         rot=(90, 0, 0), seg=24, minor=6))
        for sx in (-1, 1):
            C.append(k.cyl(f"cow{i}_horn{sx}", 0.02 * s, 0.14 * s, (x + d * 0.7 * s + sx * 0.06 * s, y, z + 0.72 * s),
                           horn, seg=6, r2=0.0, rot=(0, sx * 25, 0)))
        for j, lx in enumerate((-0.35, -0.2, 0.2, 0.35)):
            C.append(k.box(f"cow{i}_leg{j}", (0.06 * s, 0.02, 0.4 * s), (x + lx * s, y, z + 0.05 * s), cow_w))
    for o in C:
        k.tag(o, "cows")

    # ---------------------------------------------------------------- Radha (flat painted figure)
    mag = paint(k, "radha_mag", (0.9, 0.05, 0.45), 0.35)
    turq = paint(k, "radha_turq", (0.05, 0.7, 0.72), 0.35)
    skin = paint(k, "radha_skin", (0.95, 0.72, 0.55), 0.25)
    gold = k.mat("radha_gold", (1.0, 0.7, 0.2), rough=0.3, metal=0.8, emit=(1.0, 0.65, 0.15), emit_strength=0.3)
    rx, rz, ry = 0.95, 1.5, -0.12
    R = [k.cyl("radha_skirt", 0.48, 1.35, (rx, ry, rz), mag, seg=24, r2=0.17),
         k.cyl("radha_dupatta", 0.24, 0.6, (rx - 0.08, ry - 0.05, rz + 1.05), turq, seg=16, r2=0.15, rot=(0, -12, 0)),
         k.sphere("radha_head", 0.15, (rx, ry, rz + 1.82), skin, seg=16, scale=(0.85, 0.5, 1.05)),
         k.sphere("radha_hair", 0.17, (rx + 0.04, ry + 0.03, rz + 1.86), paint(k, "hair", (0.03, 0.02, 0.03), 0.05), seg=16,
                  scale=(0.9, 0.5, 1.1)),
         k.torus("radha_necklace", 0.12, 0.018, (rx, ry - 0.06, rz + 1.55), gold, rot=(90, 0, 0), seg=24, minor=6)]
    for sx in (-1, 1):
        R.append(k.cyl(f"radha_arm{sx}", 0.05, 0.6, (rx + sx * 0.2, ry - 0.03, rz + 1.55), skin, seg=8,
                       rot=(0, sx * -160, 0)))
    for o in R:
        o.scale.y *= 0.3
        k.tag(o, "radha")

    # ---------------------------------------------------------------- Krishna: the one rig, low relief, violet-blue
    h = k.hero("krishna", (-0.35, -0.2, 1.1), face=0, pose_name="stand", scale=1.75, tag_name="krishna")
    A3.flute_pose(h)
    A5.tint_hero(h, (0.35, 0.4, 1.0), fac=0.85, blend="COLOR")
    fl = A3.flute(k, h, k.mat("flute_m", (0.7, 0.45, 0.12), rough=0.5), name="krishna_flute")
    if fl:
        k.tag(fl, "krishna")
    h.rig.scale.y *= 0.25
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    k.tag(k.torus("krishna_halo", 0.3, 0.03, (head.x, -0.1, head.z + 0.22), gold, rot=(90, 0, 0), seg=40, minor=6),
          "krishna")
    k.tag(k.sphere("krishna_peacock", 0.07, (head.x + 0.08, head.y - 0.05, head.z + 0.3),
                   paint(k, "peacock", (0.05, 0.55, 0.5), 0.4), seg=10, scale=(0.5, 0.4, 1.4)), "krishna")

    # ---------------------------------------------------------------- room: wooden shutters + painter's ladder
    wood = k.mat_noise("shutter_wood", (0.32, 0.17, 0.07), (0.2, 0.1, 0.04), scale=8, rough=0.55, bump=0.2)
    dark = k.mat("shutter_gap", (0.06, 0.04, 0.03), rough=0.8)
    S = [k.box("shutter_frame", (0.85, 0.14, 3.0), (-2.25, -0.07, 2.7), wood)]
    for j in range(2):
        for i in range(3):
            S.append(k.box(f"shutter_panel{j}{i}", (0.34, 0.06, 0.82), (-2.42 + j * 0.36, -0.16, 1.7 + i * 0.95), wood))
    S.append(k.box("shutter_sill", (1.0, 0.25, 0.1), (-2.25, -0.15, 1.15), wood))
    for o in S:
        k.tag(o, "shutters")
    lad = k.mat("ladder_m", (0.55, 0.38, 0.2), rough=0.7)
    L = []
    for sx in (-1, 1):
        L.append(k.box(f"ladder_rail{sx}", (0.1, 0.1, 4.2), (2.68 + sx * 0.25, -0.55, 2.0), lad, rot=(-10, 0, 0)))
    for i in range(10):
        L.append(k.box(f"ladder_rung{i}", (0.5, 0.06, 0.06), (2.68, -0.88 + i * 0.075, 0.25 + i * 0.4), lad))
    for o in L:
        k.tag(o, "ladder")
    k.box("paint_pot", (0.3, 0.3, 0.25), (2.0, -0.7, 0.125), paint(k, "pot", (0.1, 0.65, 0.75), 0.2))

    # ---------------------------------------------------------------- bright diffuse gallery daylight
    k.light("AREA", (0.5, -5.5, 5.8), color=(1.0, 0.96, 0.9), energy=900, size=5.0, target=(0.3, 0, 2.8))
    k.light("AREA", (-2.2, -3.0, 4.0), color=(1.0, 0.92, 0.8), energy=250, size=2.0, target=(0.3, 0, 2.5))

    k.camera(tuple(cam), (0.3, 0, 2.75), lens=22)
    k.post(kuwahara=5, saturation=1.45, contrast=14, bloom=0.15, vignette=0.2)
