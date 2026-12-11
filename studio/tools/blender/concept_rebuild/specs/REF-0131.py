"""REF-0131 (reel rebuild, 9:16) The ruined arcade of old Khandavaprastha: a symmetrical corridor of sunlit, overgrown
limestone arches seen from low eye level, ferns and grass in the cracks, broken columns, a lone Arjuna walking the
nave toward the light; crisp sky blue above, sun bloom through the arches."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Sunlit Ruined Arcade of Khandavaprastha"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Symmetrical corridor of ruined stone arches", src="start_beats 003-007 / camera_angle", tags=["arcade"], min=0.2),
    dict(item="Overgrowth: ferns, grass and vines on the ruins", src="atmosphere / start_beats", tags=["plants"], min=0.03),
    dict(item="Broken columns and fallen blocks", src="blender_tasks / atmosphere", tags=["rubble"], min=0.01),
    dict(item="Lone figure in the nave for scale", src="mahabharata_application (ruins)", tags=["arjuna"], min=0.003, where="center"),
    dict(item="Low-to-eye-level symmetrical corridor view", src="camera_angle", cam=dict(z_max=1.8, lens_max=30)),
    dict(item="Crisp sunlit Lumen-style daylight, sun bloom in the arches; limestone beige and sky blue", src="lighting / palette / vfx", visual=True),
    dict(item="Photoreal UE5-style lookdev of sun-drenched ancient grandeur", src="art_style / atmosphere", visual=True),
]
VISUAL = {5: "partial: crisp blue sky, sunlit beige limestone pillars with hard raking shadows and a soft sun bloom at the right; the paving over-exposes to a pale near-white sheet and the lower half reads flat",
          6: "partial: clean symmetrical sunlit arcade with vines, ferns and rubble, but the thin pointed kit arches read like a pergola rather than heavy classical masonry and the stone lacks UE5-level surface detail"}


def build(k):
    import bpy
    from mathutils import Vector
    rnd = random.Random(131)
    k.render_setup(samples=20, style="photoreal", exposure=-0.3)
    k.world_sky(zenith=(0.18, 0.4, 0.8), horizon=(0.75, 0.85, 0.95), ground=(0.4, 0.36, 0.3), strength=1.2,
                sun_dir=(0.35, 1.0, 0.5), sun_color=(1.0, 0.9, 0.7), sun_glow=2.0, glow_size=0.01)
    k.sun(azimuth=200, elevation=38, color=(1.0, 0.92, 0.78), strength=5.0, angle=1.0)
    k.ground(size=400, c1=(0.35, 0.33, 0.22), c2=(0.48, 0.43, 0.3), scale=0.6, bump=0.4)
    lime = k.mat_noise("lime_m", (0.78, 0.68, 0.52), (0.58, 0.5, 0.38), scale=1.2, rough=0.8, bump=0.5)
    gm0 = k.mat("grass0_m", (0.22, 0.32, 0.08), 0.8)
    fm0 = k.mat("fern0_m", (0.16, 0.32, 0.08), 0.7)
    moss = k.mat_noise("moss_m", (0.18, 0.28, 0.08), (0.3, 0.38, 0.12), scale=3, rough=0.9, bump=0.3)
    H = k.hall(length=45, width=9, h=6, spacing=4.5, m=lime, wall_m=lime, arches=True, back_wall=False, roof=False, name="arcade")
    for o in H:
        # ruin: drop some cross arches, break a few pillars
        if "_x" in o.name and rnd.random() < 0.3:
            bpy.data.objects.remove(o, do_unlink=True); continue
        k.tag(o, "arcade")
    # paving
    k.tag(k.box("paving", (10, 60, 0.2), (0, 20, -0.05), k.mat_noise("pave_m", (0.42, 0.35, 0.24), (0.24, 0.2, 0.14), scale=3.0, bump=0.8)), "arcade")
    # low ruined outer walls, grass in the paving cracks, a fallen drum and ferns in the foreground
    for sx in (-1, 1):
        k.tag(k.box(f"rwall{sx}", (0.8, 48, 3.2), (sx * 7.0, 20, 1.6), lime), "arcade")
    k.tag(k.grass((0, 10), (3.5, 16), n=1500, h=(0.05, 0.2), m=gm0, seed=9, name="crackgrass"), "plants")
    k.tag(k.cyl("fallen_drum", 0.4, 0.9, (-2.2, 1.5, 0.4), lime, seg=14, rot=(0, 90, 20)), "rubble")
    for i, (x, y) in enumerate([(-2.3, -1.8), (2.2, -1.5), (1.3, -2.2)]):
        k.tag(k.fern_card((x, y, 0), size=1.3, m=fm0, rot=(0, 0, 40 * i), seed=20 + i, name=f"fgfern{i}"), "plants")
    # broken columns and fallen blocks
    for i, (x, y) in enumerate([(-2.8, 7), (3.0, 14), (-3.5, 20), (2.2, 27)]):
        k.tag(k.cyl(f"stump{i}", 0.45, rnd.uniform(0.6, 1.8), (x, y, 0), lime, seg=14), "rubble")
        k.tag(k.box(f"block{i}", (rnd.uniform(0.6, 1.2), rnd.uniform(0.5, 0.9), 0.5), (x + rnd.uniform(-0.8, 0.8), y + 1.0, 0.25), lime,
                    rot=(0, 0, rnd.uniform(0, 60))), "rubble")
    # overgrowth: grass strips along the walls, ferns, hanging vines from the arches
    gm = k.mat("grass_m", (0.25, 0.35, 0.1), 0.8)
    for sx in (-1, 1):
        k.tag(k.grass((sx * 4.0, 18), (1.5, 26), n=6000, h=(0.2, 0.6), m=gm, seed=2 + sx, name=f"grass{sx}"), "plants")
    fm = k.mat("fern_m", (0.2, 0.38, 0.1), 0.7)
    for i in range(16):
        sx = 1 if i % 2 else -1
        k.tag(k.fern_card((sx * rnd.uniform(3.2, 4.4), rnd.uniform(-1, 30), 0), size=rnd.uniform(1.0, 2.0), m=fm, rot=(0, 0, rnd.uniform(0, 360)),
                          seed=i, name=f"fern{i}"), "plants")
    for i in range(14):
        sx = 1 if i % 2 else -1
        y = (i // 2) * 4.5 + rnd.uniform(-1, 1)
        pts = [(sx * 4.5 + rnd.uniform(-0.3, 0.3), y, 8.0 - j * 0.6) for j in range(rnd.randint(4, 8))]
        k.tag(k.ribbon(f"vine{i}", pts, [0.35] * len(pts), moss, up=(0, 1, 0)), "plants")
    # lone Arjuna walking away down the nave
    k.hero("arjuna", (0.3, 7.5, 0.05), face=180, pose_name="stand")
    # dust motes in sun shafts
    k.tag(k.motes((0, 10, 2), (3, 8, 2), n=200, r=(0.01, 0.02), color=(1.0, 0.92, 0.75), strength=5, seed=5, name="motes"), "motes")
    k.camera((0, -4.0, 1.4), (0, 30, 3.0), lens=22)
    k.post(mist=(25, 120, (0.8, 0.86, 0.95), 0.35), bloom=0.5, vignette=0.2, saturation=1.05, contrast=8)
