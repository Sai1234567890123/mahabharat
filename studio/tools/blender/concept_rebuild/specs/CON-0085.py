"""CON-0085 Blade-Brake Cliff Friction Trails (Kurukshetra, ChariotDuel). Anime cliff-fall look of REF-0029."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Blade-Brake Cliff Friction Trails"
TARGET_CELL = (3, 9)
CHECKLIST = [
    dict(item="Sheer lavender-slate cliff rock face fills the frame", src="description / assets", tags=["cliff"], min=0.4),
    dict(item="Hero sliding down the face, blade dragged into the rock", src="description / assets", tags=["arjuna"], min=0.01),
    dict(item="Bright white dust / spark friction streak behind the blade", src="description / lighting", tags=["streak"], min=0.01),
    dict(item="Forest-green foliage on the cliff edge", src="palette", tags=["foliage"], min=0.03),
    dict(item="Overhead 28 mm camera looking down the drop", src="camera", cam=dict(lens_max=30, lens_min=26, pitch_max=-35)),
    dict(item="Crisp cliff shadows + bright flat anime daylight", src="lighting / style", visual=True),
    dict(item="Dizzying vertical altitude (drop reads below)", src="vfx", visual=True),
]
VISUAL = {
    5: "partial: flat cel daylight with crisp hero/bush cast shadows on lavender rock; rock reads more saturated violet than the reel's slate, sky not visible",
    6: "partial: steep overhead down the slope with speed lines and a white friction trail; the drop/town below is off-frame, so vertigo reads only from angle + lines",
}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=-0.6)
    k.world_sky(zenith=(0.25, 0.5, 0.95), horizon=(0.75, 0.85, 1.0), ground=(0.5, 0.55, 0.6), strength=0.9)
    k.sun(azimuth=-35, elevation=55, color=(1, 0.97, 0.92), strength=3.0, angle=0.5)

    rock = k.mat_noise("rock", (0.30, 0.27, 0.62), (0.18, 0.16, 0.45), scale=0.35, rough=0.9, bump=0.6)
    wall = A.cliff_wall((0, 2.5, -34), size=(70, 5, 90), m=rock, strength=2.2, noise=4.0)
    k.tag(wall, "cliff")
    crev = k.mat("crevice", (0.05, 0.08, 0.32), rough=0.8)
    for i, (x0, z0, x1, z1) in enumerate([(-30, 7.2, 25, 4.5), (-12, -12, 30, -30)]):
        r = k.ribbon(f"crev{i}", [Vector((x0, -1.4, z0)), Vector((x1, -1.4, z1))], [1.4, 1.0], crev, up=(0, 1, 0))
        k.tag(r, "cliff")
    leaf = k.mat_noise("leaf", (0.12, 0.42, 0.12), (0.22, 0.6, 0.18), scale=1.5, rough=0.8, bump=0.5)
    rnd = random.Random(2)
    bl = [k.sphere(f"bush{i}", rnd.uniform(0.7, 1.3), (rnd.uniform(-30, 30), rnd.uniform(-1.5, 3.5), 8.6 + rnd.uniform(0, 1.0)), leaf,
                   seg=10, scale=(1.3, 1.0, 0.8)) for i in range(110)]
    fol = k.join(bl, "foliage")
    k.displace(fol, 0.6, 0.8, 1)
    k.tag(fol, "foliage")
    # the drop: valley floor with terracotta village far below
    k.ground(c1=(0.25, 0.42, 0.2), c2=(0.35, 0.5, 0.25), scale=0.05, loc=(0, 0, -75))
    roofs = k.mat_noise("roofs", (0.7, 0.35, 0.2), (0.85, 0.6, 0.4), scale=2.0)
    town = k.city_blocks((0, -60), (60, 40), n=260, h=(2, 6), m=roofs, seed=5, name="town")
    town.location.z = -75
    k.tag(town, "town")

    h = k.hero("arjuna", (0.3, -1.3, 6.0), face=180, pose_name="slide_drag", scale=1.15)
    steel = k.mat("blade", (0.85, 0.85, 0.9), rough=0.2, metal=1.0)
    sw, grip, tip = A.hold_sword(h, "R", 0.6, steel, dirn=(0.1, 0.8, 0.6))
    k.tag(sw, "arjuna")
    contact = Vector((tip.x, -1.0, tip.z))
    white = k.glow_falloff("streak_m", (1, 1, 1), 4.0, 0.7)
    pts = [contact + Vector((0.4 * t * t, -0.05, 9 * t)) for t in [i / 16 for i in range(17)]]
    st = k.ribbon("streak", pts, [0.15 + 0.6 * (i / 16) for i in range(17)], white, up=(0, 1, 0))
    st.visible_shadow = False
    k.tag(st, "streak")
    puffs = k.glow_falloff("dust_m", (0.95, 0.95, 1.0), 2.0, 1.2)
    pf = [k.sphere(f"puff{i}", 0.04 + 0.02 * i, contact + Vector((rnd.uniform(-0.25, 0.25), -0.15, 0.5 * i)), puffs, seg=10,
                   scale=(1.4, 0.4, 1.0)) for i in range(8)]
    k.tag(k.join(pf, "puffs"), "streak")
    sp = A.embers(tuple(contact + Vector((0, -0.2, 0.2))), (0.4, 0.2, 0.4), n=25, color=(1, 0.95, 0.8), strength=10, seed=2,
                  streak=0.3, dirn=(0, -0.3, 1))
    k.tag(sp, "streak")
    sl = A.speed_lines((0, -3, 6), n=24, spread=(7, 1), length=(2, 5), dirn=(0, 0, 1), strength=1.5, seed=3)
    k.tag(sl, "streak")

    # lay the whole cliff build back to a steep 50-degree slope so the overhead camera reads it like the reel
    import bpy, math
    slope = bpy.data.objects.new("slope", None); k.link(slope)
    for o in list(bpy.context.scene.objects):
        if o.parent is None and o is not slope and o.type != "LIGHT" and o.name not in ("Ground",) and o.get("tag") != "town" \
                and not o.name.startswith("town"):
            o.parent = slope
    slope.rotation_euler.x = math.radians(-40)
    bpy.context.view_layer.update()
    hero_w = h.rig.matrix_world.translation + Vector((0, 0, 0))
    nrm = Vector((0, -math.cos(math.radians(40)), math.sin(math.radians(40))))
    uphill = Vector((0, math.sin(math.radians(40)), math.cos(math.radians(40))))
    k.camera(tuple(hero_w + nrm * 7 + Vector((0.6, 0, 1.6))), tuple(hero_w + uphill * 0.6), lens=28, roll=-18)
    k.post(mist=(40, 120, (0.7, 0.8, 0.95), 0.5), posterize=10, ink=0.8, saturation=1.15, contrast=5)
