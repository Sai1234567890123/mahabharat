"""REF-0197 (reel: Blender viewport build of a stylized forest-glade diorama that snaps to a golden volumetric render:
pines, mossy angular rocks, pink/purple spires, logs, grass, a turquoise pool and a resting figure by a mossy rock
shrine) as a Mahabharata frame: Krishna resting in a Vanavasa hermitage glade by a Yamuna-fed pool. Elevated
three-quarter diorama view into the clearing ringed by dark pines and an outer boulder ring, warm golden sunbeams
cutting diagonally through the canopy onto the pool, light mist over the water, tiny crimson wildflowers. Krishna is
the one rig (hue-shifted toward blue); everything else is kit primitives. 9:16."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Krishna resting in the forest glade by the pool"
TARGET_CELL = None
CHECKLIST = [
    # min 0.0025: a seated figure in a wide establishing diorama is small in frame
    dict(item="Resting figure (Krishna) by the rock shrine", src="end_beats / mahabharata_application", tags=["krishna"],
         min=0.0025),
    dict(item="Clear turquoise pool in the clearing", src="end_beats / palette", tags=["pool"], min=0.02),
    dict(item="Mossy angular rock shrine and outer boulder ring", src="start_beats / end_beats", tags=["shrine", "boulders"],
         min=0.008),
    dict(item="Dark pine trees ringing the glade", src="middle_beats / lighting", tags=["pines"], min=0.12),
    dict(item="Stylized pink/purple spires and fallen logs", src="middle_beats", tags=["spires", "logs"], min=0.003),
    dict(item="Tiny crimson wildflower pops", src="palette / blender_tasks", tags=["flowers"], min=0.0008),
    dict(item="Elevated three-quarter diorama angle", src="camera_angle / shot_scale", cam=dict(z_min=5, pitch_max=-12)),
    dict(item="Warm golden sunbeams cutting diagonally through dark pines onto the sunlit pool, light mist; emerald, "
              "gold, olive, teal", src="lighting / palette / vfx_elements", visual=True),
]
VISUAL = {
    7: "partial: soft golden diagonal shafts fall through the dark pine canopy onto the clear teal pool with motes, "
       "faint mist and crimson flower pops on mossy olive ground, Krishna now reads seated by the pool rim; the glade "
       "stays olive-yellow rather than bright golden-hour, the pine crowns crop off at the top (canopy underside and a "
       "pale far meadow show instead of sky) and the foreground boulders are plain blobs",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as a1
    import _agent2 as a2   # registers the "seated" pose
    import _agent3 as a3
    import _agent4 as a4
    import _agent5 as a5
    rnd = random.Random(197)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    sun_dir = Vector((-0.55, 0.7, 0.45)).normalized()
    k.world_sky(zenith=(0.25, 0.4, 0.6), horizon=(0.95, 0.78, 0.5), ground=(0.2, 0.2, 0.1), strength=1.0,
                sun_dir=sun_dir, sun_color=(1.0, 0.8, 0.5), sun_glow=1.0, glow_size=0.008)
    k.sun(azimuth=215, elevation=32, color=(1.0, 0.8, 0.5), strength=6.0)
    cam = (6.5, -11.0, 8.5)

    # ---------------------------------------------------------------- clearing ground (low mound)
    gm = k.mat_noise("glade", (0.16, 0.2, 0.05), (0.3, 0.3, 0.09), scale=0.4, rough=0.9, bump=0.3)
    g = a5.terrain(k, "ground", (80, 80), (0, 0, -0.3), gm, res=120,
                   hills=((0, 3, 0.6, 9), (-12, 14, 2.5, 8), (12, 16, 2.0, 9), (2, 3, -0.9, 3.4)), noise=0.2,
                   noise_scale=0.25, seed=3)
    k.tag(g, "ground")
    grass_m = k.mat("glade_grass", (0.18, 0.3, 0.06), rough=0.8)
    for i, (c, e, n) in enumerate((((0, -2.6), (8, 2.0), 3000), ((-6.2, 4), (2.4, 5), 2000), ((8.2, 4.5), (2.2, 5), 2000),
                                   ((0, 9.6), (6, 1.4), 1500))):
        gr = k.grass(c, e, n=n, h=(0.15, 0.4), m=grass_m, seed=2 + i, name=f"grass{i}")
        k.tag(gr, "grass")

    # ---------------------------------------------------------------- turquoise pool
    water = k.mat("pool_m", (0.03, 0.42, 0.42), rough=0.06, spec=0.6)
    pool = k.disc("pool", 2.6, (2.0, 3.0, -0.12), water, seg=48)
    pool.scale = (1.45, 1.0, 1.0)
    k.tag(pool, "pool")
    deep = k.disc("pool_deep", 1.6, (2.2, 3.2, -0.11), k.mat("pool_deep_m", (0.01, 0.2, 0.28), rough=0.05, spec=0.6),
                  seg=40)
    deep.scale = (1.4, 1.0, 1.0)
    k.tag(deep, "pool")
    mist_m = a5.mist_card_mat("pool_mist", color=(1.0, 0.92, 0.75), alpha=0.35, strength=0.8, scale=0.2)
    pm = a5.flat_panel(k, "mist_pool", 9, 1.6, (2.0, 3.0, 0.6), cam, mist_m)
    pm.visible_shadow = False
    k.tag(pm, "mist")

    # ---------------------------------------------------------------- mossy rock shrine + rim rocks
    rock = k.mat_noise("mossrock", (0.22, 0.24, 0.2), (0.12, 0.24, 0.05), scale=1.5, rough=0.85, bump=0.6)
    S = [a3.crag(k, (-2.6, 5.4, 0.0), (1.4, 1.2, 2.6), rock, seed=4, strength=0.18, size=0.5, name="shrine_rock"),
         a3.crag(k, (-1.4, 6.2, 0.0), (1.0, 0.9, 1.6), rock, seed=5, strength=0.2, size=0.5, name="shrine_rock2")]
    stone = k.mat("shrine_stone", (0.4, 0.38, 0.33), rough=0.8)
    S += [k.box("shrine_plinth", (0.9, 0.9, 0.35), (-1.9, 4.6, 0.25), stone),
          k.cyl("shrine_lingam", 0.18, 0.5, (-1.9, 4.6, 0.42), stone, seg=16)]
    S += a3.rocks(k, (2.0, 3.0, 0.0), (3.8, 2.6), 9, r=(0.25, 0.55), m=rock, seed=6, name="pool_rim")
    for o in S:
        k.tag(o, "shrine")
    boulders = []
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.1, 0.1)
        rr = rnd.uniform(0.6, 1.2)
        boulders += a3.rocks(k, (math.cos(a) * 8.5, 3 + math.sin(a) * 7.5, 0.0), (0.2, 0.2), 1, r=(rr, rr), m=rock,
                             seed=20 + i, name=f"ring{i}_")
    for o in boulders:
        k.tag(o, "boulders")

    # ---------------------------------------------------------------- pines around the glade
    bark = k.mat("bark", (0.12, 0.07, 0.04), rough=0.9)
    needle = k.mat_noise("needles", (0.02, 0.08, 0.03), (0.04, 0.14, 0.05), scale=3.0, rough=0.85, bump=0.4)
    PN = []
    for i in range(30):
        a = 2 * math.pi * i / 30 + rnd.uniform(-0.08, 0.08)
        rad = rnd.uniform(10, 15)
        x, y = math.cos(a) * rad * 1.1, 3 + math.sin(a) * rad
        if y < -4 and x > -2:      # keep the near-right side open toward the camera
            continue
        h = rnd.uniform(11, 17)
        PN.append(a3.pine(k, (x, y, -0.2), h=h, r=h * 0.2, bark=bark, needle=needle, seed=i, name=f"pine{i}", tiers=7))
    for i in range(10):
        x, y = rnd.uniform(-22, 22), rnd.uniform(16, 28)
        h = rnd.uniform(13, 19)
        PN.append(a3.pine(k, (x, y, 0), h=h, r=h * 0.2, bark=bark, needle=needle, seed=40 + i, name=f"pine_b{i}", tiers=7))
    for o in PN:
        k.tag(o, "pines")

    # ---------------------------------------------------------------- pink/purple stylized spires, fallen logs
    spm = k.mat_noise("spire_m", (0.6, 0.3, 0.5), (0.42, 0.24, 0.55), scale=2.0, rough=0.6, bump=0.3)
    SP = []
    for i, (x, y, h, r) in enumerate(((-5.5, 7.5, 5.0, 0.65), (-4.6, 8.4, 3.4, 0.5), (-6.4, 8.2, 2.5, 0.45),
                                      (6.5, 9.0, 4.0, 0.6), (7.3, 8.1, 2.6, 0.45))):
        SP.append(k.cyl(f"spire{i}", r, h, (x, y, -0.1), spm, seg=5, r2=0.03, smooth=False))
    for o in SP:
        k.tag(o, "spires")
    logm = k.mat_noise("log_m", (0.2, 0.12, 0.06), (0.12, 0.08, 0.04), scale=4.0, rough=0.9, bump=0.5)
    L = [k.cyl("log0", 0.28, 3.2, (0, 0, 0), logm, seg=12), k.cyl("log1", 0.22, 2.4, (0, 0, 0), logm, seg=12)]
    L[0].location = (4.8, 0.2, 0.25); L[0].rotation_euler = (0, math.radians(90), math.radians(30))
    L[1].location = (-4.5, 1.0, 0.2); L[1].rotation_euler = (0, math.radians(90), math.radians(-50))
    for o in L:
        k.tag(o, "logs")

    # ---------------------------------------------------------------- crimson wildflowers
    fm = k.mat("flower_m", (0.75, 0.04, 0.05), rough=0.6, emit=(0.6, 0.03, 0.03), emit_strength=0.4)
    for i, (c, e) in enumerate((((0, -2.6), (7, 1.8)), ((-6.0, 4), (2.2, 4.5)), ((8.0, 4.5), (2.0, 4.5)))):
        fl = a4.flower_meadow(k, c, e, 110, fm, r=(0.07, 0.12), seed=4 + i, name=f"flowers{i}")
        k.tag(fl, "flowers")

    # ---------------------------------------------------------------- Krishna resting on a rock by the shrine
    seat = a3.crag(k, (-1.2, 1.25, 0.0), (0.55, 0.45, 0.5), rock, seed=8, strength=0.1, size=0.5, name="seat_rock")
    k.tag(seat, "shrine")
    h = k.hero("krishna", (-1.2, 0.8, 0.0), face=-35, pose_name="seated", tag_name="krishna")
    a1.tint_hero(h, (0.15, 0.3, 0.7), fac=0.35, blend="COLOR")
    kl = k.light("POINT", (0.2, -0.6, 2.2), color=(1.0, 0.82, 0.55), energy=120, size=0.4)
    kl.visible_camera = False
    kl.visible_glossy = False

    # ---------------------------------------------------------------- diagonal god rays through the canopy
    # soft diagonal shafts: long edge-faded mist cards facing the camera, rolled to fall from upper left
    from mathutils import Quaternion
    ray_m = a5.mist_card_mat("rays_m", color=(1.0, 0.84, 0.55), alpha=0.2, strength=0.9, scale=0.15)
    for i in range(5):
        c = Vector((-2.5 + i * 1.6 + rnd.uniform(-0.4, 0.4), 5.0 + rnd.uniform(-1.5, 1.5), 5.0))
        r = k.plane(f"ray{i}", rnd.uniform(0.8, 1.6), 12, (0, 0, 0), ray_m)
        r.location = c
        q = (Vector(cam) - c).to_track_quat("Z", "Y")
        r.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(-32))).to_euler()
        r.visible_shadow = False
        k.tag(r, "rays")
    k.motes((1, 3, 2.5), (6, 5, 2.5), n=160, r=(0.015, 0.035), color=(1.0, 0.85, 0.5), strength=5, seed=2, name="motes")

    k.camera(cam, (-0.5, 2.4, 0.6), lens=40)
    k.post(mist=(25, 80, (0.85, 0.72, 0.5), 0.25), bloom=0.4, kuwahara=4, vignette=0.25, saturation=1.1, contrast=8)
