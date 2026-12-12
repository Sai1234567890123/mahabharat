"""REF-0090 as a Mahabharata sabha frame (9:16): the reel's 'golden avatar stands on the temple steps' beat restaged as
Krishna revealing his divine form in the Kuru sabha: dark slate-blue fluted pillars, one shattered into rubble, golden
god-rays slicing down from high windows, a fiery aura ring and a cyan geometric seal behind him, glowing golden eyes.
Low heroic camera, painterly post. (Our rig; no Narasimha design, no title text.)"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Sabha reveal: golden Krishna in the slate-blue hall"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Golden avatar (Krishna) standing tall on the temple steps", src="end_beats / mahabharata_application", tags=["hero"], min=0.03),
    dict(item="Dark slate-blue stone pillars of the sabha hall", src="mahabharata_application / blender_tasks", tags=["pillars"], min=0.12),
    dict(item="Piercing golden god-ray shafts cutting the dark hall", src="lighting / vfx_elements", tags=["rays"], min=0.02),
    dict(item="Shattered pillar rubble, stone dust and floating embers", src="middle_beats / vfx_elements", tags=["rubble"], min=0.01),
    dict(item="Swirling fiery aura ring and glowing blue geometric seal", src="vfx_elements / end_beats", tags=["aura"], min=0.01),
    dict(item="Heroic low angle looking up at the avatar and columns", src="camera_angle", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Glowing golden eyes", src="mahabharata_application / art_style", visual=True),
    dict(item="Warm-vs-cool chiaroscuro in burnished gold and slate blue, painterly brushwork", src="lighting / palette / art_style", visual=True),
]
VISUAL = {
    6: "pass: two small glowing golden eyes read on the gold-tinted Krishna",
    7: "partial: gold avatar, fiery aura arc and cyan seal against dark slate pillars give the warm-vs-cool split, and a gold shaft cuts the hall; but the steps are a flat saturated teal slab, the upper hall is near-black empty, the shattered pillar and rubble hardly read, and the kuwahara brushwork is subtle at preview size",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as a2
    import _agent5 as a5
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.03), horizon=(0.04, 0.06, 0.1), ground=(0.01, 0.01, 0.02), strength=1.0)
    slate = k.mat_noise("slate", (0.05, 0.07, 0.11), (0.1, 0.13, 0.19), scale=2.0, rough=0.8, bump=0.4)
    floor_m = k.mat_noise("floor", (0.04, 0.05, 0.08), (0.08, 0.1, 0.14), scale=0.8, rough=0.7, bump=0.2)
    fl = k.box("floor", (30, 50, 0.4), (0, 15, -0.2), floor_m)
    steps = [k.box(f"step{i}", (8 - i * 0.8, 1.0, 0.3), (0, 0.6 + i * 0.7, 0.15 + i * 0.3), slate) for i in range(4)]
    dais = k.box("dais", (6, 4, 1.2), (0, 4.6, 0.6), slate)
    back = k.box("back_wall", (30, 1.0, 16), (0, 10, 8), slate)
    roof = k.box("roof", (30, 30, 1.0), (0, 5, 13.5), slate)
    k.tag(steps + [dais], "steps")
    k.tag([fl, back, roof], "hall")
    pil = []
    for sx in (-1, 1):
        for j, (x, y, z) in enumerate(((3.6, 1.0, 0.0), (1.75, 4.6, 1.2), (2.3, 8.0, 0.0))):
            if sx == 1 and j == 0:
                continue   # this one is the shattered pillar
            pil.append(a2.fluted_pillar((sx * x, y, z), h=13.0 - z, r=0.5, m=slate, name=f"pillar{sx}_{j}"))
    k.tag(pil, "pillars")
    # shattered pillar + rubble
    stub = a2.fluted_pillar((3.6, 1.0, 0), h=2.6, r=0.55, m=slate, name="stub")
    rnd = random.Random(4)
    chunks = [stub]
    for i in range(12):
        c = k.box(f"chunk{i}", (rnd.uniform(0.3, 0.9),) * 3, (2.6 + rnd.uniform(-1.2, 1.2), 1.0 + rnd.uniform(-1.2, 0.8), 0.2), slate)
        c.rotation_euler = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 3))
        chunks.append(c)
    fall = a2.fluted_pillar((0, 0, 0), h=4.0, r=0.5, m=slate, name="fallen")
    fall.location = (2.2, 0.3, 0.5)
    fall.rotation_euler = (math.radians(80), 0, math.radians(60))
    chunks.append(fall)
    emb = a2.embers((0, 2.0, 3.0), (5, 3, 3), n=200, color=(1.0, 0.55, 0.15), strength=14, seed=3, name="embers")
    dust = []
    for i, (x, y, z, w, hh) in enumerate([(2.6, 0.5, 1.2, 4.0, 2.4), (-1.5, 3.0, 0.8, 9, 1.6)]):
        mm = a5.mist_card_mat(f"dust_m{i}", color=(0.75, 0.6, 0.42), alpha=0.6, strength=0.6, scale=0.08)
        dust.append(k.plane(f"dust{i}", w, hh, (x, y, z), mm, rot=(90, 0, 0)))
    k.tag(chunks + [emb] + dust, "rubble")
    # hero
    h = k.hero("krishna", (0.0, 4.0, 1.2), face=0, pose_name="arms_wide", tag_name="hero")
    a2.tint_hero(h, (1.0, 0.7, 0.2), fac=0.45, blend="COLOR")
    hp = a2.head_pos(h)
    eye_m = k.emission("eye_m", (1.0, 0.8, 0.25), 6.0)
    eyes = [k.sphere(f"eye{sx}", 0.025, (hp.x + sx * 0.035, hp.y - 0.11, hp.z + 0.09), eye_m, seg=8) for sx in (-1, 1)]
    k.tag(eyes, "eyes")
    # aura ring + seal behind him
    ac = Vector((hp.x, 6.0, hp.z - 0.3))
    fire = a2.flame_ribbon(a2.arc_points(tuple(ac), 1.9, -30, 300, n=40, plane="XZ", wobble=0.06, seed=2), 0.45,
                           layers=((1.0, 0.95, 0.7, 1.6, 0.35), (1.0, 0.65, 0.15, 1.4, 0.7), (1.0, 0.3, 0.05, 1.2, 1.0)), name="aura")
    cyan = k.emission("seal_m", (0.2, 0.8, 1.0), 2.5)
    sc = Vector((hp.x, 9.45, hp.z + 0.4))
    seal = [k.torus("seal_r0", 3.2, 0.05, tuple(sc), cyan, rot=(90, 0, 0), seg=96, minor=6),
            k.torus("seal_r1", 2.6, 0.035, tuple(sc), cyan, rot=(90, 0, 0), seg=96, minor=6)]
    for t in range(2):
        pts = [sc + Vector((2.6 * math.cos(math.radians(90 + 120 * i + 60 * t)), 0, 2.6 * math.sin(math.radians(90 + 120 * i + 60 * t))))
               for i in range(4)]
        seal.append(k.ribbon(f"seal_tri{t}", pts, [0.06] * 4, cyan, up=(0, 1, 0)))
    k.tag(fire + seal, "aura")
    # god rays through high windows (flat see-through shafts) + real spots
    gold_ray = k.emission("ray_m", (1.0, 0.72, 0.3), 1.4, alpha=0.2)
    rays = []
    for i, (x0, y0, x1, y1, w) in enumerate([(-7, 8, -0.6, 4.0, 1.2), (-8, 6, -2.2, 1.8, 0.8), (-6, 9.5, 1.4, 5.5, 0.6),
                                             (8, 8, 2.2, 3.2, 0.5)]):
        r = k.ribbon(f"ray{i}", [Vector((x0, y0, 12.5)), Vector((x1, y1, 0.3))], [w * 0.5, w * 1.1], gold_ray, up=(0, 1, 0))
        r.visible_shadow = False
        rays.append(r)
    k.tag(rays, "rays")
    k.light("SPOT", (-5, 6.5, 11.5), (1.0, 0.7, 0.3), 9000, 0.3, target=(0, 4.0, 2.2), spot=25)
    k.light("SPOT", (4, 0, 2.0), (0.2, 0.7, 0.9), 1500, 0.5, target=(0, 4.0, 2.0), spot=50)
    k.light("SPOT", (0.5, -1.5, 7.0), (1.0, 0.75, 0.35), 2500, 0.4, target=(0, 4.0, 2.2), spot=22)
    k.light("POINT", tuple(ac), (1.0, 0.5, 0.15), 250, 0.5)
    k.light("SPOT", (0.6, -1.0, 0.4), (0.25, 0.7, 0.85), 700, 0.5, target=(0, 2.6, 0.8), spot=60)
    k.camera((0.0, -1.2, 0.9), (0.0, 4.0, 2.8), lens=34)
    k.post(kuwahara=5, bloom=0.5, bloom_threshold=0.9, vignette=0.35, contrast=8, saturation=1.1)
