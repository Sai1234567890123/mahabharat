"""CON-0165 Arjuna's blazing astra streaks diagonally across a misty jade-teal river gorge toward Karna on a far
slate rock; white-hot gold core, ember trail, spray and shock-haze, canted tracking camera.
The reel is a reaction video: the film itself is only a thin letterboxed strip inside each sheet row, so the 9:16
TARGET_CELL (1, 3) mixes the river strip with the reactor's room: score rough, the concept text wins."""
import math
import random
TITLE = "Arjuna's blazing astra across the misty river gorge"
TARGET_CELL = (1, 3)
CHECKLIST = [
    dict(item="Blazing high-velocity projectile hurtling diagonally across frame", src="description", tags=["astra"], min=0.02),
    dict(item="Ember sparks / trail streaming behind it", src="vfx", tags=["embers"], min=0.003),
    dict(item="Arjuna (archer) who loosed it", src="hero focus", tags=["arjuna"], min=0.03),
    dict(item="Karna, the target, on a far rock", src="hero focus", tags=["karna"], min=0.002),
    dict(item="Misty jade-teal river with white foam", src="palette / vfx", tags=["river"], min=0.1),
    dict(item="Slate rock cliffs / mountains", src="palette", tags=["rocks"], min=0.08),
    dict(item="Dense swirling mist", src="vfx", tags=["mist"], min=0.05),
    dict(item="Dynamic canted tracking angle", src="camera", cam=dict(lens_max=40)),
    dict(item="Cool teal-slate ambient pierced by a white-hot orange-gold core", src="lighting / palette", visual=True),
    dict(item="Polished stylized 3D feature-animation look", src="style", visual=True),
]
VISUAL = {8: "partial: teal-slate gorge with white-hot gold astra and embers reads, but haze flattens contrast and the gold core blooms into a blob rather than a sharp streak",
          9: "fail: rocks/mountains are low-poly shards, Arjuna is mostly hidden by the near rock and Karna is lost behind the far one (out of preview budget)"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    import _agent2 as B
    rnd = random.Random(165)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.17, 0.2), horizon=(0.3, 0.42, 0.44), ground=(0.06, 0.1, 0.11), strength=1.0)
    k.sun(160, 25, (0.85, 0.95, 1.0), 1.5)
    # river + foam
    water = k.mat_noise("river", (0.05, 0.2, 0.22), (0.35, 0.55, 0.55), scale=0.8, rough=0.15, bump=0.8)
    k.tag(k.plane("river", 400, 400, (0, 0, 0), water), "river")
    foam = k.mat_noise("foam", (0.75, 0.82, 0.82), (0.95, 0.98, 0.98), scale=3, rough=0.6, bump=0.5)
    for i in range(18):
        k.tag(k.sphere(f"foam{i}", rnd.uniform(0.4, 1.3), (rnd.uniform(-14, 14), rnd.uniform(8, 40), 0.0), foam, seg=10,
                       scale=(2.5, 1, 0.15)), "river")
    # slate rocks + gorge walls
    slate = k.mat_noise("slate", (0.08, 0.1, 0.11), (0.25, 0.3, 0.3), scale=1.5, rough=0.85, bump=1.0)
    green = k.mat_noise("moss", (0.05, 0.14, 0.1), (0.15, 0.3, 0.22), scale=2, rough=0.9, bump=0.8)
    k.tag(k.mountains((-30, 80, 0), 90, 30, depth=40, m=green, seed=2, peaks=9), "rocks")
    k.tag(k.mountains((35, 85, 0), 90, 36, depth=40, m=green, seed=3, peaks=9), "rocks")
    for i, (x, y, r) in enumerate([(5.5, 3, 2.2), (-7, 12, 2.5), (9, 22, 4.0), (-3, 30, 3.0), (14, 40, 6), (-16, 36, 6)]):
        rk = k.sphere(f"rock{i}", r, (x, y, r * 0.2), slate, seg=14, scale=(1.3, 1, 0.9))
        k.displace(rk, 0.4 * r, 0.8, seed=i)
        k.tag(rk, "rocks")
    # Arjuna on the near rock, Karna on the far one
    a = k.hero("arjuna", (5.0, 3.2, 1.9), face=150, pose_name="bow_full_draw", scale=1.0)
    A.slim(a, 0)
    k.tag(a.rig, "arjuna")
    kr = k.hero("karna", (-7, 12.2, 2.5), face=-150, pose_name="braced", scale=1.0)
    A.slim(kr, 0)
    k.tag(kr.rig, "karna")
    # the astra: white-hot core + flame layers along a diagonal, embers streaming back
    p0, p1 = Vector((3.6, 4.4, 3.0)), Vector((-2.0, 8.2, 3.6))
    core = k.emission("astra_core", (1.0, 0.92, 0.7), 60)
    k.tag(k.sphere("astra_head", 0.55, tuple(p1), core, seg=16, scale=(1, 1, 1)), "astra")
    pts = [p0.lerp(p1, t / 10) for t in range(11)]
    for o in B.flame_ribbon(pts, 1.4) or []:
        k.tag(o, "astra")
    k.light("POINT", tuple(p1), (1.0, 0.6, 0.2), 3000, 0.6)
    for o in [B.embers(tuple(p0.lerp(p1, 0.4)), (2.2, 1.2, 0.7), n=450, strength=40, seed=2, streak=0.7,
                       dirn=tuple((p0 - p1).normalized()))]:
        k.tag(o, "embers")
    # mist
    for c in k.cloud_blobs((0, 55, 4), (40, 10, 3), 16, r=(4, 8), color=(0.75, 0.85, 0.85), density=0.05, seed=4) or []:
        k.tag(c, "mist")
    k.camera((9.0, -1.5, 3.4), (-2.0, 9.0, 3.0), lens=26, roll=-12)
    k.post(mist=(15, 120, (0.4, 0.52, 0.54), 0.4), bloom=0.8, contrast=8, saturation=1.1, vignette=0.25)
