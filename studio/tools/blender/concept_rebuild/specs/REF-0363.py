"""REF-0363 as a Mahabharata frame (9:16): the gurukul at dawn-gold. In a sandstone temple courtyard flanked by carved
Dravidian colonnades, young students in off-white dhotis drill with long bamboo staves in rows; young Arjuna leads
the front row in a braced stance. A weathered gopuram closes the symmetrical one-point view. Warm dusty golden
sunlight rakes across from behind-left, dust motes hang in the air; sepia sandstone and dusty ochre grade."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gurukul staff drill in the temple courtyard"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Rows of youths drilling with long wooden staves", src="end_beats / blender_tasks", tags=["youths"], min=0.03),
    dict(item="Arjuna leading the drill in the front row", src="mahabharata_application", tags=["arjuna"], min=0.03),
    dict(item="Carved Dravidian pillar colonnades flanking the courtyard", src="middle_beats / blender_tasks", tags=["colonnade"], min=0.08),
    dict(item="Weathered gopuram closing the view", src="start_beats", tags=["gopuram"], min=0.04, where="upper_half"),
    dict(item="Dusty sandstone courtyard floor", src="palette / atmosphere", tags=["courtyard"], min=0.08, where="bottom"),
    dict(item="Symmetrical one-point eye-level framing", src="camera_angle", cam=dict(z_max=2.5, lens_min=28)),
    dict(item="Sepia sandstone, dusty ochre, dark bronze skin, off-white dhotis, muted olive foliage", src="palette", visual=True),
    dict(item="Warm dusty golden-brown sunlight with hanging dust motes", src="lighting / vfx_elements", visual=True),
]
VISUAL = {6: "partial: sepia sandstone gopuram and colonnades, dusty ochre floor, bronze skin and off-white dhotis read; no olive foliage is visible (trees hidden behind the roofs) and Arjuna's purple/green costume is off-palette",
          7: "partial: warm low golden sun with long shadows and floating motes, but the sky is a flat beige haze, the gopuram top is cropped, the students are blocky primitives and Arjuna's staff floats across his body rather than in his hands"}


def student(k, loc, skin, dhoti, staff_m, face=0.0, h=1.6, phase=0.0, name="student"):
    """young student from primitives in a wide drill stance, staff held diagonally across the body"""
    import math
    from mathutils import Vector
    s = h / 1.6
    P = []

    def seg(a, b, r, m, nm):
        a, b = Vector(a) * s, Vector(b) * s
        c = k.cyl(nm, r * s, (b - a).length, (0, 0, 0), m, seg=8, r2=r * 0.85 * s)
        c.location = a
        c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        P.append(c)
    seg((-0.12, 0, 0.82), (-0.32, 0, 0.0), 0.07, skin, name + "_l1")
    seg((0.12, 0, 0.82), (0.32, 0, 0.0), 0.07, skin, name + "_l2")
    P.append(k.cyl(name + "_dhoti", 0.24 * s, 0.42 * s, (0, 0, 0.45 * s), dhoti, seg=10, r2=0.17 * s))
    seg((0, 0, 0.85), (0, 0, 1.32), 0.16, skin, name + "_torso")
    P.append(k.sphere(name + "_head", 0.1 * s, (0, 0, 1.45 * s), skin, seg=10))
    P.append(k.sphere(name + "_hair", 0.07 * s, (0, 0.04, 1.55 * s), k.mat("hair_black", (0.02, 0.015, 0.01), 0.8), seg=8))
    up = 0.25 * math.sin(phase)
    hl, hr = (-0.3, -0.25, 1.05 + up), (0.3, -0.25, 1.25 - up)
    seg((-0.17, 0, 1.28), hl, 0.045, skin, name + "_a1")
    seg((0.17, 0, 1.28), hr, 0.045, skin, name + "_a2")
    a, b = Vector(hl) * s, Vector(hr) * s
    d = (b - a).normalized()
    st = k.cyl(name + "_staff", 0.022 * s, 2.0 * s, (0, 0, 0), staff_m, seg=6)
    st.location = a - d * 0.75 * s
    st.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    P.append(st)
    o = k.join(P, name)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(face))
    return o


def build(k):
    import random
    import _agent1 as A
    rnd = random.Random(363)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.5, 0.42, 0.3), horizon=(0.95, 0.7, 0.42), ground=(0.3, 0.22, 0.13), strength=1.2)
    k.sun(azimuth=35, elevation=22, color=(1.0, 0.72, 0.42), strength=4.0)

    sand = A.streaked_stone(k, "sandstone", (0.42, 0.29, 0.16), (0.58, 0.42, 0.24), streak=(0.14, 0.1, 0.06),
                            scale=0.4, stretch=0.05, amount=0.45)
    dark = k.mat("stone_dark", (0.08, 0.055, 0.035), 0.9)
    floor = k.mat_noise("courtyard_dust", (0.36, 0.26, 0.15), (0.5, 0.38, 0.22), scale=1.2, rough=0.95, bump=0.3)
    k.tag(k.box("floor", (30, 90, 0.2), (0, 30, -0.1), floor), "courtyard")
    k.ground(c1=(0.3, 0.22, 0.12), c2=(0.4, 0.3, 0.17), loc=(0, 0, -0.25))
    # colonnades: two rows of carved pillars each side under a flat stone roof
    for sx in (-1, 1):
        for x in (6.0, 9.0):
            for i in range(10):
                p = k.pillar((sx * x, i * 4.0, 0), h=6.0, r=0.42, m=sand, bands=6, name=f"col{sx}_{x}_{i}")
                k.tag(p, "colonnade")
        k.tag(k.box(f"roof{sx}", (4.6, 40, 0.8), (sx * 7.5, 18, 6.4), sand), "colonnade")
        k.tag(k.box(f"parapet{sx}", (4.6, 40, 0.5), (sx * 7.5, 18, 7.05), dark), "colonnade")
        k.tag(k.box(f"backwall{sx}", (0.5, 40, 6.0), (sx * 10.2, 18, 3.0), sand), "colonnade")
    # gopuram at the far end
    k.tag(A.gopuram(k, (0, 46, 0), w=16, d=9, h=36, m=sand, m_dark=dark, name="gopuram", seed=3), "gopuram")
    k.tag(k.box("prakara", (40, 1.5, 7), (0, 44, 3.5), sand), "gopuram")
    # olive trees peeking over the colonnade roofs
    leaf = k.mat_noise("olive_leaf", (0.16, 0.18, 0.06), (0.26, 0.28, 0.1), scale=3, rough=0.9)
    for sx in (-1, 1):
        for j in range(3):
            k.sphere(f"tree{sx}{j}", rnd.uniform(3, 4.5), (sx * rnd.uniform(12, 16), rnd.uniform(8, 34), 8.0), leaf, seg=14)
    # students in rows, Arjuna (rigged) front centre
    skin = k.mat("bronze_skin", (0.2, 0.1, 0.05), 0.55)
    dhoti = k.mat("dhoti", (0.78, 0.74, 0.64), 0.85)
    staff = k.mat("bamboo_staff", (0.5, 0.36, 0.16), 0.6)
    rows = [(5.0, (-3.0, -1.4, 1.4, 3.0)), (8.5, (-3.2, -1.6, 0.0, 1.6, 3.2)), (12.0, (-3.2, -1.6, 0.0, 1.6, 3.2)),
            (15.5, (-3.0, -1.0, 1.0, 3.0))]
    n = 0
    for y, xs in rows:
        for x in xs:
            k.tag(student(k, (x, y, 0), skin, dhoti, staff, face=rnd.uniform(-8, 8), h=rnd.uniform(1.5, 1.7),
                          phase=0.9 + rnd.uniform(-0.15, 0.15), name=f"stu{n}"), "youths")
            n += 1
    h = k.hero("arjuna", (0.0, 4.0, 0), face=0, pose_name="braced", tag_name="arjuna")
    k.cyl("arjuna_staff", 0.025, 2.1, (-0.9, 3.8, 0.35), staff, seg=6, rot=(0, 62, 0))
    k.motes((0, 8, 2.5), (6, 8, 2.5), n=500, r=(0.006, 0.018), color=(1.0, 0.82, 0.55), strength=1.2, seed=5, name="dust")
    k.camera((0.0, -0.6, 1.5), (0.0, 30, 4.6), lens=32)
    k.post(mist=(10, 70, (0.85, 0.66, 0.44), 0.45), bloom=0.3, vignette=0.3, saturation=0.9, contrast=8,
           tint=(1.0, 0.85, 0.62, 0.15), grain=0.02)
