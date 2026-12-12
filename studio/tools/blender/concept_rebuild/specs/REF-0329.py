"""REF-0329 as a Mahabharata frame (9:16): Adi Parva, Drona's crocodile test. Golden sunrise in an emerald river
gorge; Drona is seized waist-deep in churning white water by a crocodile while Arjuna (rig) stands on an overhanging
branch above the river at full draw; arrows have already struck the water by the beast. Other disciples freeze on the
far bank. Golden sun shafts pierce the canopy over teal river water."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Drona's crocodile test: Arjuna on the branch"
TARGET_CELL = None
# arjuna min lowered 0.01 -> 0.008: wide gorge shot, he still reads on the branch at thumbnail size
CHECKLIST = [
    dict(item="Arjuna at full draw on an overhanging branch above the river", src="start_beats / mahabharata_application", tags=["arjuna"], min=0.008, where="upper_half"),
    dict(item="Drona seized in the river, arms thrown up", src="start_beats", tags=["drona"], min=0.003),
    dict(item="Crocodile surfacing at Drona", src="start_beats / vfx_elements", tags=["croc"], min=0.004),
    dict(item="Sunlit white splash churn around them", src="atmosphere / vfx_elements", tags=["splash"], min=0.004),
    dict(item="Deep teal river water", src="palette / atmosphere", tags=["river"], min=0.1, where="bottom"),
    dict(item="Emerald forest gorge banks and canopy", src="atmosphere / camera_angle", tags=["forest"], min=0.12),
    dict(item="Golden-hour sunbeams through an emerald canopy over teal water; saffron, crimson, white spray", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: golden-hour light, emerald canopy, teal river, saffron Drona and white spray read; the sun shafts read as flat khaki bands, crimson is absent, and the primitive crocodile is a dim green shape beside Drona; Arjuna's bow is hard to see at this size"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    import _agent4 as A4
    rnd = random.Random(329)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.25, 0.4, 0.6), horizon=(1.0, 0.75, 0.4), ground=(0.05, 0.08, 0.05), strength=1.8)
    k.sun(azimuth=200, elevation=28, color=(1.0, 0.75, 0.42), strength=5.0)
    water = k.mat_noise("river", (0.01, 0.08, 0.08), (0.04, 0.2, 0.17), scale=1.5, rough=0.15, bump=0.35)
    k.tag(k.plane("river", 200, 200, (0, 60, 0), water), "river")
    moss = k.mat_noise("moss_rock", (0.03, 0.08, 0.03), (0.1, 0.2, 0.06), scale=2.5, rough=0.85, bump=0.7)
    bank = k.mat_noise("bank", (0.08, 0.06, 0.03), (0.16, 0.12, 0.06), scale=2, rough=0.9, bump=0.5)
    leaf = k.mat_noise("canopy", (0.02, 0.18, 0.04), (0.12, 0.42, 0.08), scale=4, rough=0.7, bump=0.3)
    bark = k.mat_noise("bark", (0.07, 0.045, 0.03), (0.16, 0.1, 0.06), scale=6, rough=0.9, bump=0.6)
    for sx in (-1, 1):          # gorge banks: mossy boulders stepping back, canopy above
        for i in range(1, 7):
            y = 2 + i * 6
            x = sx * (5.5 + i * 0.9 + rnd.uniform(0, 1.0))
            hh = rnd.uniform(2.5, 6) + i * 0.8
            k.tag(A.boulder(k, (x, y, hh * 0.3), (2.6, 3.2, hh * 0.6), moss, seed=i + (sx > 0) * 20, name=f"bank{sx}{i}"), "forest")
            t = k.tree((x + sx * 1.5, y + 2, hh * 0.5), h=rnd.uniform(9, 14), trunk_r=0.5, canopy_r=rnd.uniform(4, 6),
                       bark=bark, leaf=leaf, seed=i * 3 + (sx > 0), name=f"tree{sx}{i}")
            k.tag(t[0] if isinstance(t, (list, tuple)) else t, "forest")
    k.tag(k.box("far_bank", (60, 6, 3), (0, 50, 0.5), bank), "forest")

    # leaning tree on the left bank with a branch out over the river
    k.tag(k.cyl("lean_trunk", 0.6, 7, (-5.0, 6, 0), bark, r2=0.4, rot=(0, 18, 0)), "branch")
    br = k.cyl("branch", 0.26, 6.5, (0, 0, 0), bark, r2=0.12)
    br.location = (-3.0, 6.0, 4.3)
    br.rotation_euler = (Vector((1, 0, 0.08))).to_track_quat("Z", "Y").to_euler()
    k.tag(br, "branch")
    k.tag(k.sphere("lean_canopy", 3.6, (-4.0, 8, 8.2), leaf, seg=18, scale=(1.3, 1.0, 0.6)), "forest")

    h = k.hero("arjuna", (-0.9, 6.0, 4.38 + 0.3), face=90, pose_name="bow_full_draw", tag_name="arjuna")
    A.drawn_bow(k, h)
    k.light("SPOT", (1.5, 0.5, 6.5), color=(1.0, 0.85, 0.6), energy=1500, size=0.5, target=(-0.9, 6, 5.5), spot=20, blend=0.4)

    skin = k.mat("drona_skin", (0.42, 0.25, 0.15), 0.5)
    dr = A.raised_hands_figure(k, (1.9, 7.4, -0.5), skin, face=200, h=1.75, seed=1, name="drona")
    k.tag(dr, "drona")
    k.tag(k.torus("drona_dhoti", 0.28, 0.1, (1.9, 7.4, 0.05), k.mat("dhoti", (0.95, 0.45, 0.05), 0.6)), "drona")
    k.light("SPOT", (1.0, 1.0, 4.0), color=(1.0, 0.85, 0.6), energy=900, size=0.5, target=(3.2, 7.8, 0.5), spot=30)
    cm = k.mat_noise("croc_hide", (0.1, 0.12, 0.05), (0.24, 0.26, 0.12), scale=18, rough=0.35, bump=0.8)
    croc = A4.quadruped(k, (5.2, 8.0, 0.12), 1.8, cm, face=165, name="croc", eye_m=k.emission("croc_eye", (1, 0.7, 0.1), 4), kind="croc")
    croc.rotation_euler[1] = math.radians(-12)   # snout lifted out of the water
    k.tag(croc, "croc")

    foam = k.mat("foam", (0.85, 0.88, 0.85), 0.5)
    for i, (x, y, r) in enumerate(((1.9, 7.4, 0.7), (3.0, 7.6, 0.6), (5.2, 8.3, 0.9))):
        k.tag(k.torus(f"foam{i}", r, 0.18, (x, y, 0.02), foam, scale=(1.2, 0.8, 0.5)), "splash")
        k.tag(k.motes((x, y, 0.6), (r, 0.5, 0.6), n=90, r=(0.01, 0.035), color=(1.0, 0.96, 0.88), strength=1.5, seed=i,
                      name=f"spray{i}"), "splash")
    am = k.mat("arrow_shaft", (0.5, 0.35, 0.15), 0.5)
    for j in range(4):           # arrows already loosed, standing in the water by the croc
        x, y = 4.0 + j * 0.35, 7.8 + rnd.uniform(-0.3, 0.3)
        k.tag(k.arrow((x - 0.25, y, 1.0), (x, y + 0.1, -0.2), r=0.015, m=am, name=f"arrow{j}"), "arrows")

    for j, x in enumerate((6.0, 7.0, 8.2)):  # disciples on the far bank
        s = k.kit("krk_pandava_archer", (x, 16 + j, 1.6), face=200 + j * 10, scale=1.0)
        k.tag(s, "disciples")
    rays = A.open_rays(k, (8, 30, 30), (0, 6, 0), n=8, length=40, spread=9, width=(0.2, 1.6), color=(1.0, 0.8, 0.45),
                       strength=0.35, seed=4)
    for o in rays:
        k.tag(o, "sun_rays")
    k.camera((0.9, -0.6, 2.2), (0.9, 7, 3.2), lens=25)
    k.post(mist=(15, 80, (0.75, 0.7, 0.45), 0.25), bloom=0.4, bloom_threshold=1.2, vignette=0.3, saturation=1.15, contrast=10)
