"""CON-0321 Hastinapura palace courtyard establishing shot: elevated three-quarter view diagonally down a sunlit
sandstone colonnade with red-white banners, gilded lions on plinths, patrolling guards and a foreground armoured
warrior; warm afternoon sun, crisp pillar shadows, dust shafts. Real-time 3D lookdev."""
import math
TITLE = "Hastinapura courtyard colonnade: banners, gilded lions, patrolling guards"
CHECKLIST = [
    dict(item="Grand sandstone colonnade with arches receding diagonally", src="camera / assets", tags=["colonnade"], min=0.2),
    dict(item="Red-and-ivory banners hanging between the pillars", src="palette / vfx", tags=["banners"], min=0.03),
    dict(item="Gilded lion statues on plinths", src="description / assets", tags=["lions"], min=0.01),
    dict(item="Armoured guards patrolling the walkway", src="description", tags=["guards"], min=0.004),
    dict(item="Foreground armoured warrior", src="description", tags=["warrior"], min=0.005, where="lower_third"),
    dict(item="Sunlit floating dust and shafts", src="vfx / lighting", tags=["dust"], min=0.002),
    dict(item="Elevated three-quarter angle looking down the colonnade", src="camera", cam=dict(z_min=3, pitch_max=-3)),
    dict(item="Warm directional afternoon sun, crisp colonnade shadows; sandstone ochre, crimson/ivory, bronze-gold, slate shadow", src="lighting / palette", visual=True),
]
TARGET_CELL = (8, 9)
VISUAL = {7: "partial: warm afternoon sun, crisp pillar shadows, sandstone/crimson/ivory/gold palette read; lions are crude gilded blobs, haze slightly flat; reel is sideways so cell scores are rough"}


def build(k):
    import random
    from mathutils import Vector
    rnd = random.Random(321)
    k.render_setup(samples=20, style="3d", exposure=-0.3)
    k.world_sky(zenith=(0.35, 0.5, 0.75), horizon=(0.95, 0.8, 0.6), ground=(0.4, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=235, elevation=32, color=(1.0, 0.82, 0.6), strength=5.5)
    k.ground(c1=(0.5, 0.36, 0.22), c2=(0.62, 0.46, 0.3), scale=0.3)
    sand = k.mat_noise("sandstone", (0.55, 0.38, 0.2), (0.75, 0.55, 0.32), scale=3, rough=0.8)
    gold = k.mat("gilt", (0.95, 0.68, 0.25), 0.25, metal=1.0)
    crim = k.mat("crimson", (0.55, 0.03, 0.04), 0.7)
    ivory = k.mat("ivory", (0.85, 0.8, 0.68), 0.7)
    parts = []
    # raised walkway plinth + pillars + arches + roof along +Y at x = 5
    X = 5.0
    parts.append(k.box("walk", (6, 70, 0.8), (X + 1.5, 25, 0.4), sand))
    parts.append(k.box("walk_step", (0.8, 70, 0.4), (X - 1.9, 25, 0.2), sand))
    ys = [i * 4.0 for i in range(-1, 16)]
    for y in ys:
        for dx in (0, 3.6):
            parts.append(k.pillar((X + dx, y, 0.8), h=7.0, r=0.42, m=sand, bands=5, name=f"pil{y}_{dx}"))
    for a, b in zip(ys, ys[1:]):
        parts.append(k.arch((X, a, 7.8), (X, b, 7.8), 1.5, 0.5, m=sand, name=f"arch{a}", pointed=0.3))
    parts.append(k.box("roof", (5, 70, 0.8), (X + 1.8, 25, 9.8), sand))
    parts.append(k.box("parapet", (5.4, 70, 0.6), (X + 1.8, 25, 10.4), sand))
    parts.append(k.box("back_wall", (0.6, 70, 10), (X + 4.8, 25, 5), sand))
    # far courtyard wall and gate block
    parts.append(k.box("far_wall", (40, 1.0, 9), (-10, 62, 4.5), sand))
    for i in range(6):
        parts.append(k.box(f"merlon{i}", (2, 1.2, 1.2), (-26 + i * 6, 62, 9.4), sand))
    for o in parts:
        k.tag(o, "colonnade")
    # crimson carpet runner and banners
    k.tag(k.box("court_carpet", (5, 40, 0.02), (-0.5, 12, 0.01), crim, rot=(0, 0, -8)), "banners")
    k.tag(k.box("carpet", (2.2, 70, 0.02), (X + 1.8, 25, 0.82), crim), "banners")
    for y in ys[:-1]:
        yc = y + 2.0
        k.tag(k.box(f"ban_r{y}", (0.04, 0.55, 4.2), (X - 0.05, yc - 0.3, 5.0), crim), "banners")
        k.tag(k.box(f"ban_w{y}", (0.04, 0.3, 4.2), (X - 0.05, yc + 0.12, 5.0), ivory), "banners")
        k.tag(k.box(f"ban_r2{y}", (0.04, 0.25, 4.2), (X - 0.05, yc + 0.4, 5.0), crim), "banners")
    # gilded lions on plinths along the courtyard edge of the walk
    for i, y in enumerate((2, 10, 18, 26, 34)):
        x = X - 2.8
        k.tag(k.box(f"lplinth{i}", (1.3, 2.0, 1.2), (x, y, 0.6), sand), "colonnade")
        bits = [k.sphere(f"lbody{i}", 0.6, (x, y + 0.3, 1.75), gold, scale=(0.75, 1.4, 0.8)),
                k.sphere(f"lhaunch{i}", 0.5, (x, y + 0.8, 1.6), gold, scale=(1.0, 1.0, 0.9)),
                k.box(f"lleg{i}", (0.7, 0.3, 0.8), (x, y - 0.5, 1.6), gold),
                k.sphere(f"lmane{i}", 0.6, (x, y - 0.55, 2.45), gold, scale=(1.1, 0.8, 1.15)),
                k.sphere(f"lhead{i}", 0.34, (x, y - 0.95, 2.5), gold),
                k.sphere(f"ljaw{i}", 0.2, (x, y - 1.2, 2.32), gold, scale=(1, 1.1, 0.7))]
        for b in bits:
            k.tag(b, "lions")
    # guards on the walkway and in the courtyard
    g = k.kit("krk_kaurava_soldier", (X + 1.8, 8, 0.8), face=180)
    k.tag(g, "guards")
    for i, (x, y, f) in enumerate(((X + 1.2, 15, 180), (X + 2.4, 22, 0), (X + 1.5, 30, 180), (-2, 20, 90), (-4, 20, 90), (-6, 20, 90))):
        z = 0.8 if x > X else 0
        k.tag(k.instance(g, (x, y, z), f), "guards")
    # foreground armoured warrior walking toward the lions
    w = k.kit("krk_pandava_archer", (-0.8, 2.0, 0), face=150, scale=1.0)
    k.tag(w, "warrior")
    # sun dust and shafts through the arches
    k.tag(k.motes((X - 1, 12, 3.5), (8, 25, 3), n=600, r=(0.01, 0.03), color=(1.0, 0.85, 0.55), strength=10, seed=3), "dust")
    for o in k.light_rays((X + 12, -6, 18), (X - 2, 18, 0), n=10, length=40, spread=10, width=(0.6, 2.5),
                          color=(1.0, 0.8, 0.5), strength=0.12, seed=2):
        k.tag(o, "dust")
    k.camera((-4.5, -9.5, 6.5), (4.0, 12.0, 2.0), lens=28)
    k.post(mist=(30, 90, (0.95, 0.75, 0.5), 0.15), bloom=0.4, vignette=0.25, saturation=1.3, contrast=8)
