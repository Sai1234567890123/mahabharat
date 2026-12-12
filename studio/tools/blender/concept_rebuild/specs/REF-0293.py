"""REF-0293 rebuilt as Gandhamadana's lost shrine (9:16, photoreal epic): a low heroic angle up at a colossal mossy
stone Hanuman statue with his gada, set in a jungle gorge, waterfalls pouring off the cliffs either side and over his
shoulders into a misty green pool. Arjuna, a tiny pilgrim seen from behind with joined palms, stands on the pool's edge
to give the scale. Golden sun-shafts cut down through humid canopy mist; the statue's eyes smoulder ember-orange.
No Hanuman rig exists: the statue is the kit dvarapala re-shaped with a monkey muzzle, ears and a curled tail."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Gandhamadana shrine: colossal mossy Hanuman with waterfalls"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Colossal mossy stone Hanuman statue with gada", src="middle_beats / blender_tasks", tags=["statue"], min=0.12),
    dict(item="Multi-tier waterfalls cascading off the cliffs and statue", src="middle_beats / vfx_elements", tags=["falls"], min=0.02),
    dict(item="Tiny pilgrim (Arjuna) at the pool edge for scale", src="mahabharata_application", tags=["arjuna"], min=0.0015),  # lowered: tiny by design, he is the scale cue
    dict(item="Mossy jungle gorge cliffs and trees framing the statue", src="atmosphere / art_style", tags=["jungle"], min=0.08),
    dict(item="Golden sun-shafts through canopy mist", src="lighting / vfx_elements", tags=["rays"], min=0.01),
    dict(item="Low heroic angle staring up at the colossus", src="camera_angle", cam=dict(z_max=3.0, pitch_min=12, lens_max=30)),
    dict(item="Diffused misty canopy light with intense golden shafts and ember-orange eyes", src="lighting", visual=True),
    dict(item="Moss green, granite grey, mist silver and warm temple gold", src="palette", visual=True),
]
VISUAL = {
    6: "partial: misty silver canopy light, golden shafts from upper left and two ember-orange eyes read; the shafts are hard "
       "fake cones and the near cliffs fall nearly black instead of soft diffused green",
    7: "partial: weathered grey-olive moss stone, mist silver and warm gold shafts; moss green is muted, and the glossy pool "
       "mirror (Arjuna stands at its very edge, reads as on the water) adds a dark band; falls are flat white strips",
}


def build(k):
    import random
    from mathutils import Matrix
    import _agent5 as a5
    rnd = random.Random(293)
    k.render_setup(samples=16, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.32, 0.4, 0.42), horizon=(0.75, 0.78, 0.74), ground=(0.1, 0.12, 0.08), strength=0.7)
    k.sun(-35, 38, color=(1.0, 0.78, 0.45), strength=3.5, angle=3)
    cam = (0.0, -7.0, 1.5)

    moss = k.mat_noise("moss_stone", (0.06, 0.1, 0.035), (0.3, 0.31, 0.28), scale=1.4, rough=0.9, bump=0.7)
    S = [k.guardian_statue((0, 30, 0), h=34, m=moss, face=0, weapon="gada", name="hanuman")]
    s = 34 / 30.0
    hx, hy, hz = 0, 30 - 0.2 * s, 24.0 * s
    S.append(k.sphere("muzzle", 0.8 * s, (hx, hy - 1.45 * s, hz - 0.85 * s), moss, seg=20, scale=(1.05, 0.8, 0.7)))
    for sx in (-1, 1):
        S.append(k.sphere(f"ear{sx}", 0.5 * s, (hx + sx * 1.95 * s, hy + 0.2 * s, hz - 0.2 * s), moss, seg=12, scale=(0.45, 0.35, 0.8)))
    # curled tail rising behind his right side
    pts = []
    for i in range(24):
        t = i / 23
        a = t * math.pi * 1.6
        pts.append((-3.5 * s - 3.0 * s * math.sin(a * 0.6), 30 + 1.5 * s, (3 + 26 * t) * s + 2.5 * s * math.sin(a)))
    tail = k.ribbon("tail", pts, [s * (1.1 - 0.6 * i / 23) for i in range(24)], moss, up=(0, 1, 0))
    S.append(tail)
    for o in S:
        k.tag(o, "statue")
    em = k.emission("ember_eye", (1.0, 0.35, 0.05), 12.0)
    for sx in (-1, 1):
        k.tag(k.sphere(f"eye{sx}", 0.28 * s, (hx + sx * 0.65 * s, hy - 1.65 * s, hz + 0.35 * s), em, seg=10), "eyes")

    # gorge cliffs either side: scale baked into dense spheres, then displaced
    rock = k.mat_noise("cliff", (0.05, 0.08, 0.03), (0.22, 0.23, 0.2), scale=0.6, rough=0.9, bump=0.9)
    J = []
    for i, (x, y, h, r) in enumerate(((-26, 30, 60, 13), (27, 32, 62, 13), (-19, 8, 26, 7), (20, 10, 30, 7), (0, 70, 70, 30))):
        c = k.sphere(f"cliff{i}", 1.0, (0, 0, 0), rock, seg=48)
        c.data.transform(Matrix.Diagonal((r, r, h * 0.6, 1)))
        c.location = (x, y, h * 0.2)
        k.displace(c, 3.5, 2.5, seed=i)
        J.append(c)
    bark = k.mat("bark", (0.07, 0.06, 0.04), 0.9)
    leaf = k.mat_noise("canopy", (0.02, 0.06, 0.015), (0.07, 0.14, 0.03), scale=2, rough=0.9)
    for i, (x, y, z, hh) in enumerate(((-12, 2, 0, 14), (12, 4, 0, 13), (-17, 18, 14, 10), (18, 20, 16, 10))):
        t = k.tree((x, y, z), h=hh, trunk_r=0.6, canopy_r=6, bark=bark, leaf=leaf, seed=i, roots=12, name=f"tree{i}")
        J.append(t[0] if isinstance(t, tuple) else t)
    fern = k.mat("fern", (0.04, 0.12, 0.03), 0.8)
    for i in range(10):
        x = rnd.choice((-1, 1)) * rnd.uniform(3.5, 9)
        J.append(k.fern_card((x, rnd.uniform(-8, 4), 0), size=rnd.uniform(1.6, 2.8), m=fern, rot=(0, 0, rnd.uniform(0, 360)), seed=i,
                             name=f"fern{i}"))
    for sx in (-1, 1):
        J += a5.rocks(k, (sx * 6.5, 1.0, 0), (3.0, 2.5), 5, r=(0.5, 1.3), m=rock, seed=4 + sx, name=f"edge_rock{sx}")
    for o in J:
        k.tag(o, "jungle")

    # ground and pool
    k.ground(size=200, c1=(0.04, 0.06, 0.03), c2=(0.12, 0.13, 0.1), scale=0.4, loc=(0, 0, -0.02))
    k.plane("pool", 34, 36, (0, 16, 0.02), k.mat("pool_water", (0.02, 0.07, 0.06), 0.08, spec=0.6))

    # waterfalls: off both cliffs (two tiers each) and over the statue's shoulders
    wm = k.emission("water_fall", (0.78, 0.86, 0.88), 0.75)
    F = []
    for i, (x, y, z0, z1, w) in enumerate(((-16, 28, 44, 20, 1.6), (-15, 26, 19, 0, 2.2), (17, 29, 48, 22, 1.8), (16, 27, 21, 0, 2.4),
                                           (-4.6 * s, 29.0, 21 * s, 0, 0.9), (4.6 * s, 29.0, 21 * s, 0, 0.9))):
        F.append(k.ribbon(f"fall{i}", [(x, y, z0), (x * 1.02, y - 0.6, (z0 + z1) / 2), (x * 1.04, y - 1.4, z1)], [w * 0.8, w, w * 1.2], wm,
                          up=(0, 1, 0)))
    for o in F:
        o.visible_shadow = False
        k.tag(o, "falls")
    mm = a5.mist_card_mat("spray_m", color=(0.85, 0.9, 0.9), alpha=0.5, strength=0.9, scale=0.1)
    for i, (x, y, w, h) in enumerate(((-13, 22, 14, 7), (14, 23, 14, 7), (0, 26, 26, 6), (0, 12, 40, 4))):
        p = k.plane(f"spray{i}", w, h, (x, y, h * 0.35), mm, rot=(90, 0, 0))
        p.visible_shadow = False
        k.tag(p, "mist")

    # Arjuna: tiny pilgrim from behind, palms joined, on the pool edge
    h = k.hero("arjuna", (1.0, 5.0, 0), face=180, pose_name="mudra", tag_name="arjuna")
    a5.no_hero_subsurf()

    # golden shafts down through the canopy gap
    for o in k.light_rays((-22, 46, 75), (2, 22, 0), n=7, length=75, spread=6, width=(0.3, 1.4), color=(1.0, 0.8, 0.45),
                          strength=0.3, seed=3, name="rays"):
        k.tag(o, "rays")
    k.motes((0, 20, 8), (14, 10, 8), n=160, r=(0.02, 0.05), color=(1.0, 0.85, 0.6), strength=2.0, seed=2, name="silt")

    k.camera(cam, (0, 30, 17), lens=22)
    k.post(mist=(25, 90, (0.7, 0.75, 0.7), 0.35), bloom=0.3, vignette=0.3, contrast=8, saturation=1.1)
