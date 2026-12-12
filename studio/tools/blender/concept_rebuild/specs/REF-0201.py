"""REF-0201 (reel: contemplative UE5 showcase of an overgrown ruin world, opening and closing on a sunlit valley of
ruined towers and waterfalls framed from inside a dark mossy cave mouth) as a Mahabharata frame: the Naimisharanya
forest ruins after Kurukshetra, "where the swords rest". Eye-level from inside a mossy cave mouth looking out over a
misty valley of broken cylindrical sandstone temple towers, a vine-draped carved stone dome, forest canopy and
waterfalls off slate-blue cliffs, with a deer silhouette (primitive) on the cave lip lower right. 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Overgrown Naimisharanya ruins seen from a mossy cave mouth"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark mossy cave mouth framing the vista", src="start_beats / camera_angle", tags=["cave"], min=0.2),
    dict(item="Cylindrical ruined sandstone towers in the valley", src="middle_beats / blender_tasks", tags=["towers"],
         min=0.02),
    dict(item="Waterfalls falling off the valley cliffs", src="start_beats / vfx_elements", tags=["falls"], min=0.003),
    dict(item="Vine-draped carved stone dome", src="start_beats / blender_tasks", tags=["dome"], min=0.006),
    dict(item="Lush forest canopy reclaiming the valley", src="art_style / atmosphere", tags=["canopy"], min=0.03),
    dict(item="Animal silhouette in the lower-right brush", src="end_beats", tags=["animal"], min=0.001, where="bottom"),
    dict(item="Crisp daylight with warm bounce on mossy stone and soft rising valley mist", src="lighting / vfx_elements",
         visual=True),
    dict(item="Warm sandstone ochre, deep moss green, misty slate-blue peaks, clear daylight sky blue", src="palette",
         visual=True),
]
VISUAL = {
    6: "partial: crisp daylight on the valley with pale rising mist bands between the towers and a warm bounce lifting the mossy cave walls; the canopy is faceted low-poly blobs, the waterfalls are faint thin streaks and there are no dappled shafts",
    7: "pass: sandstone-ochre towers and dome, deep moss-green cave and canopy, misty slate-blue peaks and a clear blue sky; the lip grass is a too-saturated green patch",
}


def cave_frame(k, name, center, hole, outer, m, seed=0, rings=14, seg=72, depth=1.6):
    """rock wall facing -Y with an irregular elliptical hole; hole=(rx, rz), outer = radius of the outer edge"""
    import bmesh
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    cx, cy, cz = center
    bm = bmesh.new()
    V = []
    for j in range(rings + 1):
        t = j / rings
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            wob = 1 + 0.12 * math.sin(3 * a + ph[0]) + 0.07 * math.sin(7 * a + ph[1]) + 0.04 * math.sin(13 * a + ph[2])
            rx = hole[0] * wob * (1 - t) + outer * t
            rz = hole[1] * wob * (1 - t) + outer * t
            x = cx + rx * math.cos(a)
            z = cz + rz * math.sin(a)
            # lip pushes outward (+Y) near the hole, wall bulges toward camera further out
            y = cy + depth * (1 - t) ** 2 - 1.2 * t * (1 - t) + rnd.uniform(-0.15, 0.15) * (1 - t * 0.5)
            row.append(bm.verts.new((x, y, z)))
        V.append(row)
    for j in range(rings):
        for i in range(seg):
            i2 = (i + 1) % seg
            bm.faces.new((V[j][i], V[j][i2], V[j + 1][i2], V[j + 1][i]))
    o = k.mesh_obj(name, bm, m, smooth=True)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    k.displace(o, 0.35, 0.8, seed)
    return o


def ruined_tower(k, name, loc, r, h, m, m_moss, seed=0):
    """cylindrical temple tower: drum stack with string courses and a broken, stepped top"""
    rnd = random.Random(seed)
    x, y, z = loc
    P = [k.cyl(name + "_base", r * 1.15, h * 0.12, (x, y, z), m, seg=28)]
    P.append(k.cyl(name + "_shaft", r, h * 0.7, (x, y, z + h * 0.12), m, seg=28, r2=r * 0.92))
    for i in range(4):
        P.append(k.torus(name + f"_band{i}", r * (1.0 - 0.02 * i) + 0.15, 0.22, (x, y, z + h * (0.2 + 0.16 * i)), m, seg=40,
                         minor=6))
    # broken top: a ring of uneven stubs
    for i in range(6):
        a = 2 * math.pi * i / 6 + rnd.uniform(-0.3, 0.3)
        hh = h * (0.03 + 0.3 * max(0.0, math.cos(a - 1.0)) ** 2) * rnd.uniform(0.6, 1.1)
        P.append(k.box(name + f"_stub{i}", (r * 1.0, r * 0.4, hh), (x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78,
                                                                       z + h * 0.82 + hh / 2), m, rot=(0, 0, math.degrees(a))))
    t = k.join(P, name)
    moss = k.sphere(name + "_moss", 1.0, (x, y, z + h * 0.83), m_moss, seg=16, scale=(r * 0.95, r * 0.95, r * 0.25))
    return [t, moss]


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent3 as a3
    import _agent4 as a4
    import _agent5 as a5
    rnd = random.Random(201)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    sun_dir = Vector((-0.35, 0.8, 0.55)).normalized()
    k.world_sky(zenith=(0.12, 0.32, 0.72), horizon=(0.68, 0.78, 0.88), ground=(0.2, 0.22, 0.18), strength=1.0,
                sun_dir=sun_dir, sun_color=(1.0, 0.92, 0.78), sun_glow=1.0, glow_size=0.006)
    k.sun(azimuth=155, elevation=35, color=(1.0, 0.9, 0.74), strength=4.0)
    cam = (0.0, -5.0, 3.2)

    # ---------------------------------------------------------------- cave mouth + floor
    cave_m = k.mat_noise("cave_rock", (0.035, 0.03, 0.022), (0.05, 0.08, 0.03), scale=1.2, rough=0.9, bump=0.9)
    cf = cave_frame(k, "cave", (0.15, -1.6, 1.6), (1.7, 2.8), 13.0, cave_m, seed=4)
    floor_m = k.mat_noise("cave_floor", (0.04, 0.035, 0.025), (0.07, 0.09, 0.035), scale=1.5, rough=0.9, bump=0.7)
    fl = a5.terrain(k, "cave_floor", (16, 10), (0, -3.5, -0.8), floor_m, res=60,
                    hills=((-5, 0, 1.0, 2.5), (5, 1, 0.8, 2.5), (0, -4, 0.3, 4)), noise=0.25, noise_scale=0.5, seed=2)
    for o in (cf, fl):
        k.tag(o, "cave")
    # moss and ferns on the lip
    fern_m = k.mat("lip_fern", (0.08, 0.2, 0.04), rough=0.8)
    lipg = k.grass((-0.6, 0.6), (1.2, 0.8), n=1200, h=(0.1, 0.3), m=fern_m, seed=3, name="lip_grass")
    k.tag(lipg, "cave")

    # ---------------------------------------------------------------- valley floor, cliffs, peaks
    valley_m = k.mat_noise("valley", (0.12, 0.16, 0.06), (0.22, 0.2, 0.1), scale=0.05, rough=0.9, bump=0.3)
    vt = a5.terrain(k, "valley", (300, 420), (0, 210, -22), valley_m, res=120,
                    hills=((-90, 40, 40, 45), (95, 60, 50, 45), (-30, -150, 8, 30), (20, -120, 6, 25)),
                    noise=3.0, noise_scale=0.04, seed=6)
    k.tag(vt, "terrain")
    cliff_m = k.mat_noise("cliff", (0.32, 0.36, 0.42), (0.45, 0.4, 0.32), scale=0.08, rough=0.9, bump=0.6)
    CR = [a3.crag(k, (-55, 170, -22), (30, 22, 75), cliff_m, seed=8, strength=0.15, size=0.3, name="cliff_l"),
          a3.crag(k, (60, 190, -22), (35, 25, 85), cliff_m, seed=9, strength=0.15, size=0.3, name="cliff_r")]
    for o in CR:
        k.tag(o, "terrain")
    peak_m = k.mat("peaks", (0.36, 0.44, 0.56), rough=1.0)
    pk = k.mountains((0, 420), 520, 170, depth=30, m=peak_m, seed=3, name="mountains")
    pk.location.z = -22
    k.tag(pk, "mountains")

    # ---------------------------------------------------------------- waterfalls off the cliffs
    water = k.mat("falls_m", (0.85, 0.9, 0.95), rough=0.3, emit=(0.8, 0.86, 0.92), emit_strength=1.2)
    F = [a3.waterfall(k, (-34, 160, 38), -18, 8.0, water, n=6, seed=1, name="falls_l"),
         a3.waterfall(k, (36, 175, 48), -18, 11.0, water, n=7, seed=2, name="falls_r"),
         a3.waterfall(k, (-24, 168, 18), -18, 5.0, water, n=5, seed=3, name="falls_l2")]
    for o in F:
        k.tag(o, "falls")

    # ---------------------------------------------------------------- ruined towers
    sand = k.mat_noise("sandstone", (0.5, 0.33, 0.16), (0.36, 0.3, 0.17), scale=0.6, rough=0.85, bump=0.6)
    moss = k.mat_noise("moss", (0.06, 0.14, 0.03), (0.12, 0.22, 0.05), scale=2.0, rough=0.9, bump=0.5)
    T = []
    for i, (x, y, r, h) in enumerate(((10, 70, 4.2, 38), (-7, 95, 3.6, 30), (24, 115, 4.8, 44), (-20, 130, 3.0, 26),
                                      (4, 140, 3.4, 34))):
        T += ruined_tower(k, f"tower{i}", (x, y, -22), r, h, sand, moss, seed=i)
    for o in T:
        k.tag(o, "towers")

    # ---------------------------------------------------------------- vine-draped dome on a knoll
    knoll = k.sphere("knoll", 1.0, (-9, 48, -22), valley_m, seg=24, scale=(14, 12, 9))
    k.tag(knoll, "terrain")
    Dm = [k.cyl("dome_drum", 5.0, 4.5, (-9, 48, -14.5), sand, seg=32),
          k.sphere("dome_cap", 5.2, (-9, 48, -10.0), sand, seg=32, scale=(1, 1, 0.85)),
          k.cyl("dome_finial", 0.6, 2.4, (-9, 48, -5.6), sand, seg=12, r2=0.1)]
    for i in range(8):
        a = 2 * math.pi * i / 8
        Dm.append(k.box(f"dome_rib{i}", (0.5, 0.5, 4.8), (-9 + math.cos(a) * 5.05, 48 + math.sin(a) * 5.05, -12.3), sand))
    vine_m = k.mat("vines", (0.05, 0.16, 0.03), rough=0.85)
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.1, 0.1)
        x0, y0 = -9 + math.cos(a) * 4.0, 48 + math.sin(a) * 4.0
        L = rnd.uniform(4, 8)
        pts = [(x0, y0, -7.2), (x0 + math.cos(a) * 1.5, y0 + math.sin(a) * 1.5, -9.0),
               (x0 + math.cos(a) * 1.9, y0 + math.sin(a) * 1.9, -9.0 - L)]
        Dm.append(k.ribbon(f"vine{i}", pts, [0.5, 0.45, 0.15], vine_m, up=(0, 0, 1)))
    Dm.append(k.sphere("dome_moss", 1.0, (-9, 48, -8.4), moss, seg=16, scale=(4.2, 4.2, 1.6)))
    for o in Dm:
        k.tag(o, "dome")

    # ---------------------------------------------------------------- forest canopy
    leaf = k.mat_noise("canopy_m", (0.05, 0.13, 0.03), (0.12, 0.22, 0.05), scale=1.5, rough=0.85, bump=0.4)
    cp = a1.canopy_blobs(k, (0, 100), (70, 90), 650, r=(3.0, 7.0), m=leaf, seed=7, name="canopy", z=-22,
                         avoid=[(10, 70, 6), (-7, 95, 5), (24, 115, 7), (-20, 130, 5), (4, 140, 5), (-9, 48, 9)])
    k.tag(cp, "canopy")

    # ---------------------------------------------------------------- rising valley mist
    mist_m = a5.mist_card_mat("mist_m", color=(0.85, 0.9, 0.95), alpha=0.45, strength=1.0, scale=0.05)
    for i, (y, w, hh, z) in enumerate(((60, 120, 10, -16), (100, 200, 16, -12), (150, 280, 22, -8), (260, 500, 50, 0))):
        f = a5.flat_panel(k, f"mist{i}", w, hh, (rnd.uniform(-5, 5), y, z), cam, mist_m)
        f.visible_shadow = False
        k.tag(f, "mist")

    # ---------------------------------------------------------------- deer silhouette on the lip, lower right
    deer_m = k.mat("deer_m", (0.035, 0.025, 0.018), rough=0.8)
    dr = a4.quadruped(k, (0.95, 1.0, -0.8), 0.55, deer_m, face=200, name="animal")
    for o in (dr if isinstance(dr, (list, tuple)) else [dr]):
        k.tag(o, "animal")

    # warm bounce into the cave mouth
    k.light("AREA", (0.0, -4.6, 4.3), color=(1.0, 0.8, 0.55), energy=300, size=3, target=(0, -1.5, -0.8))
    k.camera(cam, (0.4, 60, -16), lens=22)
    k.post(mist=(40, 300, (0.7, 0.78, 0.86), 0.35), bloom=0.2, vignette=0.2, saturation=1.05, contrast=6)
