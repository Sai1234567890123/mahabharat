"""REF-0362 as a Mahabharata frame (9:16): Rishyamukha, the granite sanctuary hill, from a steep high drone angle.
A huge rounded granite dome with dark vertical water-stain streaks rises from emerald jungle plains; a winding
white stairway with sky-blue railings snakes up its face to a small white summit shrine with a saffron pennant.
A lake and hazy ridges lie beyond under bright midday sun and drifting cumulus."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Rishyamukha: the stairway up the granite dome"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Huge rounded granite dome with vertical water-streaks filling the frame", src="start_beats / blender_tasks", tags=["dome"], min=0.25, where="center"),
    dict(item="Winding white stairway with sky-blue railing up the dome", src="start_beats / palette", tags=["stairs"], min=0.01),
    dict(item="Small white shrine on the summit", src="start_beats / end_beats", tags=["shrine"], min=0.002, where="upper_half"),
    dict(item="Emerald jungle plains around the base", src="palette / atmosphere", tags=["jungle"], min=0.05),
    dict(item="Lake valley and hazy distant ridges", src="end_beats / vfx_elements", tags=["valley"], min=0.01),
    dict(item="Steep high-angle drone view", src="camera_angle", cam=dict(z_min=40, pitch_max=-20)),
    dict(item="Bright midday sun with sharp crevice shadows; beige-grey granite, emerald green, sky-blue steps, white stucco", src="lighting / palette", visual=True),
    dict(item="Sacred monumental stillness with atmospheric valley haze", src="atmosphere / vfx_elements", visual=True),
]
VISUAL = {6: "partial: emerald jungle, white shrine and sky-blue stair rails read, but the granite is a flat grey speckle with no visible dark vertical water-streaks and the hazy sky gives soft, not sharp midday crevice shadows",
          7: "partial: monumental dome and lake valley with distant haze read as calm and vast, but the far cumulus are grey lumps sitting on the horizon rather than moving clouds"}

R, C, Z0 = 60.0, 48.0, -6.0   # dome radius, height, base offset


def zsurf(x, y):
    import math
    q = 1 - (x * x + y * y) / (R * R)
    return Z0 + C * math.sqrt(max(0.0, q))


def build(k):
    import math
    import random
    import bpy
    import _agent1 as A
    rnd = random.Random(362)
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.08, 0.25, 0.75), horizon=(0.55, 0.7, 0.9), ground=(0.2, 0.25, 0.15), strength=1.2)
    k.sun(azimuth=120, elevation=55, color=(1.0, 0.96, 0.88), strength=4.0, angle=1.0)
    k.tag(k.ground(c1=(0.05, 0.14, 0.03), c2=(0.1, 0.22, 0.05), scale=0.05, loc=(0, 0, -0.05)), "jungle")

    granite = A.streaked_stone(k, "granite", (0.5, 0.46, 0.4), (0.62, 0.58, 0.52), streak=(0.2, 0.19, 0.17),
                               scale=0.12, stretch=0.03, amount=0.6)
    dome = k.sphere("dome", 1.0, (0, 0, 0), granite, seg=128)
    dome.scale = (R, R, C)
    bpy.context.view_layer.objects.active = dome
    dome.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    dome.select_set(False)
    dome.location = (0, 0, Z0)
    k.tag(dome, "dome")
    for i in range(6):   # loose boulders and slabs on the flanks
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(35, 57)
        x, y = r * math.cos(a), r * math.sin(a)
        s = rnd.uniform(2.5, 6)
        k.tag(A.boulder(k, (x, y, zsurf(x, y) + s * 0.3), (s, s * 0.8, s * 0.6), granite, seed=i, name=f"bld{i}"), "dome")

    # winding stairway: serpentine up the camera-facing slope to the summit
    white = k.mat("steps_white", (0.85, 0.85, 0.82), 0.6)
    blue = k.mat("rail_blue", (0.12, 0.45, 0.85), 0.4)
    pts, lr, rr = [], [], []
    N = 160
    for i in range(N + 1):
        t = i / N
        r = 59.0 * (1 - t) + 4.0 * t
        th = math.radians(-95 + 28 * math.sin(4.5 * math.pi * t) * (1 - t))
        x, y = r * math.cos(th), r * math.sin(th)
        pts.append((x, y, zsurf(x, y) + 0.35))
    k.tag(k.ribbon("stairs", pts, [2.6] * len(pts), white), "stairs")
    for side in (-1, 1):
        rail = []
        for i, p in enumerate(pts):
            a = pts[min(i + 1, N)]
            b = pts[max(i - 1, 0)]
            tx, ty = a[0] - b[0], a[1] - b[1]
            L = math.hypot(tx, ty) or 1
            nx, ny = -ty / L, tx / L
            x, y = p[0] + nx * 1.4 * side, p[1] + ny * 1.4 * side
            rail.append((x, y, zsurf(x, y) + 1.0))
        k.tag(k.ribbon(f"rail{side}", rail, [0.45] * len(rail), blue), "stairs")

    # summit shrine
    stucco = k.mat("stucco", (0.92, 0.9, 0.86), 0.7)
    zt = zsurf(0, 0)
    sh = [k.box("shrine_base", (6, 6, 0.8), (0, 0, zt + 0.2), stucco),
          k.box("shrine_cella", (4, 4, 4), (0, 0, zt + 2.6), stucco),
          k.spire((0, 0, zt + 4.6), h=6.0, r=1.7, m=stucco, name="shrine_spire"),
          k.cyl("pennant_pole", 0.07, 4, (2.5, -2.5, zt + 0.6), k.mat("pole", (0.3, 0.2, 0.1)), seg=6),
          k.plane("pennant", 1.6, 0.9, (3.3, -2.5, zt + 4.1), k.mat("saffron", (1.0, 0.45, 0.05), 0.6), rot=(90, 0, 0))]
    for i, (x, y) in enumerate([(-9, 5), (8, 7)]):   # two small outlying shrines
        z = zsurf(x, y)
        sh.append(k.box(f"mini{i}", (2.2, 2.2, 2.2), (x, y, z + 1.0), stucco))
        sh.append(k.cyl(f"mini_roof{i}", 1.4, 1.6, (x, y, z + 2.1), stucco, seg=8, r2=0.1))
    for o in sh:
        k.tag(o, "shrine")

    # jungle canopy round the base, lake and ridges beyond
    leaf = k.mat_noise("canopy", (0.02, 0.12, 0.03), (0.08, 0.28, 0.05), scale=0.3, rough=0.9, bump=0.6)
    k.tag(A.canopy_blobs(k, (0, -20, 0), (130, 120), 6000, r=(1.2, 2.8), m=leaf, seed=1, avoid=[(0, 0, 58)]), "jungle")
    water = k.mat("lake", (0.08, 0.22, 0.3), 0.08)
    k.tag(k.disc("lake", 1.0, (-40, 230, 0.05), water), "valley")
    bpy.data.objects["lake"].scale = (120, 45, 1)
    hills = k.mat_noise("far_hills", (0.15, 0.25, 0.2), (0.3, 0.38, 0.32), scale=0.05, rough=0.9)
    k.tag(k.mountains((0, 330, 0), 800, 45, depth=40, m=hills, seed=3, peaks=16), "valley")
    k.tag(A.canopy_blobs(k, (0, 160, 0), (200, 60), 2500, r=(2.5, 5), m=leaf, seed=2, avoid=[(-40, 230, 110)],
                         name="far_canopy"), "jungle")
    k.tag(A.cloud_cards(k, (0, 380, 110), (300, 40, 20), 9, r=(30, 60), c1=(0.85, 0.88, 0.92), c2=(1, 1, 1),
                        strength=1.0, seed=5, squash=0.3)[0], "clouds")
    k.camera((10, -120, 105), (0, 5, 22), lens=28)
    k.post(mist=(150, 350, (0.62, 0.74, 0.88), 0.6), vignette=0.15, saturation=1.1, contrast=8)
