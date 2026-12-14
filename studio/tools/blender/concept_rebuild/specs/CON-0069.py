"""CON-0069 Mossy Fallen-Log Chase Diagonal: low Dutch-angle lateral dolly sliding alongside a huge mossy fallen log
separating a runner on top from giant Rakshasa danger prowling below. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Mossy Fallen-Log Chase Diagonal"
# runner min 0.012: the frame holds the 24 m log, the runner on top and the Rakshasa below
CHECKLIST = [
    dict(item="Huge mossy fallen tree trunk dividing the diagonal frame", src="description / assets", tags=["log"], min=0.12),
    dict(item="Agile runner sprinting along top of the fallen log", src="description / animation", tags=["runner"], min=0.012, where="upper_half"),
    dict(item="Giant teal Rakshasa with magenta hair lunging up from below the log", src="description / palette", tags=["monster"], min=0.05),
    dict(item="Dense jungle: fern scatter and mossy trunks behind", src="assets / atmosphere", tags=["ferns", "jungle"], min=0.03),
    dict(item="Low Dutch-angle lateral dolly camera", src="camera", cam=dict(lens_max=34, z_max=2.2)),
    dict(item="Dappled sunbeam gobo scatter and volumetric god-rays through misty canopy", src="lighting", visual=True),
    dict(item="Emerald jungle palette with warm ochre runner; breathless pursuit reads", src="palette / story", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: sun-dappled leaf-gobo pattern falls across the far foliage and the mossy log under a warm key, with layered green depth behind; the god-rays are too faint to read and the canopy blobs are faceted",
    6: "partial: emerald jungle palette with a lit runner in ochre-tinted costume sprinting on the diagonal mossy log and the teal Rakshasa with magenta hair lunging from below right, so the pursuit reads; the Rakshasa is a toy-like primitive build, the runner's stride is mild, and the background trunks read a little like bamboo",
}


def run_stride(h):
    import moves
    moves.run(h, 0.16)


def build(k):
    import math
    import random
    from mathutils import Vector
    import _agent1 as a1
    import _agent5 as a5
    k.POSES["run_stride"] = run_stride
    rnd = random.Random(69)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.22, 0.34, 0.16), horizon=(0.62, 0.62, 0.34), ground=(0.05, 0.08, 0.03), strength=0.9)
    k.sun(azimuth=-35, elevation=50, color=(1.0, 0.86, 0.55), strength=6.0, angle=1.0)
    fill = k.light("AREA", (-6.0, -14.0, 7.0), color=(0.75, 0.95, 0.6), energy=9000, size=12.0, target=(0.0, 4.0, 1.5))
    fill.visible_camera = False
    k.ground(c1=(0.05, 0.07, 0.03), c2=(0.12, 0.15, 0.06), scale=0.8)

    # huge mossy fallen trunk on a diagonal (near-left to far-right), resting on a boulder and its root flare
    log_m = a1.moss_top_mat("log_moss_bark", up=0.1, scale=1.6)
    yaw = math.degrees(math.atan2(11, 26))
    d = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))
    c0 = Vector((0, 4.0, 1.05))
    parts = [k.cyl("fallen_trunk", 1.15, 30.0, (0, 0, 0), log_m, seg=48, r2=0.85, rot=(0, 90, 0))]
    for i in range(7):     # broken branch stubs
        x = -12 + i * 4.0 + rnd.uniform(-0.6, 0.6)
        parts.append(k.cyl(f"stub{i}", 0.22, 0.5, (x, rnd.choice((-1, 1)) * 0.8, 0.5), log_m, seg=10, r2=0.17,
                           rot=(rnd.choice((-60, 60)), rnd.uniform(-20, 20), 0)))
    log = k.join(parts, "mossy_fallen_log")
    log.location = c0 - d * 13.0
    log.rotation_euler = (0, 0, math.radians(yaw))
    k.tag(log, "log")
    stone_m = k.mat_noise("boulder_m", (0.1, 0.11, 0.08), (0.22, 0.24, 0.16), scale=3.0, rough=0.9, bump=0.6)
    k.tag(a1.boulder(k, tuple(c0 + d * 8 + Vector((0, 0.5, -1.05))), (1.4, 1.4, 0.9), stone_m, seed=2), "log")

    # runner on top (ochre-tinted costume), sprinting toward camera-left away from the Rakshasa
    rp = c0 + d * -2.6
    h = k.hero("arjuna", (rp.x, rp.y, rp.z + 1.06), face=-90 + yaw, pose_name="run_stride", tag_name="runner")
    a1.tint_hero(h, (0.75, 0.48, 0.12), fac=0.45, blend="COLOR")

    # giant Rakshasa below on the near side, clawed hand sweeping up toward the runner
    mp = c0 + d * 3.2 + Vector((0, -2.2, -1.05))
    mon = a1.rakshasa(k, (mp.x, mp.y, -0.7), s=0.62, face=-35, name="prowler", reach=(-1.6, -1.0, 4.2))
    k.tag(mon, "monster")
    cam = Vector((-1.6, -3.6, 1.5))
    gap = (rp - cam).normalized()

    # jungle depth: mossy trunks behind the log, canopy above with a sun gap, mist layers
    trunk_m = a1.moss_top_mat("jungle_trunk", bark=((0.03, 0.028, 0.02), (0.08, 0.07, 0.05)),
                              moss=((0.05, 0.14, 0.04), (0.12, 0.26, 0.06)), up=-0.6, soft=0.6, scale=2.0)
    for i in range(44):
        x, y = rnd.uniform(-30, 30), rnd.uniform(13, 40)
        gx = cam.x + gap.x / gap.y * (y - cam.y)
        if abs(x - gx) < 3.5:       # keep a bright misty gap behind the runner
            continue
        r = rnd.uniform(0.35, 1.1)
        k.tag(k.cyl(f"jtrunk{i}", r, 34, (x, y, -0.5), trunk_m, seg=14, r2=r * 0.7,
                    rot=(rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0)), "jungle")
    leaf_m = k.mat_noise("canopy_leaf", (0.03, 0.09, 0.03), (0.08, 0.2, 0.05), scale=2.0, rough=0.8)
    cano = a1.canopy_blobs(k, (0, 24), (40, 18), 70, r=(3, 6), m=leaf_m, seed=69, avoid=[(-5, 16, 7)], z=19)
    cano.visible_shadow = False
    k.tag(cano, "jungle")
    far_m = k.mat_noise("far_leaf", (0.05, 0.15, 0.05), (0.12, 0.27, 0.08), scale=1.5, rough=0.85)
    g42 = cam.x + gap.x / gap.y * (42 - cam.y)
    for j, zz in enumerate((3.0, 10.0)):
        fw = a1.canopy_blobs(k, (0, 42 + 4 * j), (70, 6), 55, r=(4, 8), m=far_m, seed=169 + j, avoid=[(g42, 42 + 4 * j, 7)], z=zz,
                             name=f"far_foliage{j}")
        fw.visible_shadow = False
        k.tag(fw, "jungle")
    vine_m = k.mat("vine_m", (0.05, 0.12, 0.04), rough=0.8)
    for i in range(14):
        x, y = rnd.uniform(-14, 14), rnd.uniform(13, 22)
        if abs(x - (cam.x + gap.x / gap.y * (y - cam.y))) < 3.0:
            continue
        k.tag(k.cyl(f"vine{i}", 0.05, 20, (x, y, 4), vine_m, seg=6), "jungle")
    fern_m = k.mat("chase_fern_m", (0.07, 0.2, 0.05), rough=0.78)
    k.tag(k.grass((0.0, 10.0), (22, 5), n=4500, h=(0.4, 1.3), m=fern_m, seed=69), "ferns")
    k.tag(k.grass((-2.0, 0.5), (8, 1.5), n=1400, h=(0.3, 0.9), m=fern_m, seed=70), "ferns")
    dark_fern = k.mat("fg_fern_m", (0.04, 0.13, 0.03), rough=0.8)
    for i, (x, z, rz) in enumerate([(-4.4, 0.0, 20), (1.8, -0.2, -10)]):
        k.tag(k.fern_card((x, -1.4, z), size=1.8, m=dark_fern, rot=(0, 0, rz), seed=69 + i, name=f"fg_fern{i}"), "ferns")
    for i in range(3):
        mc = k.plane(f"mist{i}", 40, 6, (0, 10 + 7 * i, 2.5 + i), a5.mist_card_mat(f"mist_m{i}", color=(0.6, 0.78, 0.42),
                                                                              alpha=0.14, strength=0.4), rot=(90, 0, 0))

    # god rays through the canopy gap + dappled gobo over log and runner
    for o in a1.open_rays(k, (-6.0, 17.0, 19.0), (0.0, 3.0, 0.5), n=6, length=11.0, spread=10.0, width=(0.2, 0.6),
                          color=(1.0, 0.88, 0.5), strength=1.2, seed=69, name="godray"):
        k.tag(o, "sunbeams")
    gb = k.plane("leaf_gobo", 90, 90, (0, 0, 12), a5.gobo_mat("leaf_gobo_m", scale=1.4, cut=0.45))
    gb.visible_camera = False

    k.camera(tuple(cam), (0.2, 4.0, 2.2), lens=30, roll=-12)
    k.post(mist=(14, 50, (0.42, 0.58, 0.3), 0.3), bloom=0.4, bloom_threshold=0.95, vignette=0.32, contrast=8)
