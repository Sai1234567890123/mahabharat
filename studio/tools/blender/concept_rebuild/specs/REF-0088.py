"""REF-0088 as a Mahabharata night duel (9:16): the reel's side-profile sprint clash restaged as Karna lunging with his
sword at Ghatotkacha on the night of the fourteenth day; the rakshasa's maya turns Kurukshetra into a magenta
valley under violet portal rings and whips obsidian-gold shadow tendrils across the frame. The strike lands as a
diagonal black-and-white ink impact frame. (Our rig; Ghatotkacha is a primitive rakshasa with a gold-rim shader.)"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna vs Ghatotkacha: obsidian-gold tendrils and ink impact"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in a snappy lunging sword strike, side profile", src="end_beats / animation_style", tags=["hero"], min=0.025),
    dict(item="Ghatotkacha, the giant shadow-rakshasa foe", src="mahabharata_application", tags=["foe"], min=0.05),
    dict(item="Sweeping black-and-gold energy tendrils", src="vfx_elements / middle_beats", tags=["tendrils"], min=0.02),
    dict(item="Swirling violet portal rings in the sky", src="vfx_elements / start_beats", tags=["portal"], min=0.008),
    dict(item="Magenta-crimson battlefield terrain under rose battle mist", src="palette / middle_beats", tags=["terrain"], min=0.12),
    dict(item="Low heroic camera with a Dutch tilt", src="camera_angle", cam=dict(z_max=1.6, pitch_min=3)),
    dict(item="Stark B&W ink-wash impact frame on the lethal strike", src="end_beats / vfx_elements", visual=True),
    dict(item="Magenta, obsidian black and electric gold palette with cool cyan highlights, comic cel look", src="palette / lighting / art_style", visual=True),
]
VISUAL = {
    6: "partial: a hard diagonal wipe turns the strike side into a stark B&W ink frame with a white slash arc, but that half is murky dark grey and Karna barely separates from the tendrils behind him",
    7: "partial: magenta ground and violet sky, obsidian rakshasa and tendrils with bright gold rims read strongly in a comic cel look; cyan highlights hardly show and the portal rings are faint",
}


def tube(k, name, pts, r0, r1, m):
    """beveled curve along pts with radius tapering r0 -> r1"""
    import bpy
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        t = i / (len(pts) - 1)
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = r0 + (r1 - r0) * t
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    o.visible_shadow = False
    return o


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2
    import _agent5 as a5
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.04, 0.32), horizon=(0.8, 0.12, 0.45), ground=(0.2, 0.02, 0.1), strength=1.4, stars=0.3)
    k.sun(azimuth=30, elevation=35, color=(1.0, 0.4, 0.7), strength=4.0)
    cy = k.light("SPOT", (-6, -3, 5), (0.3, 0.9, 1.0), 1800, 0.5, target=(-1.4, 0.2, 1.2), spot=35)
    # terrain
    g = k.ground(size=400, c1=(0.45, 0.04, 0.2), c2=(0.7, 0.12, 0.32), scale=0.3, bump=0.5, loc=(0, 0, 0))
    rockm = k.mat_noise("crimson_rock", (0.3, 0.02, 0.1), (0.55, 0.08, 0.25), scale=1.0, rough=0.8, bump=0.6)
    sp = a2.spikes((1.0, 14.0, 0), n=26, r=(4, 16), length=(3, 9), thick=(0.6, 1.6), m=rockm, seed=4, name="crags",
                   tilt=(5, 25))
    ridge = k.mountains((0, 120), 300, 40, depth=20, m=k.mat("ridge_m", (0.5, 0.06, 0.3), rough=1), seed=3, name="ridge")
    mists = []
    for i, (x, y, z, w, hh) in enumerate([(0, 8, 1.2, 30, 3), (-4, 20, 2.5, 40, 5), (3, 45, 5, 80, 10)]):
        mm = a5.mist_card_mat(f"rose_m{i}", color=(1.0, 0.45, 0.65), alpha=0.6, strength=1.0, scale=0.05)
        mists.append(k.plane(f"rose_mist{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag([g, sp, ridge], "terrain")
    k.tag(mists, "mist")
    # portal rings
    vio = k.emission("portal_m", (0.65, 0.3, 1.0), 2.6)
    vio2 = k.emission("portal_m2", (0.9, 0.7, 1.0), 2.8)
    pc = Vector((-4.0, 40.0, 19.0))
    rings = []
    for i, R in enumerate((4.0, 5.6, 7.4, 9.5)):
        t = k.torus(f"portal{i}", R, 0.18 + 0.06 * i, tuple(pc + Vector((0, i * 0.5, 0))), vio2 if i == 0 else vio,
                    rot=(80, 0, i * 20), seg=96, minor=8)
        rings.append(t)
    swirl = a2.arc_points(tuple(pc), 3.0, 0, 620, n=60, plane="XZ", spiral=2.0)
    rings.append(k.ribbon("portal_swirl", swirl, [0.25] * len(swirl), vio, up=(0, 1, 0)))
    k.tag(rings, "portal")
    # Ghatotkacha
    gold_rim = a1.rim_outline_mat("obsidian_gold", core=(0.01, 0.005, 0.015), rim=(1.0, 0.7, 0.1), edge=(1.0, 0.95, 0.6),
                                  strength=2.5, lo=0.6, mid=0.75, hi=0.88)
    foe = a1.rakshasa(k, (4.6, 6.0, 0.0), s=2.2, face=-62, name="ghatotkacha", reach=(0.4, -1.6, 0.3))
    k.set_mat(foe, gold_rim)
    eyes = [k.sphere(f"g_eye{sx}", 0.2, (0, 0, 0), k.emission("g_eye_m", (1.0, 0.85, 0.2), 3.0), seg=10) for sx in (-1, 1)]
    bpy.context.view_layer.update()
    for sx, e in zip((-1, 1), eyes):
        e.location = foe.matrix_world @ Vector((sx * 0.35 * 2.2, -1.42 * 2.2, 2.75 * 2.2))
    k.tag(foe, "foe")
    k.tag(eyes, "foe")
    # tendrils sweeping from the rakshasa toward Karna
    rnd = random.Random(5)
    tends = []
    gold = k.emission("gold_line", (1.0, 0.75, 0.15), 2.8)
    for i in range(7):
        p0 = Vector((4.0 + rnd.uniform(-1, 1), 6.5 + rnd.uniform(-1, 1), rnd.uniform(2.5, 5.5)))
        p2 = Vector((rnd.uniform(-4, 0.5), rnd.uniform(2.0, 4.5), rnd.uniform(0.3, 6.0)))
        p1 = (p0 + p2) / 2 + Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 0.5), rnd.uniform(1.5, 4)))
        pts = a2.bezier(p0, p1, p2, n=30)
        tends.append(tube(k, f"tendril{i}", pts, rnd.uniform(0.22, 0.4), 0.02, gold_rim))
        tends.append(k.ribbon(f"tendril_line{i}", [p + Vector((0, -0.25, 0.12)) for p in pts],
                              [0.05 * (1 - j / len(pts)) + 0.005 for j in range(len(pts))], gold, up=(0, 1, 0)))
    k.tag(tends, "tendrils")
    # Karna lunging
    h = k.hero("karna", (-1.4, 0.2, 0.0), face=75, pose_name="lunge_strike", tag_name="hero")
    sw, grip, tip = a2.hold_sword(h, "R", 1.1, m=k.mat("blade_m", (0.9, 0.85, 0.6), rough=0.2, metal=1.0))
    k.tag(sw, "hero")
    sm = k.smear(tuple((grip + tip) / 2 + Vector((0.3, 0.1, 0.4))), 1.3, 120, 300, width=0.35, color=(1, 1, 1), strength=2.6,
                 plane_rot=(90, 0, 15), name="ink_slash")
    k.tag(sm, "slash")
    k.camera((-0.9, -5.2, 0.9), (0.8, 4.0, 3.2), lens=24, roll=-9)
    nt = k.post(posterize=9, ink=0.9, bloom=0.25, saturation=1.2, contrast=10, vignette=0.25)
    a2.bw_wipe(nt, split=0.46, tilt=-0.5, edge=0.005, contrast=1.6)
