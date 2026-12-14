"""REF-0294 rebuilt as Arjuna invoking an astra in ink-wash (9:16, monochrome sumi-e 3D): a low symmetric ground-skim
on a pale bone plain under an overcast alabaster sky. Arjuna, an ink-black silhouette with arms raised, stands dead
centre; above him a radial fan of hundreds of ink arrows (the Gandiva arrow rain) blooms like a peacock tail, black
calligraphy ribbons spiral around him, crisscrossing ink slash lines score the ground toward a far line of Kaurava
silhouettes, and on the horizon a distant snow peak is split clean down the middle. No other film's characters:
the beat (one warrior, radial weapon array, split peak) is retold as an astra invocation."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Ink astra: Arjuna's radial arrow fan on the bone-white plain"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Lone ink-black Arjuna silhouette dead centre, arms raised", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.01, where="center"),
    dict(item="Radial fan of hundreds of ink arrows overhead", src="middle_beats / vfx_elements", tags=["arrows"], min=0.03),
    dict(item="Crisscrossing ink slash lines scoring the ground", src="middle_beats / vfx_elements", tags=["slashes"], min=0.015),
    dict(item="Far army of silhouettes facing him", src="start_beats / shot_scale", tags=["army"], min=0.005),
    dict(item="Distant snow peak split down the middle", src="end_beats", tags=["peak"], min=0.02),
    dict(item="Low symmetric ground-skim wide", src="camera_angle", cam=dict(z_max=1.2, lens_max=35, pitch_min=-2)),
    dict(item="Overcast pale alabaster light silhouetting ink-black figures", src="lighting", visual=True),
    dict(item="Stark ink black, bone parchment white, slate grey, pale ice-blue snow shadow", src="palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: flat overcast alabaster light; Arjuna, the arrow fan, ribbons, slashes and army all read as hard ink "
       "silhouettes; no silver blade glints",
    7: "partial: ink black on bone-grey parchment with slate mist, true monochrome; the split peak is a faint grey cleft "
       "behind him rather than a crisp ice-blue snow peak, and there is no brush-stroke texture on the ink",
}


def build(k):
    import random
    from mathutils import Matrix, Vector
    import _agent5 as a5
    rnd = random.Random(294)
    k.render_setup(samples=16, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.64, 0.66), horizon=(0.9, 0.89, 0.86), ground=(0.6, 0.58, 0.55), strength=1.0)
    k.sun(20, 40, color=(0.95, 0.95, 1.0), strength=0.8, angle=20)
    cam = (0.0, -6.5, 1.0)
    ink = k.emission("ink", (0.008, 0.008, 0.01), 1.0)
    ink_grey = k.emission("ink_grey", (0.05, 0.055, 0.06), 1.0)

    # bone parchment plain with faint grey wash
    k.plane("plain", 900, 900, (0, 200, 0), k.mat_noise("parchment", (0.62, 0.6, 0.56), (0.8, 0.78, 0.73), scale=0.05, rough=1.0,
                                                         bump=0.05))

    # Arjuna: ink silhouette, arms raised summoning the astra
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="arms_raised", tag_name="arjuna", silhouette=ink)
    a5.no_hero_subsurf()

    # radial fan of ink arrows behind/above him (in the XZ plane, facing the camera)
    C = Vector((0, 1.2, 2.3))
    A = []
    for i in range(140):
        a = math.radians(rnd.uniform(-10, 190))
        r0 = rnd.uniform(0.9, 2.2)
        r1 = r0 + rnd.uniform(1.0, 2.6)
        d = Vector((math.cos(a), rnd.uniform(-0.05, 0.25), math.sin(a)))
        p0, p1 = C + d * r0, C + d * r1
        A.append(a5.beam(k, f"arrow{i}", p0, p1, 0.017, 0.008, ink, seg=5))
        A.append(a5.beam(k, f"arrowhead{i}", p1, p1 + d * 0.16, 0.035, 0.002, ink, seg=4))
    for o in A:
        o.visible_shadow = False
    arrows = k.join(A, "arrow_fan")
    k.tag(arrows, "arrows")

    # calligraphy ink ribbons spiralling around him
    R = [a5.arc_sheet(k, "ribbon0", (0, 0, 0), 1.3, 200, 520, 0.35, 0.03, ink, n=48, z0=0.2, rise=2.0),
         a5.arc_sheet(k, "ribbon1", (0, 0, 0), 1.8, 20, 300, 0.25, 0.02, ink_grey, n=40, z0=0.6, rise=1.4)]
    for o in R:
        k.tag(o, "ribbons")

    # crisscrossing slash lines on the ground, converging toward the army
    S = []
    for i in range(16):
        x0 = rnd.uniform(-4, 4)
        x1 = -x0 * rnd.uniform(2.0, 4.0) + rnd.uniform(-6, 6)
        y0, y1 = rnd.uniform(-6, -2), rnd.uniform(20, 55)
        w = rnd.uniform(0.3, 0.8)
        S.append(k.ribbon(f"slash{i}", [(x0, y0, 0.01), ((x0 + x1) / 2, (y0 + y1) / 2, 0.01), (x1, y1, 0.01)], [0.01, w, 0.02], ink))
    for o in S:
        o.visible_shadow = False
        k.tag(o, "slashes")

    # far army of silhouettes, a gap kept in the middle
    for side in (-1, 1):
        k.soldier_line(side * 4, side * 40, 55, 26, kind="krk_kaurava_soldier", m=ink, seed=3 + side, face=0, jitter=1.5,
                       tag_name="army")
        k.soldier_line(side * 6, side * 46, 62, 22, kind="krk_kaurava_soldier", m=ink_grey, seed=7 + side, face=0, jitter=1.5,
                       tag_name="army")

    # distant snow peak split down the middle: two halves with a clean gap
    snow = k.mat_noise("snow", (0.3, 0.36, 0.44), (0.74, 0.77, 0.8), scale=0.02, rough=0.9, bump=0.3)
    P = []
    for i, sx in enumerate((-1, 1)):
        m = k.sphere(f"peak{i}", 1.0, (0, 0, 0), snow, seg=48)
        m.data.transform(Matrix.Diagonal((60, 50, 120, 1)))
        # cut: drop verts on the inner side so each half has a flat cleft face
        for v in m.data.vertices:
            if v.co.x * sx < 0:
                v.co.x = 0.0
        m.location = (sx * 7, 600, -10)
        m.rotation_euler = (0, math.radians(sx * 4), 0)
        k.displace(m, 6.0, 30.0, seed=i)
        P.append(m)
    for o in P:
        k.tag(o, "peak")
    fm = a5.mist_card_mat("ink_mist", color=(0.85, 0.85, 0.83), alpha=0.5, strength=1.0, scale=0.06)
    for i, (y, z, w, hh) in enumerate(((120, 8, 500, 30), (300, 20, 900, 60))):
        p = k.plane(f"mist{i}", w, hh, (0, y, z), fm, rot=(90, 0, 0))
        p.visible_shadow = False
        k.tag(p, "mist")

    k.camera(cam, (0, 8, 1.7), lens=28)
    k.post(mist=(40, 700, (0.86, 0.86, 0.84), 0.35), vignette=0.25, contrast=14, saturation=0.15)
