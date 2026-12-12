"""CON-0201 LOOK: a lyrical Dwaraka interlude. A young Yadava girl (primitive figure, no female rig) with a long auburn
braid and terracotta-red skirt stands on a palace terrace on the left third, side profile, face turned up to a comet
streaking across a vast pastel rose-lilac sunset cloudscape full of drifting white bird silhouettes. Slight low angle,
two thirds of the frame given to the sky. Anime cel look with crisp white graphic cloud and bird accents (16:9)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Look: Sky-Gaze at the Comet"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Braided red-haired girl in side profile on the left third, looking up", src="description",
         tags=["girl"], min=0.04, where="left"),
    dict(item="Comet / shooting star with a delicate glowing trail across the sky", src="description / vfx",
         tags=["comet"], min=0.006, where="upper_half"),
    dict(item="Drifting flocks of tiny white bird silhouettes", src="description / vfx", tags=["birds"], min=0.004),
    dict(item="Vast pastel cloudscape with crisp white graphic cloud edges", src="description / style",
         tags=["clouds"], min=0.12),
    dict(item="Slight low angle, two-thirds negative-space sky", src="camera_plan", cam=dict(pitch_min=3)),
    dict(item="Soft peach-orange horizon bloom lighting the upturned face, cream-gold rim", src="lighting", visual=True),
    dict(item="Rose-lilac sky, coral-peach horizon, chalk-white accents, terracotta skirt, auburn hair, lavender shadows",
         src="palette", visual=True),
]
VISUAL = {
    5: "partial: soft peach horizon light on the cloud undersides and a warm rim on the girl; her face is a small pale cel shape, so the upturned-face glow reads weakly",
    6: "pass: rose-lilac sky, coral-peach low clouds, chalk-white comet and birds, terracotta skirt and auburn braid, lavender shade",
}
# the girl is a primitive figure (no female rig); the comet trail reads as a solid bright streak rather than a soft glow


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(201)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.42, 0.34, 0.62), horizon=(1.0, 0.58, 0.42), ground=(0.4, 0.3, 0.4), strength=1.0)
    cam = Vector((1.2, -6.0, 0.95))
    # pastel cloudscape: rose-lilac masses high, peach-coral banks low, chalk-white graphic rims in front
    for i, (c, sp, r, c1, c2, em) in enumerate((
            ((0, 60, 36), (45, 6, 3), (6, 10), (0.62, 0.46, 0.7), (0.8, 0.6, 0.8), 0.9),
            ((0, 70, 8), (60, 6, 3), (6, 10), (1.0, 0.62, 0.5), (1.0, 0.75, 0.6), 1.0),
            ((10, 55, 17), (30, 4, 4), (4, 7), (0.95, 0.72, 0.78), (1.0, 0.86, 0.88), 1.0))):
        k.tag(A.solid_clouds(c, sp, n=9, r=r, c1=c1, c2=c2, seed=i + 4, name=f"clouds{i}", emit=em), "clouds")
    # comet: bright head and a long tapering trail streaking down-left to up-right
    head = Vector((22, 45, 26))
    cm = k.emission("comet_core", (1.0, 0.96, 0.85), 2.8)
    tm = k.emission("comet_trail", (1.0, 0.75, 0.55), 2.0)
    C = [k.sphere("comet_head", 0.7, tuple(head), cm, seg=16)]
    tail = [head + Vector((-6 * t, 0.5 * t, -2.2 * t)) for t in range(8)]
    C.append(A3.streak(k, "comet_tail", [tuple(p) for p in tail], [2.2, 1.9, 1.5, 1.2, 0.9, 0.6, 0.3, 0.0], tm, tuple(cam)))
    k.tag(k.join(C, "comet"), "comet")
    k.tag(k.sphere("comet_halo", 2.2, tuple(head + Vector((0, 0.5, 0))),
                   k.glow_falloff("comet_glow", (1.0, 0.85, 0.7), 1.2, 1.8), seg=20, scale=(1, 0.05, 1)), "comet_glow")
    # white bird flocks drifting across the sky
    bm = k.emission("bird_white", (1.0, 1.0, 1.0), 2.0)
    k.tag(A3.birds(k, (6, 30, 14), (14, 3, 5), 22, 0.55, bm, tuple(cam), seed=1, name="flockA"), "birds")
    k.tag(A3.birds(k, (-10, 40, 20), (8, 3, 3), 12, 0.7, bm, tuple(cam), seed=2, name="flockB"), "birds")
    # Dwaraka terrace: balustrade and far domed roofs at the bottom edge
    stone = k.mat("terrace", (0.7, 0.5, 0.55), 0.8)
    T = [k.box("terrace_floor", (14, 6, 0.3), (0, 1.0, -0.15), stone),
         k.box("balustrade", (14, 0.25, 0.9), (0, 2.2, 0.45), stone)]
    for i in range(12):
        T.append(k.cyl(f"bal{i}", 0.1, 0.8, (-6 + i * 1.1, 2.2, 0), stone, seg=10))
    k.join(T, "terrace")
    roof = k.mat("roofs", (0.48, 0.32, 0.48), 0.8)
    D = []
    for i in range(9):
        x = -30 + i * 8 + rnd.uniform(-2, 2)
        D.append(k.box(f"tw{i}", (2.6, 2.6, 4), (x, 70, -1.5), roof))
        D.append(k.sphere(f"dome{i}", 1.4, (x, 70, 0.6), roof, seg=16, scale=(1, 1, 1.3)))
        D.append(k.cyl(f"fin{i}", 0.12, 1.6, (x, 70, 2.0), roof, seg=6, r2=0.0))
    k.join(D, "dwaraka_roofs")
    # the girl: primitive figure, side profile facing +X, chin tipped up
    skin = k.mat("skin", (0.85, 0.6, 0.45), 0.6)
    skirt = k.mat("skirt", (0.72, 0.22, 0.13), 0.8)
    blouse = k.mat("blouse", (0.95, 0.72, 0.5), 0.7)
    hair = k.mat("hair", (0.45, 0.13, 0.06), 0.6)
    J = dict(pelvis=(0, 0, 0.92), chest=(0.02, 0, 1.3), head=(0.06, 0, 1.58),
             sL=(0.0, 0.18, 1.38), eL=(0.12, 0.2, 1.12), hL=(0.22, 0.12, 0.98),
             sR=(0.0, -0.18, 1.38), eR=(0.12, -0.2, 1.12), hR=(0.22, -0.12, 0.98),
             pL=(0, 0.1, 0.9), kL=(0.02, 0.1, 0.48), fL=(0.06, 0.1, 0.06), pR=(0, -0.1, 0.9), kR=(0, -0.1, 0.48), fR=(0.04, -0.1, 0.06))
    G = [A4.figure(k, J, skin, blouse, blouse, name="girl", s=0.95, muscle=0.75)]
    G.append(k.cyl("skirt", 0.2, 0.85, (0, 0, 0.05), skirt, seg=24, r2=0.13))
    G.append(k.sphere("hair_cap", 0.118, (-0.025, 0, 1.53), hair, seg=16, scale=(1.05, 1.0, 1.0)))
    G.append(k.sphere("nose", 0.025, (0.15, 0, 1.555), skin, seg=8))
    braid = [Vector((-0.07, 0, 1.46)), Vector((-0.11, 0.02, 1.3)), Vector((-0.12, 0.03, 1.15)), Vector((-0.1, 0.03, 0.95))]
    for i, p in enumerate(braid):
        G.append(k.sphere(f"braid{i}", 0.05 - 0.007 * i, tuple(p), hair, seg=10, scale=(1, 1, 1.4)))
    g = k.join(G, "girl_all")
    g.location = (0.55, -3.0, 0)
    k.tag(g, "girl")
    # soft peach key from the horizon on the face, cream-gold rim, lavender fill
    k.sun(azimuth=120, elevation=12, color=(1.0, 0.7, 0.5), strength=2.5)
    k.light("POINT", (1.6, -2.6, 2.0), color=(1.0, 0.75, 0.55), energy=40, size=0.5)
    k.light("POINT", (-2, -3, 1.5), color=(0.6, 0.55, 0.85), energy=80, size=2)
    k.camera(tuple(cam), (1.8, 10, 4.2), lens=35)
    k.post(posterize=10, ink=0.8, bloom=0.4, bloom_threshold=1.2, saturation=1.05, contrast=4, vignette=0.15,
           tint=(1.0, 0.88, 0.92, 0.08))
