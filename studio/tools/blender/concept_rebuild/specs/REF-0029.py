"""REF-0029 rebuild (9:16): vertical cliff-plunge blocking. Steep downward camera along a sheer lavender-slate cliff
wall that splits the frame on a diagonal: Arjuna (rig) slides head-first down the rock, dragging an arrow-blade into
the stone, which throws a white dust-friction streak up the wall and small sparks. Far below, a turquoise river ribbon
and the terracotta rooftops of a walled Hastinapura town set in green farmland patches. Bright flat daylight, crisp
crevice shadows, anime cel look."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Cliff plunge over Hastinapura rooftops"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Sheer lavender-slate cliff wall splitting the frame diagonally", src="start_beats / palette / blender_tasks", tags=["cliff"], min=0.25),
    dict(item="Arjuna sliding head-first down the rock", src="start_beats / mahabharata_application", tags=["arjuna"], min=0.005),
    dict(item="White dust-friction streak and sparks from the dragged blade", src="middle_beats / vfx_elements", tags=["streak"], min=0.004),
    dict(item="Turquoise river far below", src="start_beats / palette", tags=["river"], min=0.01),
    dict(item="Terracotta town rooftops and green farmland far below", src="end_beats / palette / mahabharata_application", tags=["town"], min=0.02),
    dict(item="Steep downward cliff angle", src="camera_angle", cam=dict(pitch_max=-45)),
    dict(item="Bright flat daylight, crisp crevice shadows; lavender-slate, green, sky blue, terracotta", src="lighting / palette", visual=True),
    dict(item="Dizzying high-altitude vertigo", src="atmosphere", visual=True),
]
# arjuna min 0.005: a small figure on the wide cliff vista (shot_scale wide cliff/village), still reads as a dark shape
VISUAL = {6: "pass: bright flat daylight with crisp cast shadow, lavender-slate rock, turquoise river, green farmland patchwork, terracotta roofs inside a lime wall",
          7: "partial: the plunge angle and diagonal cliff split read, but the cliff face curves into a near-flat slope from above, so the drop lacks depth cues and the town looks closer than 140 m; Arjuna is small"}


def build(k):
    import math
    import random
    import bpy
    from mathutils import Vector
    import _agent1 as A
    rnd = random.Random(29)
    k.render_setup(samples=20, style="anime", exposure=0.1)
    k.world_sky(zenith=(0.25, 0.5, 0.9), horizon=(0.65, 0.8, 0.95), ground=(0.3, 0.35, 0.3), strength=1.2)
    k.sun(azimuth=120, elevation=55, color=(1.0, 0.97, 0.9), strength=3.5)
    Z0 = -140.0
    k.tag(k.ground(size=1400, loc=(0, 0, Z0), c1=(0.12, 0.3, 0.08), c2=(0.25, 0.42, 0.12), scale=0.02, bump=0.2), "town")

    # cliff: one huge dense ellipsoid with its scale baked, then displaced (rock mass at x < 0, face near x = 0)
    rock = k.mat_noise("cliff_rock", (0.32, 0.3, 0.4), (0.55, 0.52, 0.64), scale=0.4, rough=0.85, bump=0.9)
    c = k.sphere("cliff", 1.0, (0, 0, 0), rock, seg=96)
    c.scale = (40, 120, 160)
    bpy.context.view_layer.objects.active = c
    c.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    c.select_set(False)
    k.displace(c, strength=5.0, size=4.0, seed=4)
    c.location = (-40, 20, -10)
    k.tag(c, "cliff")

    # farmland patchwork, river and walled town far below
    greens = [k.mat(f"field{i}", col, 0.9) for i, col in enumerate(((0.18, 0.4, 0.1), (0.35, 0.5, 0.15), (0.5, 0.48, 0.2), (0.1, 0.3, 0.12)))]
    F = []
    for i in range(-6, 7):
        for j in range(-2, 12):
            F.append(k.box(f"plot{i}_{j}", (rnd.uniform(14, 19), rnd.uniform(14, 19), 0.2), (20 + i * 20, 40 + j * 20, Z0 + 0.15),
                           rnd.choice(greens), rot=(0, 0, rnd.uniform(-6, 6))))
    k.tag(k.join(F, "fields"), "town")
    water = k.mat("river_turq", (0.1, 0.6, 0.6), 0.1, spec=0.7)
    pts = [(8 + 6 * math.sin(i * 0.6), -60 + i * 25, Z0 + 0.4) for i in range(16)]
    k.tag(k.ribbon("river", pts, [14] * 16, water, up=(0, 0, 1)), "river")
    terr = k.mat("terracotta", (0.7, 0.3, 0.15), 0.75)
    wallm = k.mat("lime_wall", (0.85, 0.78, 0.62), 0.85)
    T = []
    TC = Vector((48, 70, Z0))
    for n in range(110):
        a, r = rnd.uniform(0, 2 * math.pi), 40 * math.sqrt(rnd.random())
        x, y = TC.x + math.cos(a) * r, TC.y + math.sin(a) * r
        T.append(A.hip_roof(k, (x, y, Z0), rnd.uniform(5, 8), rnd.uniform(4, 6), rnd.uniform(2.5, 4), rnd.uniform(2, 3), wallm, terr,
                            face=rnd.choice((0, 90)), name=f"house{n}"))
    T.append(k.torus("town_wall", 44, 1.5, (TC.x, TC.y, Z0 + 2.5), wallm, seg=96, minor=6, scale=(1, 1, 2)))
    for o in T:
        k.tag(o, "town")

    # Arjuna sliding head-first down the face, blade dragged into the rock
    H = Vector((1.8, 0.0, -8.0))
    h = k.hero("arjuna", tuple(H), face=-90, pose_name="arms_raised", tag_name="arjuna")
    from moves import arm
    arm(h, "L", (0.3, -0.2, 0.9), (0.2, -0.1, 1.0), (0.1, 0.0, 1.0))
    arm(h, "R", (0.7, 0.2, -0.4), (0.6, -0.3, 0.1), (0.5, -0.5, 0.2))
    h.fingers("L", 85)
    h.key_all(bpy.context.scene.frame_current)
    h.rig.rotation_euler = (math.radians(0), math.radians(160), math.radians(-90))
    bpy.context.view_layer.update()
    hand = A.bone_pt(h, ["hand_fk.L"], "tail") or (H + Vector((-0.5, 0, -1.6)))
    steel = k.mat("blade_steel", (0.85, 0.88, 0.95), 0.2, metal=1.0)
    tip = Vector((0.2, hand.y, hand.z - 0.4))
    k.tag(k.ribbon("arrow_blade", [hand, tip], [0.06, 0.01], steel, up=(0, 1, 0)), "blade")
    white = k.emission("friction_white", (1.0, 1.0, 1.0), 2.4)
    S = [k.ribbon("scrape", [tip + Vector((0.05, 0, 0)), tip + Vector((0.05, 0, 6)), tip + Vector((0.05, 0, 16))], [0.35, 0.25, 0.04],
                  white, up=(1, 0, 0))]
    for j in range(5):
        p = tip + Vector((0.6 + rnd.uniform(0, 1.2), rnd.uniform(-1.2, 1.2), rnd.uniform(0.5, 6)))
        S.append(k.ribbon(f"dust{j}", [p, p + Vector((0.1, 0, rnd.uniform(2, 5)))], [0.12, 0.02], white, up=(1, 0, 0)))
    for o in S:
        o.visible_shadow = False
        k.tag(o, "streak")
    k.tag(A.embers(k, tuple(tip), (0.6, 0.6, 0.6), n=40, color=(1.0, 0.85, 0.4), strength=2.6, seed=3, length=(0.1, 0.3),
                   dir=(1, 0, 0.6)), "streak")

    k.camera((3.8, -3.5, -1.0), (1.2, 22.0, -140.0), lens=24, roll=0)
    k.post(mist=(60, 260, (0.7, 0.82, 0.95), 0.35), bloom=0.3, bloom_threshold=1.2, posterize=12, ink=0.7, vignette=0.2,
           saturation=1.1, contrast=6)
