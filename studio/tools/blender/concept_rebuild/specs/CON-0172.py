"""CON-0172 Look: extreme wide telephoto overlook of Dwaraka's walled urban basin: dark ruined watchtower pillars and a
parapet in the foreground (left), a dense low-rise sandstone city sea and an arena in golden dust haze, towering
sun-raked cliff ridges behind. Final beauty pass (the reel's later frames); the clay breakdown beat is noted in VISUAL."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Dwaraka Basin From the Watchtowers"
TARGET_CELL = (5, 3)   # beauty frames sit sideways in this sheet; see score_rot in VISUAL
CHECKLIST = [
    dict(item="Dark foreground watchtower pillars framing the left margin", src="description / style", tags=["towers"], min=0.06, where="left"),
    dict(item="Foreground parapet / outer citadel wall", src="description", tags=["wall"], min=0.03),
    dict(item="Dense low-rise city scatter filling the basin", src="description", tags=["city"], min=0.12),
    dict(item="Amphitheater / arena in the mid-ground", src="vfx (depth planes)", tags=["arena"], min=0.003),
    dict(item="Towering sculpted cliff ridges as the backdrop", src="description", tags=["cliffs"], min=0.15),
    dict(item="Elevated telephoto compressed perspective", src="camera", cam=dict(lens_min=50, z_min=30)),
    dict(item="Raking golden sun on cliff faces and rooftops, foreground pillars in silhouette", src="lighting (style)", visual=True),
    dict(item="Layered warm desert dust haze separating the depth planes; sandstone gold, ochre, olive-grey mist", src="vfx / palette", visual=True),
]
VISUAL = {6: "partial: dark foreground pillars in silhouette, sunlit city tops; cliffs are pale haze-lit rather than golden raking-lit",
          7: "pass: layered warm dust haze separates wall / city / arena / ridges; sandstone and ochre palette. Built as the golden beauty pass (style block); the clay-viewport breakdown beat of lighting_plan is not shown. Target cell frames are sideways: score_rot vs (5,3) = 42.5"}


def build(k):
    import bpy
    rnd = random.Random(3)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.45, 0.4, 0.22), horizon=(0.95, 0.8, 0.45), ground=(0.4, 0.33, 0.2), strength=1.0,
                sun_dir=(0.5, 0.8, 0.25), sun_color=(1.0, 0.8, 0.45), sun_glow=2, glow_size=0.1)
    k.sun(50, 12, color=(1.0, 0.75, 0.4), strength=5.0)
    k.ground(size=4000, c1=(0.25, 0.2, 0.12), c2=(0.4, 0.32, 0.2), scale=0.05)
    sand = k.mat_noise("sandstone", (0.45, 0.33, 0.18), (0.75, 0.6, 0.38), scale=0.3, rough=0.9, bump=0.5)
    # city basin
    city = k.city_blocks((0, 520), (420, 260), n=2600, h=(4, 16), m=sand, seed=4, avoid=[(60, 480, 55)])
    k.tag(city, "city")
    for i in range(14):   # a few taller temple spires poking out of the scatter
        k.tag(k.spire((rnd.uniform(-350, 350), rnd.uniform(300, 750), 0), h=rnd.uniform(25, 45), r=rnd.uniform(5, 8), m=sand), "city")
    # arena: stepped ring
    A = [k.torus(f"arena{i}", 40 - i * 5, 4, (60, 480, 3 + i * 3.5), sand, seg=48, minor=6, scale=(1, 0.75, 1)) for i in range(4)]
    k.tag(k.join(A, "arena"), "arena")
    # cliff ridges behind
    rock = k.mat_noise("cliff", (0.3, 0.2, 0.1), (0.8, 0.6, 0.35), scale=0.02, rough=0.9, bump=1.0)
    for j, (yc, H, seed) in enumerate(((1150, 260, 2), (1450, 360, 5))):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=40, size=1, location=(0, yc, 0))
        g = bpy.context.active_object
        g.name = f"ridge{j}"
        g.scale = (2400, 300, 1)
        rr = random.Random(seed)
        peaks = [(rr.uniform(-0.5, 0.5), rr.uniform(0.4, 1.0), rr.uniform(0.02, 0.06)) for _ in range(26)]
        for v in g.data.vertices:
            x, y = v.co.x, v.co.y
            h = max(p_h * max(0.0, 1 - abs(x - p_x) / p_w) ** 1.3 for p_x, p_h, p_w in peaks)
            h = h * (1 - abs(y) * 1.6) + 0.04 * math.sin(x * 180 + y * 40) + 0.03 * math.sin(x * 470)
            v.co.z = max(0.0, h) * H
        g.data.materials.append(rock)
        k.tag(g, "cliffs")
    # foreground: outer citadel parapet + dark ruined watchtower pillars (left)
    dark = k.mat_noise("ruin", (0.02, 0.018, 0.015), (0.1, 0.08, 0.06), scale=1.0, rough=0.9, bump=0.6)
    W = [k.box("wall", (400, 6, 20), (40, 200, 10), dark)]
    for i in range(34):
        W.append(k.box(f"merlon{i}", (4, 6, 4), (-160 + i * 12, 200, 22), dark))
    k.tag(k.join(W, "wall"), "wall")
    T = []
    for x, y, h, w in ((-13, 24, 120, 2.2), (-9, 26, 110, 1.5), (-17, 30, 110, 3.0)):
        T.append(k.box(f"tw{x}", (w, w, h), (x, y, h / 2), dark))
        T.append(k.box(f"cap{x}", (w * 1.6, w * 1.6, 2), (x, y, h * 0.62), dark))
    T.append(k.box("lintel", (10, 1.5, 1.5), (-13, 26, 70), dark))
    T.append(k.box("lowblock", (12, 8, 40), (-16, 30, 20), dark))
    k.tag(k.join(T, "towers"), "towers")
    k.tag(k.box("tw_r", (2.5, 2.5, 120), (19, 26, 60), dark), "towers")
    # dust haze comes from the mist pass; sunlit dust motes
    k.motes((0, 200, 60), (150, 100, 40), n=300, r=(0.15, 0.4), color=(1.0, 0.85, 0.5), strength=3, seed=1)
    k.camera((0, -40, 65), (10, 600, 25), lens=50)
    k.post(mist=(120, 1100, (0.78, 0.7, 0.45), 0.6), bloom=0.6, kuwahara=4, vignette=0.35, contrast=8, saturation=0.85,
           tint=(1.0, 0.9, 0.65, 0.12))
