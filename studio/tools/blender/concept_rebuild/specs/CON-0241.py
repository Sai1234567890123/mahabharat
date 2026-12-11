"""CON-0241 Mayasabha interior: sweeping carved-teak staircase, giant tusks and tiny visitors (Hastinapur)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Mayasabha Carved Teak Hall with Sweeping Staircase"
CHECKLIST = [
    dict(item="Sweeping carved wooden staircase with banisters crossing the frame", src="camera", tags=["staircase"], min=0.08),
    dict(item="Dense carved relief walls, niches and ornate archway", src="description / camera", tags=["carvings"], min=0.25),
    dict(item="Massive carved tusks rising for vertical scale", src="description", tags=["tusks"], min=0.015),
    dict(item="Tiny white-clad visitors for human scale", src="description / style palette", tags=["visitors"], min=0.0008),
    dict(item="Interior haze catching the grazing light", src="style vfx", tags=["haze"], min=0.3),
    dict(item="Elevated oblique camera tilting down across the stair", src="camera", cam=dict(z_min=5, pitch_max=-5)),
    dict(item="Moody chiaroscuro: diagonal skylight / tungsten spots on banisters, lower vaults in deep shadow", src="lighting", visual=True),
    dict(item="Aged teak umber, burnished walnut, honey-ochre highlights, espresso-black shadow", src="lighting palette", visual=True),
]
TARGET_CELL = (5, 4)
VISUAL = {6: "partial: warm grazing spots on banisters, ledges and tusks with near-black lower vault; diagonal skylight shaft not distinct in the haze",
          7: "pass: espresso-black shadow, teak umber, honey-ochre highlights; carving density far lower than the reel (figurines read as posts)"}


def build(k):
    import _agent4 as a4
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.008, 0.006), horizon=(0.01, 0.008, 0.006), strength=0.2)
    teak = k.mat_noise("teak", (0.05, 0.028, 0.015), (0.2, 0.11, 0.05), scale=14, rough=0.55, bump=1.0, detail=10)
    teak2 = k.mat_noise("walnut", (0.08, 0.045, 0.022), (0.3, 0.17, 0.07), scale=22, rough=0.45, bump=1.2, detail=10)
    rnd = random.Random(4)
    carv = []
    # back relief wall with ledges of figurines
    carv.append(k.box("backwall", (30, 1, 24), (0, 11, 12), teak))
    carv.append(k.box("floor", (30, 26, 0.3), (0, 0, -0.15), teak))
    carv.append(k.box("sidewall", (1, 26, 24), (-14, 0, 12), teak))
    parts = []
    for li, z in enumerate([2.5, 5.5, 8.5, 11.5, 14.5, 17.5]):
        carv.append(k.box(f"ledge{li}", (30, 1.6, 0.35), (0, 10.0, z), teak2))
        carv.append(k.box(f"canopy{li}", (30, 1.2, 0.25), (0, 10.2, z + 2.4), teak2))
        x = -13.5
        while x < 13.5:
            parts += a4.figurine(k, (x, 9.8, z + 0.18), rnd.uniform(1.6, 2.2), teak2, rnd, name=f"f{li}_{int(x * 10)}")
            x += rnd.uniform(0.9, 1.3)
    for j, x in enumerate(range(-13, 14, 3)):
        parts += a4.figurine(k, (-13.2, x * 0.9, 9.5 + (j % 3) * 3), 2.0, teak2, rnd, name=f"sf{j}")
    carv.append(k.join(parts, "relief"))
    # gallery balcony and pillars with pointed arches
    carv.append(k.box("gallery", (30, 4, 0.8), (0, 7.5, 7.6), teak2))
    for i, x in enumerate([-9, -3, 3, 9]):
        carv.append(k.pillar((x, 5.8, 0), h=16, r=0.55, m=teak2, bands=9, name=f"col{i}"))
    for i, (x0, x1) in enumerate([(-9, -3), (-3, 3), (3, 9)]):
        carv.append(k.arch((x0, 5.8, 16), (x1, 5.8, 16), 2.8, 0.6, m=teak2, name=f"arch{i}", pointed=0.5))
    for o in carv:
        k.tag(o, "carvings")
    # sweeping staircase rising diagonally to the gallery
    st = []
    N = 22
    pts_rail_a, pts_rail_b = [], []
    for i in range(N):
        t = i / (N - 1)
        ang = math.radians(-20 + 70 * t)
        c = Vector((-7 + 12 * t, 1.0 + 4.0 * t ** 1.4, 7.6 * t))
        d = Vector((math.cos(ang), math.sin(ang), 0))
        n = Vector((-d.y, d.x, 0))
        s = k.box(f"step{i}", (0.95, 4.2, 0.36), c - Vector((0, 0, 0.18)), teak2, rot=(0, 0, math.degrees(ang)))
        st.append(s)
        pts_rail_a.append(c - n * 2.1 + Vector((0, 0, 1.0)))
        pts_rail_b.append(c + n * 2.1 + Vector((0, 0, 1.0)))
        if i % 2 == 0:
            for side in (-1, 1):
                st.append(k.cyl(f"bal{i}_{side}", 0.09, 1.0, c + n * 2.1 * side, teak2, seg=8, r2=0.06))
    st.append(a4.tube(k, pts_rail_a, 0.16, 0.16, teak2, name="rail_a"))
    st.append(a4.tube(k, pts_rail_b, 0.16, 0.16, teak2, name="rail_b"))
    st.append(k.box("stair_under", (12, 3.2, 0.4), (-1, 3, 3.6), teak, rot=(0, -32, 20)))
    for o in st:
        k.tag(o, "staircase")
    # massive carved tusks
    ivory = k.mat_noise("tusk_wood", (0.18, 0.11, 0.06), (0.42, 0.28, 0.15), scale=10, rough=0.4, bump=0.8)
    for i, (b, h, sd) in enumerate([((-10.5, 4, 0), 15, 1), ((-4.5, 7.5, 7.6), 10, -1), ((10.5, 6, 0), 14, -1)]):
        k.tag(a4.tusk(k, b, h, ivory, curl=0.55, side=sd, r=0.7, name=f"tusk{i}"), "tusks")
    # tiny white-clad visitors on the stair and gallery
    white = k.mat("visitor_white", (0.85, 0.85, 0.82), rough=0.6)
    skin = k.mat("visitor_skin", (0.35, 0.2, 0.12), rough=0.5)
    for i, t in enumerate([0.15, 0.4, 0.62]):
        c = Vector((-7 + 12 * t, 1.0 + 4.0 * t ** 1.4, 7.6 * t))
        v = [k.cyl(f"vis{i}_b", 0.2, 1.45, c, white, seg=10, r2=0.16),
             k.sphere(f"vis{i}_h", 0.12, c + Vector((0, 0, 1.6)), skin, seg=10)]
        k.tag(k.join(v, f"visitor{i}"), "visitors")
    for i, x in enumerate([-2.0, 4.5]):
        c = Vector((x, 6.5, 8.0))
        v = [k.cyl(f"gv{i}_b", 0.2, 1.45, c, white, seg=10, r2=0.16),
             k.sphere(f"gv{i}_h", 0.12, c + Vector((0, 0, 1.6)), skin, seg=10)]
        k.tag(k.join(v, f"gvisitor{i}"), "visitors")
    # lighting: diagonal skylight from upper right + tungsten grazing spots; lower vault left dark
    k.light("SPOT", (16, -6, 26), color=(1.0, 0.85, 0.65), energy=90000, size=1.5, target=(-1, 5, 6), spot=30, blend=0.6)
    for p, tg in [((-6, -4, 14), (-5, 10, 12)), ((4, -6, 12), (2, 3, 5)), ((8, 2, 3), (6, 10, 16))]:
        k.light("SPOT", p, color=(1.0, 0.6, 0.3), energy=9000, size=0.3, target=tg, spot=28, blend=0.5)
    k.light("SPOT", (13, 7.5, 21), color=(1.0, 0.65, 0.35), energy=40000, size=0.5, target=(-6, 10, 9), spot=35, blend=0.6)
    k.light("SPOT", (-12, 7, 3), color=(1.0, 0.6, 0.3), energy=12000, size=0.5, target=(6, 10, 14), spot=30, blend=0.6)
    k.light("AREA", (0, -12, 10), color=(0.6, 0.45, 0.3), energy=400, size=10, target=(0, 6, 6))
    k.tag(k.volume_box((30, 26, 24), (0, 0, 12), density=0.012, color=(1.0, 0.85, 0.65)), "haze")
    k.camera((-9, -12, 11), (1.5, 8.0, 8.0), lens=26)
    k.post(bloom=0.3, bloom_threshold=1.0, vignette=0.45, contrast=12, tint=(1.0, 0.85, 0.65, 0.2))
