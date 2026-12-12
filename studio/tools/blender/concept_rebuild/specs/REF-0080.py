"""REF-0080 (reel: raw 3D previz playblast, a staff-wielding fighter sprints, vaults off a curved grey ramp with white
wind rings, wall-kicks a dark pillar and soars across a checkerboard sky dome) as a Mahabharata previz: young Arjuna
(the Arjuna rig) mid-vault over a greybox chariot wreck and boulder course, both hands on a brown bamboo staff planted
at the lip of a curved grey ramp, legs tucked in an extreme silhouette pose. Crisp white concentric wind rings burst
from the staff plant, a white slide streak marks the take-off. Untextured grey obstacle primitives, a dark pillar,
a teal-grey checkerboard dome, flat viewport-style shading. Side-profile tracking camera, slightly low. 9:16."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Previz: young Arjuna vaults the greybox course"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Young hero mid-air in an extreme staff-vault silhouette pose", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.03),
    dict(item="Brown staff planted at the take-off", src="start_beats / palette", tags=["staff"], min=0.002),
    dict(item="Curved grey ramp and greybox obstacles (blocks, chariot wreck)", src="art_style / blender_tasks",
         tags=["greybox"], min=0.08),
    dict(item="Dark pillar for the wall-kick", src="start_beats", tags=["pillar"], min=0.01),
    dict(item="Teal-grey checkerboard sky dome", src="art_style / palette", tags=["dome"], min=0.25),
    dict(item="Crisp white concentric wind rings on the vault launch", src="vfx_elements", tags=["rings"], min=0.004),
    dict(item="Side-profile tracking camera, slightly low", src="camera_angle", cam=dict(pitch_min=-2, z_max=2.0)),
    dict(item="Flat viewport playblast look: greyscale blocks, teal-grey checker, mustard/skin/brown character, white FX",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: flat grey playblast look with grey blocks/ramp, greybox wreck, dark pillar, teal-grey checker dome and crisp white rings; the character is the textured Arjuna rig (green/purple costume, not a mustard-trousered blockout) and the vault reads more as a crouch-sit on the staff than an extreme stretched pose",
}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent1 as A
    rnd = random.Random(80)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.4, 0.42, 0.42), horizon=(0.45, 0.46, 0.46), ground=(0.3, 0.3, 0.3), strength=1.0)
    k.sun(azimuth=-30, elevation=45, color=(1.0, 1.0, 1.0), strength=2.5, angle=6)

    # checkerboard dome (self-lit so it reads as the viewport backdrop; open underneath, floor covers the base)
    dome_m = A.checker_mat("dome_check", (0.2, 0.28, 0.29), (0.32, 0.4, 0.41), scale=36, emit=1.0)
    dome = k.sphere("dome", 60, (0, 0, 0), dome_m, seg=48)
    for p in dome.data.polygons:
        p.use_smooth = True
    k.tag(dome, "dome")
    floor_m = A.checker_mat("floor_check", (0.3, 0.31, 0.32), (0.38, 0.39, 0.4), scale=50)
    floor = k.plane("floor", 120, 120, (0, 0, -0.01), floor_m)
    k.tag(floor, "floor")

    grey = k.mat("greybox", (0.5, 0.5, 0.5), 0.8)
    grey_d = k.mat("greybox_dark", (0.33, 0.33, 0.34), 0.8)
    G = []
    # curved ramp: a quarter-pipe profile extruded along Y (built from ribbons stacked)
    pts = []
    for i in range(13):
        t = i / 12
        a = math.radians(90 * t)
        pts.append(Vector((-3.2 + 2.4 * math.sin(a), 0.0, 2.4 * (1 - math.cos(a)))))
    for j, p in enumerate(pts[:-1]):
        q = pts[j + 1]
        c = (p + q) / 2
        L = (q - p).length
        b = k.box(f"ramp{j}", (L + 0.02, 2.4, 0.25), tuple(c + Vector((0.08, 0, -0.1))), grey)
        b.rotation_euler = (0, -math.atan2(q.z - p.z, q.x - p.x), 0)
        G.append(b)
    G.append(k.box("ramp_back", (0.3, 2.4, 2.4), (-0.65, 0, 1.2), grey))
    # greybox blocks + chariot wreck + boulders on the course
    G.append(k.box("block_a", (1.4, 1.6, 1.0), (2.6, 0.6, 0.5), grey))
    G.append(k.box("block_b", (1.0, 1.2, 1.8), (3.6, 4.5, 0.9), grey_d))
    G.append(k.box("block_c", (2.6, 1.8, 0.6), (-4.6, 0.8, 0.3), grey))
    G.append(k.kit("krk_chariot_wreck", (1.3, 3.2, 0), face=80, scale=0.8, m=grey))
    G.append(A.boulder(k, (3.6, -0.6, 0.3), (0.6, 0.55, 0.45), grey, seed=2, name="rock_a"))
    for o in G:
        k.tag(o, "greybox")
    pil = k.cyl("pillar", 0.45, 7.0, (1.75, 2.8, 0), k.mat("pillar_dark", (0.12, 0.12, 0.13), 0.7), seg=24)
    k.tag(pil, "pillar")

    # hero mid-vault above the ramp lip, travelling +X
    hz = 2.9
    h = k.hero("arjuna", (0.15, 0.0, hz), face=90, pose_name="stand", tag_name="arjuna")
    h.move("torso", (0, -0.15, 0.1))
    h.turn("chest", "X", 25, keep=True)
    h.move("foot_ik.L", (0.05, 0.25, 0.65))
    h.move("foot_ik.R", (-0.05, 0.45, 0.35))
    for s in "LR":
        arm(h, s, (0.15, -0.45, -0.85), (0.05, -0.2, -0.95), (0.0, -0.1, -1.0))
        h.fingers(s, 85)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hl = A.bone_pt(h, ["hand_fk.L", "hand.L"], "tail") or Vector((0.4, 0, hz + 0.8))
    hr = A.bone_pt(h, ["hand_fk.R", "hand.R"], "tail") or Vector((0.4, 0, hz + 0.8))
    grip = (Vector(hl) + Vector(hr)) / 2
    plant = Vector((-0.75, 0.0, 2.4))
    d = (grip - plant).normalized()
    staff = A.beam(k, plant, grip + d * 0.5, 0.06, k.mat("staff_brown", (0.35, 0.2, 0.08), 0.6), thick=0.06,
                   name="staff")
    k.tag(staff, "staff")

    # white wind rings at the staff plant (thin, tilted so they read as ellipses, not discs)
    white = k.emission("ring_white", (1.0, 1.0, 1.0), 3.0)
    R = []
    for i, r in enumerate((0.35, 0.65, 0.95, 1.3)):
        t = k.torus(f"ring{i}", r, 0.035 - 0.004 * i, (0, 0, 0), white, seg=64, minor=6)
        t.location = plant + Vector((0.1 * i, -0.05, 0.05 * i))
        t.rotation_euler = (math.radians(70), math.radians(25), 0)
        R.append(t)
    streak = k.ribbon("streak", [Vector((-3.0, -0.3, 0.02)), Vector((-1.6, -0.3, 0.5)), Vector((-0.9, -0.2, 1.7))],
                      [0.02, 0.1, 0.02], white, up=(0, -1, 0))
    R.append(streak)
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rings")

    k.camera((0.05, -6.2, 1.7), (0.05, 0.0, 2.65), lens=40)
    k.light("AREA", (0.5, -5.0, 4.0), color=(1, 1, 1), energy=600, size=3.0, target=(0.3, 0, 3.2))
    k.post(saturation=1.0, contrast=4, vignette=0.1)
