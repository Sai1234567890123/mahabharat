"""CON-0086 Aerial Town-to-Farmland Scale Layering (Hastinapur, SabhaCast). Anime aerial-dive look of REF-0029 F3:
an over-the-shoulder skydive high above a dense walled Hastinapur with terracotta roofs, ringed by patchwork fields."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Town-to-Farmland Scale Layering"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Densely packed walled settlement (terracotta roofs, city wall)", src="description / assets", tags=["town", "walls"], min=0.02),
    dict(item="Patchwork green farmland fields surrounding the town", src="description / palette", tags=["fields"], min=0.25),
    dict(item="Diving hero in the foreground (distant airborne parallax)", src="animation / style", tags=["arjuna"], min=0.01),
    dict(item="High aerial 24 mm push-down", src="camera", cam=dict(lens_max=26, z_min=120, pitch_max=-30)),
    dict(item="Faint white speed lines of the freefall", src="vfx", tags=["speedlines"], min=0.001),
    dict(item="Bright flat anime daylight with atmospheric haze layers; sky-blue, terracotta, forest green", src="lighting / palette", visual=True),
    dict(item="Dizzying altitude over a grounded city scale", src="vfx / atmosphere", visual=True),
]
VISUAL = {5: "partial: bright flat cel daylight, terracotta town and green patchwork read clearly; fields posterize a little pale/cream "
               "and the distance haze is thin (mist only, no layered haze cards: they masked the ID pass)",
          6: "pass: tiny walled city ringed by farmland under an over-the-shoulder diver, river and horizon give real altitude"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.22, 0.48, 0.95), horizon=(0.72, 0.84, 0.98), ground=(0.35, 0.45, 0.3), strength=1.3)
    k.sun(azimuth=-40, elevation=55, color=(1, 0.97, 0.9), strength=4.0, angle=0.5)
    k.ground(size=3000, c1=(0.2, 0.36, 0.14), c2=(0.28, 0.45, 0.18), scale=0.01, bump=0.0)

    # walled Hastinapur: dense terracotta/sandstone fabric inside a round fortified wall, temple spire at the heart
    roofs = k.mat_noise("roofs", (0.68, 0.24, 0.12), (0.82, 0.42, 0.24), scale=0.6, rough=0.85, bump=0.1)
    sand = k.mat_noise("sandstone", (0.82, 0.66, 0.44), (0.7, 0.55, 0.36), scale=0.3, rough=0.8, bump=0.1)
    town = k.city_blocks((0, 0), (78, 78), n=1500, h=(3, 9), m=roofs, seed=5, avoid=((0, 0, 14),), name="town")
    # trim the square scatter into the round wall
    import bmesh
    bm = bmesh.new(); bm.from_mesh(town.data)
    far = [v for v in bm.verts if math.hypot(v.co.x, v.co.y) > 80]
    bmesh.ops.delete(bm, geom=far, context="VERTS"); bm.to_mesh(town.data); bm.free()
    k.tag(town, "town")
    k.tag(k.spire((0, 0, 0), h=34, r=9, m=sand, tiers=9, name="shikhara"), "town")
    k.tag(A.ring_wall((0, 0), R=84, h=10, thick=4, m=sand, seg=72, towers=18), "walls")
    k.tag(A.ring_wall((0, 0), R=30, h=6, thick=2.5, m=sand, seg=40, towers=8, name="inner_wall"), "walls")
    for f in A.patch_fields((0, 0), (900, 900), cell=(30, 70), seed=3, avoid_r=100, colors=[(0.16, 0.42, 0.1), (0.28, 0.55, 0.12), (0.4, 0.6, 0.14), (0.45, 0.5, 0.14), (0.12, 0.32, 0.08), (0.55, 0.48, 0.18)]):
        k.tag(f, "fields")
    # a river bending past the town, groves and hills on the horizon
    water = k.mat("river", (0.25, 0.55, 0.75), rough=0.15)
    rv = k.ribbon("river", [Vector((-900, 160, 0.2)), Vector((-300, 130, 0.2)), Vector((-110, 110, 0.2)), Vector((60, 150, 0.2)),
                            Vector((300, 330, 0.2)), Vector((900, 520, 0.2))], [26] * 6, water)
    k.tag(rv, "river")
    leaf = k.mat_noise("grove", (0.08, 0.26, 0.08), (0.14, 0.36, 0.12), scale=0.5, rough=0.9)
    rnd = random.Random(7)
    gr = [k.sphere(f"grove{i}", rnd.uniform(6, 12), (rnd.uniform(-600, 600), rnd.uniform(-200, 700), 3), leaf, seg=10,
                   scale=(1, 1, 0.6)) for i in range(140) if True]
    gr = [g for g in gr if math.hypot(g.location.x, g.location.y) > 110]
    k.tag(k.join(gr, "groves"), "fields")
    hills = k.mat("hills", (0.42, 0.48, 0.62), rough=1.0)
    k.mountains((0, 1500), 3200, 260, depth=60, m=hills, seed=2, name="mountains")

    # camera high above, pushing down onto the walled town
    cam = Vector((24, -250, 235))
    tgt = Vector((0, 20, 0))
    d = (tgt - cam).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(d).normalized()

    # haze planes between the camera and the ground

    # diving hero: belly down, head toward the town, seen over the shoulder from above-behind
    hp = cam + d * 5.2 - right * 1.5 - up * 1.0
    h = k.hero("arjuna", tuple(hp), face=0, pose_name="levitate", scale=1.0)
    h.rig.rotation_euler = (math.radians(118), 0, math.radians(180 + 8))
    # faint speed lines streaming up past the diver
    k.tag(A.speed_lines(tuple(cam + d * 14), n=34, spread=(5, 5), length=(3, 9), dirn=tuple(-d), strength=2.0, seed=4,
                        name="speedlines"), "speedlines")
    k.camera(tuple(cam), tuple(tgt), lens=24, roll=-6)
    k.post(mist=(150, 900, (0.74, 0.84, 0.97), 0.55), posterize=10, ink=0.7, saturation=1.15, contrast=6, vignette=0.15)
