"""CON-0086 Aerial Town-to-Farmland Scale Layering (REF-0029): high 24 mm push-down over a dense walled town
ringed by patchwork green fields, a hero in freefall in the foreground, daylight haze planes. Anime cel look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Town-to-Farmland Scale Layering"
TARGET_CELL = (8, 6)
CHECKLIST = [
    dict(item="Densely packed settlement roofs (terracotta / sandstone) fill most of the frame", src="description / palette",
         tags=["town"], min=0.35),
    dict(item="Town wall enclosing the settlement", src="description", tags=["wall"], min=0.005),
    dict(item="Patchwork green fields surrounding the town", src="description / palette", tags=["fields"], min=0.05),
    dict(item="Hero in airborne arrival above the town (parallax foreground)", src="animation", tags=["arjuna"], min=0.004),
    dict(item="High aerial 24 mm push-down", src="camera", cam=dict(lens_max=26, pitch_max=-35)),
    dict(item="Bright flat daylight with atmospheric haze planes toward the horizon", src="lighting", visual=True),
    dict(item="Grounded geographical city scale / dizzying altitude", src="vfx", visual=True),
]
VISUAL = {
    5: "partial: flat bright daylight with a light blue haze on the far fields; haze planes are weak and there is an unexplained small black diamond artefact at the road crossing (frame centre)",
    6: "partial: dense terracotta/sandstone roofs, walls, roads and patchwork fields give a believable 400 m town under a 24 mm look-down; the freefalling hero is small and dark, so the vertigo foreground layer is weak. Cell is letterboxed 9:16 so light/shape scores are rough",
}


def build(k):
    import math
    import random
    rnd = random.Random(86)
    k.render_setup(samples=20, style="anime", exposure=-0.3)
    k.world_sky(zenith=(0.25, 0.5, 0.95), horizon=(0.8, 0.88, 1.0), ground=(0.4, 0.45, 0.3), strength=1.0)
    k.sun(azimuth=-40, elevation=48, color=(1, 0.95, 0.85), strength=4.0, angle=1.0)
    k.ground(c1=(0.55, 0.42, 0.2), c2=(0.68, 0.55, 0.3), scale=0.05)

    # patchwork fields outside the wall
    greens = [k.mat(f"field{i}", c, rough=0.9) for i, c in enumerate(
        [(0.1, 0.25, 0.06), (0.2, 0.32, 0.08), (0.32, 0.38, 0.12), (0.14, 0.22, 0.07), (0.45, 0.4, 0.18)])]
    fl = []
    for gx in range(-14, 15):
        for gy in range(-8, 22):
            x, y = gx * 45, 40 + gy * 45
            if abs(x) < 230 and abs(y - 40) < 175:
                continue
            fl.append(k.plane(f"f{gx}_{gy}", 42 + rnd.uniform(-3, 0), 42 + rnd.uniform(-3, 0), (x, y, 0.05), rnd.choice(greens),
                              rot=(0, 0, rnd.uniform(-6, 6))))
    k.tag(k.join(fl, "fields"), "fields")
    tree_m = k.mat_noise("trees", (0.08, 0.3, 0.07), (0.18, 0.45, 0.1), scale=0.3, rough=0.9)

    # roads (sandy diagonals) and parks carved out of the town
    road = k.mat("road", (0.72, 0.6, 0.3), rough=0.9)
    avoid = []
    for (x0, y0, x1, y1) in [(-220, -60, 220, 120), (-60, -130, 40, 210)]:
        for t in range(0, 41):
            u = t / 40
            avoid.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 9))
        L = math.hypot(x1 - x0, y1 - y0)
        k.plane("road", 12, L, ((x0 + x1) / 2, (y0 + y1) / 2, 0.08), road,
                rot=(0, 0, math.degrees(math.atan2(-(x1 - x0), y1 - y0))))
    trees = []
    for (px, py, pr) in [(-90, 60, 30), (110, -20, 22), (40, 150, 26), (-150, 150, 20), (150, 140, 18)]:
        avoid.append((px, py, pr))
        for i in range(int(pr * 1.2)):
            a, r = rnd.uniform(0, 6.28), pr * math.sqrt(rnd.random())
            trees.append(k.sphere(f"t{i}", rnd.uniform(3, 6), (px + r * math.cos(a), py + r * math.sin(a), 3), tree_m, seg=8,
                                  scale=(1, 1, 0.7)))
    for i in range(140):   # street trees
        trees.append(k.sphere(f"st{i}", rnd.uniform(2.5, 4.5), (rnd.uniform(-220, 220), rnd.uniform(-130, 210), 3), tree_m, seg=8,
                              scale=(1, 1, 0.7)))
    k.tag(k.join(trees, "town_trees"), "town")

    terra = k.mat_noise("terracotta", (0.62, 0.27, 0.12), (0.78, 0.42, 0.2), scale=0.5, rough=0.85)
    sand = k.mat_noise("sandstone", (0.6, 0.43, 0.2), (0.74, 0.56, 0.3), scale=0.5, rough=0.85)
    t1 = k.city_blocks((0, 40), (225, 170), n=1500, h=(3, 8), m=terra, seed=1, avoid=avoid, name="townA")
    t2 = k.city_blocks((0, 40), (225, 170), n=1500, h=(3, 10), m=sand, seed=2, avoid=avoid, name="townB")
    k.tag(t1, "town"); k.tag(t2, "town")

    # fort wall with corner towers
    wm = k.mat("wall", (0.7, 0.55, 0.38), rough=0.85)
    W, H, cy = 240, 185, 40
    parts = [k.box("wn", (2 * W, 4, 9), (0, cy + H, 4.5), wm), k.box("ws", (2 * W, 4, 9), (0, cy - H, 4.5), wm),
             k.box("we", (4, 2 * H, 9), (W, cy, 4.5), wm), k.box("ww", (4, 2 * H, 9), (-W, cy, 4.5), wm)]
    for sx in (-W, W):
        for sy in (cy - H, cy + H):
            parts.append(k.cyl("tower", 7, 14, (sx, sy, 0), wm, seg=12))
    k.tag(k.join(parts, "wall"), "wall")

    # hero in freefall in the near foreground (parallax layer)
    cam = (30, -190, 240)
    h = k.hero("arjuna", (31.5, -184, 233.3), face=200, pose_name="arms_raised", scale=1.0)
    h.rig.rotation_euler.x = math.radians(-65)
    k.camera(cam, (0, 40, 0), lens=24, roll=-8)
    k.post(mist=(260, 600, (0.78, 0.86, 1.0), 0.35), posterize=10, ink=0.8, saturation=1.2, contrast=6)
