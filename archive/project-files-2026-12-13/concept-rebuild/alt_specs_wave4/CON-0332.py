"""CON-0332 Heavy mace wall-slam timing reference (Bhima-style blow): a warrior's mace follow-through hurls a Kaurava
soldier into an olive-slate cliff, which shatters in radial cracks with a white impact flash, shock ring, rock chips and
dust; locked-off side-profile two-shot, overcast daylight two-tone cel shading."""
import math
TITLE = "Mace blow hurls a soldier into a cracking cliff wall"
CHECKLIST = [
    dict(item="Mace warrior in follow-through (Bhima stand-in)", src="story / description", tags=["warrior"], min=0.03),
    dict(item="Heavy mace in his hands", src="story", tags=["mace"], min=0.002),
    dict(item="Enemy soldier slammed against the wall", src="description", tags=["enemy"], min=0.008),
    dict(item="Olive-slate cliff wall filling the right side", src="palette / assets", tags=["wall"], min=0.15),
    dict(item="Radial wall-shatter cracks, impact flash and shock ring", src="vfx", tags=["cracks"], min=0.004),
    dict(item="Rock-chip and dust burst, bold white smear arc", src="vfx", tags=["burst"], min=0.004),
    dict(item="Locked-off side-profile medium-wide two-shot", src="camera", cam=dict(lens_min=28, lens_max=50, pitch_min=-6, pitch_max=6)),
    dict(item="Overcast daylight two-tone cel shading: ochre/brown figures, slate-blue shadows, muted olive rock, white/black dust", src="lighting / palette", visual=True),
]
TARGET_CELL = (8, 5)
VISUAL = {7: "partial: two-tone cel look with olive-slate cliff, white impact flash, rings and black/white chips; warrior is an Arjuna stand-in for Bhima (no Bhima rig) and the burst is busier than a clean hand-drawn crack pattern"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(332)
    k.render_setup(samples=20, style="anime", exposure=0.2)
    k.world_sky(zenith=(0.35, 0.5, 0.62), horizon=(0.75, 0.8, 0.82), ground=(0.3, 0.28, 0.22), strength=1.2)
    k.sun(azimuth=210, elevation=40, color=(1.0, 0.95, 0.88), strength=3.0)
    k.ground(c1=(0.3, 0.26, 0.18), c2=(0.42, 0.36, 0.26), scale=0.5)

    def mace_follow(h):
        from moves import arm
        arm(h, "R", (-0.2, -0.95, 0.1), (-0.35, -0.9, 0.2), (-0.35, -0.9, 0.25))
        arm(h, "L", (-0.45, -0.85, 0.0), (-0.7, -0.7, 0.15), (-0.7, -0.6, 0.2))
        h.fingers("L", 85); h.fingers("R", 85)
        h.turn("torso", "Z", -14)
        h.turn("chest", "Z", -18)
        h.turn("torso", "X", 8, keep=True)
    k.POSES["mace_follow"] = mace_follow
    h = k.hero("arjuna", (-1.6, 0.2, 0), face=90, pose_name="mace_follow", scale=1.06)
    A.slim(h, 1)
    k.tag(h.rig, "warrior")
    # mace from the right hand along the forearm
    import bpy
    p = A.bone_world(h, "hand_fk.R", tail=True)
    q = A.bone_world(h, "forearm_fk.R")
    d = (p - q).normalized()
    bronze = k.mat("mace_bronze", (0.55, 0.38, 0.15), 0.35, metal=0.9)
    shaft = k.cyl("mace_shaft", 0.035, 1.1, tuple(p - d * 0.25), bronze)
    shaft.rotation_mode = "QUATERNION"; shaft.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    k.tag(shaft, "mace")
    k.tag(k.sphere("mace_head", 0.2, tuple(p + d * 0.9), bronze, seg=16, scale=(1, 1, 1.15)), "mace")

    # cliff wall, face turned toward hero and camera
    a = 35.0
    n = Vector((-math.cos(math.radians(a)), -math.sin(math.radians(a)), 0))
    C = Vector((1.3, 0.8, 1.35))
    rock = k.mat_noise("cliff", (0.2, 0.21, 0.17), (0.3, 0.31, 0.25), scale=4, rough=0.9, bump=0.8)
    wall = k.box("cliff", (2.0, 9, 7), tuple(C - n * 1.0 + Vector((0, 0, 2.1))), rock, rot=(0, 0, a))
    k.tag(wall, "wall")
    for i in range(6):
        off = Vector((rnd.uniform(0.5, 3), rnd.uniform(1, 4), 0))
        k.tag(k.sphere(f"boulder{i}", rnd.uniform(0.5, 1.2), tuple(C + off + Vector((0, 0, -1.2))), rock, seg=10,
                       scale=(1.3, 1, 0.8)), "wall")
    # enemy pinned against the wall
    en = k.kit("krk_kaurava_soldier", tuple(C + n * 0.45 + Vector((0, 0, -0.9))), face=-55)
    en.rotation_euler = (math.radians(-25), math.radians(10), math.radians(-55))
    k.tag(en, "enemy")
    # radial cracks, flash, shock ring
    t = Vector((-n.y, n.x, 0)); up = Vector((0, 0, 1))
    crack = k.mat("crack_m", (0.01, 0.01, 0.01), 0.9)
    for i in range(14):
        phi = math.radians(i * 360 / 14 + rnd.uniform(-10, 10))
        dd = (t * math.cos(phi) + up * math.sin(phi)).normalized()
        r0 = 0.3
        for seg in range(3):
            ln = rnd.uniform(0.35, 0.7)
            c = k.box(f"crack{i}_{seg}", (ln, 0.04, 0.04), tuple(C + n * 0.02 + dd * (r0 + ln / 2)), crack)
            c.rotation_mode = "QUATERNION"; c.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(dd)
            k.tag(c, "cracks")
            r0 += ln
            dd = (dd + (t * rnd.uniform(-0.3, 0.3) + up * rnd.uniform(-0.3, 0.3))).normalized()
    cam = Vector((-0.1, -5.3, 1.3))
    k.tag(k.halo(tuple(C + n * 0.1), 0.6, color=(1, 1, 0.95), strength=5, face_to=tuple(cam), rings=1, rays=12), "cracks")
    ring = k.torus("shock_ring", 1.4, 0.035, tuple(C + n * 0.15), k.emission("ring_m", (1, 1, 1), 6))
    ring.rotation_mode = "QUATERNION"; ring.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n)
    k.tag(ring, "cracks")
    # rock chips + dust + white smear arc of the mace swing
    chip = k.mat("chip_m", (0.3, 0.33, 0.3), 0.9)
    for i in range(30):
        v = (n * rnd.uniform(0.2, 1.8) + t * rnd.uniform(-1.4, 1.4) + up * rnd.uniform(-0.8, 1.4))
        k.tag(k.box(f"chip{i}", (rnd.uniform(0.04, 0.12),) * 3, tuple(C + v), chip, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0)), "burst")
    k.tag(k.motes(tuple(C + n * 0.5), (1.0, 1.0, 1.0), n=150, r=(0.02, 0.06), color=(1, 1, 1), strength=3, seed=3), "burst")
    sm = k.smear((-1.3, 0.2, 1.4), 1.3, -60, 50, width=0.22, color=(1, 1, 1), strength=5.0, plane_rot=(90, 0, 0))
    k.tag(sm, "burst")
    k.light("AREA", (-3, -4, 4), (0.85, 0.9, 1.0), 200, 4.0, target=(0, 0, 1.2))
    k.light("AREA", (-0.5, -4.5, 2.0), (1.0, 0.95, 0.85), 250, 3.0, target=(-1.5, 0.2, 1.2))
    k.camera(tuple(cam), (0.0, 0.5, 1.3), lens=32)
    k.post(posterize=8, ink=1.0, contrast=10, saturation=1.05, vignette=0.2)
