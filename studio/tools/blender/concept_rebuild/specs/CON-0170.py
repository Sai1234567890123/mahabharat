"""CON-0170 Look: night, a lone seated figure (Arjuna) beside an open ground bonfire inside a carved jaali stone
enclosure; pilgrim silhouettes and multi-storey ghat buildings with lit windows behind; cyan streetlamp vs amber fire."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Lone Vigil at the Jaali Bonfire, Night Ghat"
TARGET_CELL = (3, 3)   # 9:16 grid on a 16:9 sheet: lower half of real row 7 col 3 (ghat bonfire) + row 8
CHECKLIST = [
    dict(item="Lone seated figure beside the fire", src="description", tags=["arjuna"], min=0.004),
    dict(item="Open ground bonfire, blazing amber core", src="description / lighting", tags=["fire"], min=0.004),
    dict(item="Carved jaali-lattice stone enclosure", src="description", tags=["jaali"], min=0.05),
    dict(item="Pilgrim crowd silhouettes behind", src="description", tags=["crowd"], min=0.005),
    dict(item="Multi-storey ghat buildings receding behind", src="description", tags=["buildings"], min=0.1),
    dict(item="Slightly low eye-level wide framing", src="camera", cam=dict(z_max=2.0, lens_max=35)),
    dict(item="Warm fire key from below vs cool cyan-teal streetlamps and indigo shadow", src="lighting", visual=True),
    dict(item="Rising woodsmoke haze catching lamp beams; cyan-orange night grade", src="vfx / palette", visual=True),
]
VISUAL = {6: "pass: amber bonfire key on the jaali and figure vs cyan streetlamps and indigo haze",
          7: "partial: smoke haze catches the cyan lamps and sparks rise; figure small and soft beside the fire, windows too regular. TARGET_CELL is a 9:16 strip of a 16:9 sheet (bonfire frame + unrelated rows), so the cell score is only indicative"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(4)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.02, 0.05), horizon=(0.03, 0.06, 0.1), ground=(0.01, 0.01, 0.02), strength=0.4)
    stone = k.mat_noise("ghat_stone", (0.12, 0.08, 0.06), (0.35, 0.25, 0.18), scale=4, rough=0.85, bump=0.8)
    k.ground(size=200, c1=(0.08, 0.06, 0.05), c2=(0.2, 0.15, 0.1), scale=2)
    # stone steps in front
    for i in range(3):
        k.box(f"step{i}", (12, 0.6, 0.18), (0, -3.2 - i * 0.6, 0.09 - i * 0.18 + 0.36), stone)
    # jaali enclosure: low wall + posts + lattice on three sides
    J = []
    lat = k.mat_noise("jaali", (0.2, 0.12, 0.07), (0.45, 0.3, 0.18), scale=6, rough=0.8)
    for side, (x0, y0, x1, y1) in enumerate([(-3, -2, -3, 3), (3, -2, 3, 3), (-3, 3, 3, 3)]):
        p0, p1 = Vector((x0, y0, 0)), Vector((x1, y1, 0))
        d = p1 - p0
        L = d.length
        ax = d.normalized()
        for j in range(int(L / 1.5) + 1):
            p = p0 + ax * j * 1.5
            J.append(k.box(f"post{side}_{j}", (0.3, 0.3, 1.8), (p.x, p.y, 0.9), stone))
        n = int(L / 0.25)
        for j in range(n):
            p = p0 + ax * (j + 0.5) * 0.25
            for sgn in (-1, 1):   # crossed diagonal lattice bars
                b = k.box(f"lat{side}_{j}_{sgn}", (0.05, 0.05, 1.5), (p.x, p.y, 0.85), lat)
                b.rotation_euler = (0, math.radians(30 * sgn), 0) if side == 2 else (math.radians(30 * sgn), 0, 0)
                J.append(b)
        J.append(k.box(f"rail{side}", (abs(d.x) + 0.3, abs(d.y) + 0.3, 0.15), ((p0 + p1).x / 2, (p0 + p1).y / 2, 1.65), stone))
        J.append(k.box(f"sill{side}", (abs(d.x) + 0.3, abs(d.y) + 0.3, 0.2), ((p0 + p1).x / 2, (p0 + p1).y / 2, 0.1), stone))
    jaali = k.join(J, "jaali")
    k.tag(jaali, "jaali")
    # bonfire: log pile + flame cones + embers
    logm = k.mat("logs", (0.06, 0.03, 0.02), 0.9)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k.cyl(f"log{i}", 0.08, 1.2, (0.4 + math.cos(a) * 0.3, 0.6 + math.sin(a) * 0.3, 0.15), logm, seg=8,
              rot=(math.degrees(math.sin(a)) * 1.2, 70, math.degrees(a)))
    fm = k.glow_falloff("flame", (1.0, 0.45, 0.1), 10, 1.5)
    F = []
    for i in range(9):
        F.append(k.cyl(f"fl{i}", rnd.uniform(0.15, 0.3), rnd.uniform(0.4, 0.9),
                       (0.4 + rnd.uniform(-0.25, 0.25), 0.6 + rnd.uniform(-0.25, 0.25), 0.5), fm, seg=10, r2=0.01))
    fire = k.join(F, "fire")
    fire.visible_shadow = False
    k.tag(fire, "fire")
    k.light("POINT", (0.4, 0.6, 0.7), color=(1.0, 0.5, 0.15), energy=500, size=0.5)
    k.motes((0.4, 0.6, 2.5), (0.8, 0.8, 1.8), n=60, r=(0.008, 0.02), color=(1.0, 0.55, 0.2), strength=20, seed=2)
    # the seated figure, three-quarter to camera, warmed by the fire
    k.hero("arjuna", (-1.5, -0.3, 0), 125, "kneel")
    k.light("AREA", (-2.5, -1.5, 1.6), color=(1.0, 0.55, 0.25), energy=250, size=1.5, target=(-1.5, -0.3, 0.8))
    import _agent3; _agent3.no_hero_subsurf()
    # ghat buildings behind with warm/cyan lit windows
    bm = k.mat_noise("bldg", (0.03, 0.03, 0.04), (0.09, 0.08, 0.08), scale=3, rough=0.9)
    win = k.emission("win", (1.0, 0.6, 0.3), 1.5)
    winc = k.emission("winc", (0.4, 1.0, 0.85), 1.5)
    for i in range(7):
        x = -16 + i * 5.5
        h = rnd.uniform(10, 18)
        y = rnd.uniform(16, 22)
        b = k.box(f"bldg{i}", (5, 4, h), (x, y, h / 2 - 0.5), bm)
        k.tag(b, "buildings")
        for fl in range(int(h / 2)):
            for w in range(3):
                if rnd.random() < 0.3:
                    o = k.box(f"w{i}_{fl}_{w}", (0.45, 0.1, 0.7), (x - 1.5 + w * 1.5, y - 2.05, 1.5 + fl * 2), rnd.choice([win, win, winc]))
                    k.tag(o, "buildings")
    # pilgrim silhouettes between enclosure and buildings
    sil = k.silhouette_mat()
    for i in range(22):
        x, y = rnd.uniform(-12, 12), rnd.uniform(7, 13)
        P = [k.cyl(f"pb{i}", 0.25, 1.4, (x, y, 0.7), sil, seg=8, r2=0.18), k.sphere(f"ph{i}", 0.13, (x, y, 1.55), sil, seg=8)]
        k.tag(k.join(P, f"pilgrim{i}"), "crowd")
    # cyan streetlamps
    for x in (7.5, -9):
        k.cyl(f"pole{x}", 0.07, 5, (x, 9, 2.5), sil, seg=8)
        k.sphere(f"lamp{x}", 0.25, (x, 9, 5.1), k.emission("lampc", (0.5, 1.0, 0.85), 40), seg=12)
        k.light("POINT", (x, 9, 5.0), color=(0.4, 1.0, 0.85), energy=1500, size=0.4)
    k.light("AREA", (0, 25, 12), color=(0.2, 0.4, 0.7), energy=3000, size=20, target=(0, 0, 0))
    # smoke haze rising
    k.volume_box((30, 30, 12), (0, 10, 6), density=0.03, color=(0.7, 0.75, 0.8))
    k.camera((1.0, -8.5, 1.3), (-0.2, 3.0, 1.6), lens=26)
    k.post(bloom=0.8, bloom_threshold=0.8, vignette=0.45, contrast=12, saturation=1.1, tint=(0.85, 0.95, 1.0, 0.1))
