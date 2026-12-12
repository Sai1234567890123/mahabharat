"""CON-0045 City-Over-Mist Establish Push: high-altitude chase drone push behind Arjuna (rig) flying flat out with a
golden gada gripped at his side, sweeping over Indraprastha: sprawling stepwells, sandstone temple spires and a river
under morning haze, the fog stacked in height tiers (flat glow banks + mist pass). Overcast slate storm sky with a
golden sunrise beam breaking through on the horizon."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "City-Over-Mist Establish Push"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna in horizontal forward flight", src="animation_requirements / hero_focus", tags=["arjuna"], min=0.006),
    dict(item="Golden gada gripped at his side", src="animation_requirements", tags=["gada"], min=0.0008),
    dict(item="Sprawling city blocks below", src="description / required_assets (nanite city blocks)", tags=["city"], min=0.08),
    dict(item="Temple spires rising from the city", src="description", tags=["spires"], min=0.02),
    dict(item="Stepwells in the city fabric", src="description", tags=["stepwells"], min=0.004),
    dict(item="Morning river haze in height tiers", src="description / lighting_plan / required_assets", tags=["mist"], min=0.05),
    dict(item="High-altitude smooth forward drone push from behind", src="camera_plan / style camera_angle", cam=dict(z_min=60, pitch_max=-10)),
    dict(item="Overcast blue-grey storm ambient with a golden sunrise beam; slate, gold, misty white", src="style lighting / palette", visual=True),
]
# arjuna min 0.006 / gada 0.0008 lowered: a 1.6 m mace seen from 7 m behind is thin
VISUAL = {7: "partial: slate overcast sky, dark storm bank and a golden sunrise beam over a hazy sandstone city read; Arjuna sits clipped at the right edge and the haze banks show faint ring edges"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    from moves import arm, DOWN
    rnd = random.Random(45)
    k.render_setup(samples=20, style="3d", exposure=0.1)
    sd = Vector((0.15, 1.0, 0.05)).normalized()
    k.world_sky(zenith=(0.08, 0.1, 0.13), horizon=(0.36, 0.38, 0.42), ground=(0.15, 0.14, 0.12), strength=1.1,
                sun_dir=sd, sun_color=(1.0, 0.7, 0.35), sun_glow=3.0, glow_size=0.01)
    k.sun(azimuth=190, elevation=30, color=(0.75, 0.8, 0.9), strength=2.2)
    k.sun(azimuth=170, elevation=5, color=(1.0, 0.65, 0.3), strength=1.2)
    k.tag(k.ground(size=1600, c1=(0.18, 0.2, 0.12), c2=(0.3, 0.28, 0.18), scale=0.05, bump=0.3), "ground")

    sand = k.mat_noise("sandstone", (0.45, 0.32, 0.22), (0.66, 0.5, 0.34), scale=0.6, rough=0.85, bump=0.5)
    wellm = k.mat_noise("well_stone", (0.38, 0.28, 0.2), (0.55, 0.42, 0.3), scale=1.5, rough=0.85, bump=0.6)
    # river snaking away along +Y on the left
    water = k.mat("river", (0.18, 0.22, 0.26), 0.06, spec=0.9)
    pts = [(-70 + 25 * math.sin(i * 0.5), -40 + i * 40, 0.15) for i in range(16)]
    k.tag(k.ribbon("river", pts, [38] * 16, water, up=(0, 0, 1)), "river")
    avoid = [(p[0], p[1], 26) for p in pts]
    wells = [(-10, 70), (35, 120), (-25, 190), (55, 250), (10, 320)]
    avoid += [(x, y, 22) for x, y in wells]
    temples = [(15, 95, 34), (-35, 140, 44), (40, 175, 30), (0, 230, 52), (-55, 280, 36), (70, 300, 40), (25, 380, 46)]
    avoid += [(x, y, 14) for x, y, _ in temples]
    k.tag(k.city_blocks((0, 210), (160, 220), n=1400, h=(4, 14), m=sand, seed=4, avoid=avoid), "city")
    for j, (x, y) in enumerate(wells):
        s = k.stepwell((x, y, 0.3), size=30, depth=12, steps=12, m=wellm, name=f"stepwell{j}")
        s.location.z = 0.3
        # raised step-rim so the stepped pit reads from altitude
        for i in range(6):
            sz = 34 - i * 4
            r = k.box(f"wrim{j}_{i}", (sz, sz, 0.8), (x, y, 1.0 - i * 1.6), wellm)
            k.tag(r, "stepwells")
        k.tag(s, "stepwells")
    for j, (x, y, h) in enumerate(temples):
        k.tag(k.spire((x, y, 0), h=h, r=h * 0.13, m=sand, tiers=11, name=f"spire{j}"), "spires")

    # height-tier haze: flat soft glow banks over the river and between the districts
    for j in range(10):
        x, y = rnd.uniform(-120, 90), rnd.uniform(60, 420)
        z = rnd.choice((30, 30, 62))
        m = k.sphere(f"haze{j}", 1.0, (x, y, z), k.glow_falloff(f"haze_m{j}", (0.8, 0.82, 0.86), 0.16, 3.5), seg=20,
                     scale=(rnd.uniform(70, 110), rnd.uniform(40, 70), 3))
        m.visible_shadow = False
        k.tag(m, "mist")
    k.tag(A.cloud_cards(k, (0, 560, 95), (500, 60, 25), 18, r=(60, 120), c1=(0.08, 0.09, 0.11), c2=(0.22, 0.24, 0.28),
                        strength=0.5, seed=5, squash=0.35)[0], "clouds")
    for o in A.open_rays(k, (40, 700, 40), (10, 200, 0), n=8, length=520, spread=5, width=(2, 18), color=(1.0, 0.72, 0.35),
                         strength=1.4, seed=2):
        k.tag(o, "beam")

    # Arjuna flying flat out along +Y, left fist forward, right hand gripping the gada at his side
    H = Vector((2.0, 0.0, 128.0))
    h = k.hero("arjuna", tuple(H), face=180, pose_name="stand", tag_name="arjuna")
    arm(h, "L", (0.15, -0.2, 1.0), (0.1, -0.3, 1.0), (0.05, -0.3, 1.0))
    arm(h, "R", (0.2, 0.0, -1.0), (0.15, -0.15, -1.0), (0.1, -0.2, -1.0))
    h.fingers("L", 80); h.fingers("R", 85)
    h.key_all(bpy.context.scene.frame_current)
    h.rig.rotation_euler = (math.radians(78), math.radians(-10), math.radians(180))
    bpy.context.view_layer.update()
    gold = k.mat("gada_gold", (0.95, 0.65, 0.2), 0.25, metal=1.0)
    hand = A.bone_pt(h, ["hand_fk.R"], "tail") or (H + Vector((-0.4, -0.6, 0)))
    k.tag(A.gada(k, tuple(hand + Vector((0, 0.25, -0.05))), 1.6, gold, dir=(0.15, 1.0, -0.1)), "gada")
    k.light("AREA", (2, -6, 133), color=(0.9, 0.9, 1.0), energy=800, size=4, target=tuple(H))

    k.camera((-1.8, -3.8, 130.3), (9, 60, 100), lens=28, roll=-6)
    k.post(mist=(30, 420, (0.45, 0.48, 0.52), 0.42), bloom=0.5, bloom_threshold=1.0, vignette=0.3, saturation=1.0, contrast=10)
