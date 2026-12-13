"""CON-0168 Karna, a tiny robed figure on a cliff ledge at bottom-left, looks up at a colossal lotus-crowned golden
gada that towers out of a sunlit cloud sea into a sepia-amber sky; the sun blazes behind its carved head (starburst
flare), glowing solar trails stream down its shaft, umber cliffs frame the view. Steep low-angle look-up.
TARGET_CELL (0, 1) is the reel's first image: the carved gada head seen up through a stone shaft with god rays."""
import math
import random
TITLE = "Karna before the colossal golden Gada"
TARGET_CELL = (0, 1)
CHECKLIST = [
    dict(item="Colossal lotus-crowned golden Gada towering into the sky", src="description", tags=["gada"], min=0.12),
    dict(item="Tiny robed figure (Karna) on a foreground cliff at bottom-left", src="description", tags=["karna"], min=0.002, where="left"),
    dict(item="Foreground cliff / framing temple-carved rock", src="description / assets", tags=["cliff"], min=0.1),
    dict(item="Sunlit cloud tops below", src="lighting", tags=["clouds"], min=0.02),
    dict(item="Starburst solar flare behind the mace head", src="lighting", tags=["flare"], min=0.01),
    dict(item="Glowing solar energy trails streaming down from the head", src="vfx", tags=["trails"], min=0.005),
    dict(item="Steep low-angle upward tilt", src="camera", cam=dict(pitch_min=25)),
    dict(item="Burnished gold, antique bronze, sandstone ochre, ivory cloud, sepia-amber sky", src="palette", visual=True),
    dict(item="Hyper-detailed painterly concept art with ornate relief carving", src="style", visual=True),
]
VISUAL = {7: "partial: burnished gold gada, umber cliff, ivory cloud sea and sepia-amber sky read; the sky is flat and dusty-grey rather than glowing, and the starburst sits beside the head not behind it",
          8: "partial: banded rings + lotus petals suggest carving but no fine relief; crown is clipped at the top edge; the target cell is the shaft-interior image (dark rock all round a bright hole), which the concept's open-sky cliff staging does not match, so light layout scores low (old frame wins on overall warm colour)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(168)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.07, 0.035), horizon=(0.8, 0.55, 0.3), ground=(0.5, 0.38, 0.25), strength=0.9)
    k.sun(185, 62, (1.0, 0.85, 0.6), 4.0)
    gold = k.mat_noise("gada_gold", (0.55, 0.32, 0.08), (1.0, 0.72, 0.3), scale=14, rough=0.28, metal=1.0, bump=1.2)
    bronze = k.mat_noise("gada_bronze", (0.25, 0.13, 0.04), (0.6, 0.38, 0.12), scale=20, rough=0.35, metal=1.0, bump=1.4)
    G = Vector((6.0, 60.0, -6.0))   # gada base (rises from the cloud sea)
    P = [k.cyl("gada_shaft", 3.2, 62, tuple(G), gold, seg=32, r2=3.6)]
    for i in range(7):   # carved bands up the shaft
        P.append(k.torus(f"band{i}", 3.6 + 0.2 * (i % 2), 0.45, tuple(G + Vector((0, 0, 8 + 8 * i))), bronze, minor=8))
    H = G + Vector((0, 0, 70))
    P.append(k.sphere("gada_neck", 6.0, tuple(H - Vector((0, 0, 12))), gold, seg=32, scale=(1, 1, 0.7)))
    for i, (r, dz) in enumerate([(9, -4), (12, 0), (14, 4), (13, 8), (11, 12), (8, 15)]):
        P.append(k.torus(f"head_ring{i}", r, 1.6, tuple(H + Vector((0, 0, dz))), bronze if i % 2 else gold, minor=10))
    P.append(k.sphere("gada_head", 11.5, tuple(H + Vector((0, 0, 5))), gold, seg=40, scale=(1, 1, 1.05)))
    for i in range(16):   # lotus crown petals
        a = 2 * math.pi * i / 16
        c = H + Vector((math.cos(a) * 9, math.sin(a) * 9, 18))
        pt = k.sphere(f"petal{i}", 3.2, tuple(c), gold, seg=12, scale=(0.5, 0.5, 1.4))
        pt.rotation_euler = (math.cos(a + math.pi / 2) * 0.5, math.sin(a + math.pi / 2) * -0.5, 0)
        P.append(pt)
    P.append(k.sphere("crown_bud", 4.0, tuple(H + Vector((0, 0, 24))), gold, seg=20, scale=(1, 1, 1.4)))
    gada = k.join(P, "gada")
    from mathutils import Matrix
    gada.data.transform(Matrix.Translation(G) @ Matrix.Diagonal((1.5, 1.5, 1.08, 1)) @ Matrix.Translation(-G))
    H = G + (H - G) * 1.08
    k.tag(gada, "gada")
    # sun starburst behind the head
    cam = (-1.5, -4.0, 1.0)
    k.tag(k.halo(tuple(H + Vector((-8, 40, 18))), 26, (1.0, 0.85, 0.55), 7, face_to=cam, rings=1, rays=16, name="flare"), "flare")
    # glowing solar trails down the shaft
    tm = k.emission("trail", (1.0, 0.8, 0.45), 4)
    T = []
    for i in range(14):
        a = rnd.uniform(-2.5, 0.5)
        r0 = rnd.uniform(4.5, 7)
        pts = [H + Vector((math.cos(a) * (r0 - 0.15 * j) * 1.5, math.sin(a) * (r0 - 0.15 * j) * 1.5 - 4, -14 - 7 * j + math.sin(j + i) * 0.8)) for j in range(12)]
        T.append(k.ribbon(f"trail{i}", pts, [0.12 * (1 - j / 12) + 0.02 for j in range(12)], tm, up=(0, 1, 0)))
    k.tag(k.join(T, "trails"), "trails")
    # cloud sea below (bright sunlit tops)
    cl = k.mat_noise("cloudtops", (0.75, 0.58, 0.4), (1.0, 0.92, 0.8), scale=0.06, rough=1.0, bump=1.5)
    C = []
    for i in range(70):
        C.append(k.sphere(f"cloud{i}", rnd.uniform(10, 22), (rnd.uniform(-160, 160), rnd.uniform(25, 300), -9 + rnd.uniform(-2, 2)),
                          cl, seg=16, scale=(1.6, 1.2, 0.45)))
    k.tag(k.join(C, "clouds"), "clouds")
    # foreground cliff (bottom-left) + umber rock wall framing the right
    rock = k.mat_noise("cliff_rock", (0.08, 0.05, 0.03), (0.32, 0.2, 0.1), scale=1.2, rough=0.9, bump=1.5)
    cl1 = k.sphere("cliff", 6.0, (-6.5, 4.5, -5.2), rock, seg=24, scale=(1.4, 1.2, 1.0))
    k.displace(cl1, 1.2, 1.5, seed=3)
    k.tag(cl1, "cliff")
    w = k.sphere("rock_wall", 14, (22, 22, 14), rock, seg=24, scale=(0.6, 1.0, 2.6))
    k.displace(w, 3.5, 3.0, seed=4)
    k.tag(w, "cliff")
    # Karna, tiny, robed, at the ledge
    kr = k.hero("karna", (-6.5, 6.0, 0.55), face=175, pose_name="arms_raised", scale=1.0)
    A.slim(kr, 0)
    k.tag(kr.rig, "karna")
    k.light("AREA", (-6.5, 10.0, 4.0), (1.0, 0.75, 0.45), 600, 3, target=(-6.5, 6.0, 1.5))
    k.light("AREA", (0, -10, 30), (1.0, 0.85, 0.6), 4000, 40, target=tuple(H))
    k.motes((-2, 10, 4), (8, 6, 4), n=160, color=(1.0, 0.8, 0.45), strength=8, seed=5)
    k.camera(cam, (1.0, 40, 22), lens=16)
    k.post(mist=(80, 300, (0.85, 0.65, 0.42), 0.25), bloom=0.8, kuwahara=5, saturation=1.05, contrast=10, vignette=0.5)
