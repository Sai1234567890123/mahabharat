"""CON-0079 Playblast-First Heavy Wrestling Blocking: a Bhima stand-in holds an enemy overhead at the apex of a
shoulder-hoist (the 4-6 frame peak hold), flat grey clay viewport look, side silhouette 50 mm, hard directional cast
shadow, grey clay city blocks behind, crisp 2D black/white debris spikes and floor shatter lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Playblast-First Heavy Wrestling Blocking"
TARGET_CELL = None
# hero min 0.025: the lifted enemy covers his head and arms in the side view
CHECKLIST = [
    dict(item="Heavy hero (Bhima stand-in) at the hoist apex, wide stance, arms locked overhead", src="description / animation", tags=["hero"], min=0.025, where="center"),
    dict(item="Enemy body lifted overhead, belly up", src="description / assets", tags=["enemy"], min=0.012),
    dict(item="Flat grey clay ground and blockout city set", src="lighting / assets", tags=["clay_set"], min=0.2),
    dict(item="2D debris spikes and radial floor shatter lines", src="vfx", tags=["fx"], min=0.004),
    dict(item="Side silhouette 50 mm camera", src="camera", cam=dict(lens_min=45, lens_max=55)),
    dict(item="Flat grey clay viewport look with a hard directional cast shadow", src="lighting / style", visual=True),
    dict(item="Crushing physical weight and combat clarity", src="story_purpose", visual=True),
]
VISUAL = {
    5: 'pass: flat matte-grey clay lifter, floor and dark-grey city blockout under one hard sun; sharp cast shadows from the lifter and the floor slabs',
    6: 'pass: the lifter faces camera in a wide squat with both arms locked overhead and his head clear, the glossy obsidian enemy held belly-up across the frame, black/white 2D debris spikes and floor cracks; the dhoti hides his legs as a bell shape, so the stance reads through the skirt rather than bare legs',
}


def build(k):
    import math
    import random
    import bpy
    import _agent1 as a1
    import _agent2 as a2
    from moves import arm
    rnd = random.Random(79)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.36, 0.38, 0.42), horizon=(0.52, 0.53, 0.55), ground=(0.2, 0.2, 0.2), strength=0.8)
    clay = k.mat("clay", (0.11, 0.11, 0.12), rough=0.6)
    clay_b = k.mat("clay_b", (0.08, 0.08, 0.09), rough=0.6)
    hero_clay = k.mat("hero_clay", (0.6, 0.6, 0.6), rough=0.45, spec=0.5)
    enemy_m = k.mat("enemy_obsidian", (0.03, 0.03, 0.035), rough=0.18, spec=0.8)

    g = k.plane("floor", 160, 160, (0, 0, 0), k.mat("floor", (0.3, 0.3, 0.3), rough=0.9))
    k.tag(g, "clay_set")
    k.tag(k.city_blocks((40, 0), (14, 45), n=110, h=(8, 34), m=clay, seed=3), "clay_set")
    k.tag(k.city_blocks((22, 0), (5, 40), n=40, h=(3, 9), m=clay_b, seed=4), "clay_set")

    # one rig: pose it as the thrown enemy, bake it, then re-pose it as the lifter
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="stand", scale=1.08, tag_name="hero", silhouette=hero_clay)
    arm(h, "L", (0.8, -0.2, 0.3), (0.7, -0.4, 0.5), (0.6, -0.4, 0.6))
    arm(h, "R", (0.9, 0.1, -0.2), (0.6, 0.5, -0.4), (0.5, 0.5, -0.4))
    h.move("foot_ik.L", (0.12, -0.25, 0.25)); h.move("foot_ik.R", (-0.05, 0.2, 0.0))
    h.turn("head", "X", -25, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    meshes = a2.bake_hero(h)
    h.reset()
    h.rig.rotation_euler.z = math.radians(-90)      # lifter turns to the camera: his wide stance reads across the screen
    bpy.context.view_layer.update()
    h.move("torso", (0, 0, -0.26))
    h.move("foot_ik.L", (0.42, -0.05, 0)); h.move("foot_ik.R", (-0.42, 0.05, 0))   # wide sumo power stance
    arm(h, "L", (0.5, -0.05, 0.86), (0.3, -0.05, 0.95), (0.1, 0.0, 1.0))
    arm(h, "R", (0.5, -0.05, 0.86), (0.3, -0.05, 0.95), (0.1, 0.0, 1.0))
    h.fingers("L", 60); h.fingers("R", 60)
    h.turn("head", "X", -22, keep=True)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hz = max(a1.bone_pt(h, ["DEF-hand.L", "ORG-hand.L"], end="tail").z, a1.bone_pt(h, ["DEF-hand.R", "ORG-hand.R"], end="tail").z)
    enemy = a2.place_baked(meshes, (0.0, -0.95, hz + 0.34), name="enemy", scale=1.0)
    enemy.rotation_euler = (math.radians(-90), 0, 0)
    for o in enemy.children:
        o.data.materials.clear()
        o.data.materials.append(enemy_m)
        k.tag(o, "enemy")

    # crisp 2D FX: black/white debris spikes kicked up by the stance, radial shatter lines under his feet
    fx = []
    ink = k.emission("ink_black", (0.0, 0.0, 0.0), 1.0)
    paper = k.emission("fx_white", (1.0, 1.0, 1.0), 1.6)
    for i in range(14):
        y0 = rnd.choice((-1, 1)) * rnd.uniform(0.55, 1.6)
        z0 = rnd.uniform(0.03, 0.55)
        L = rnd.uniform(0.18, 0.5)
        ang = rnd.uniform(20, 70) * (1 if y0 > 0 else -1)
        p0 = (-0.4, y0, z0)
        p1 = (-0.4, y0 + math.copysign(L * math.cos(math.radians(abs(ang))), y0), z0 + L * math.sin(math.radians(abs(ang))))
        fx.append(k.ribbon(f"spike{i}", [p0, p1], [rnd.uniform(0.06, 0.12), 0.0], ink if i % 3 else paper, up=(1, 0, 0)))
    crack = a1.cracks(k, (0.0, 0.0, 0.0), n=10, r=2.4, m=ink, z=0.01, seed=79, width=0.05)
    fx += crack if isinstance(crack, (list, tuple)) else [crack]
    for i in range(6):
        fx.append(k.box(f"slab{i}", (rnd.uniform(0.5, 1.0), rnd.uniform(0.5, 1.0), 0.1), (rnd.uniform(-1.6, 1.0), rnd.uniform(-1.8, 1.8), 0.04),
                        clay_b, rot=(rnd.uniform(-10, 10), rnd.uniform(-10, 10), rnd.uniform(0, 90))))
    for o in fx:
        o.visible_shadow = o.name.startswith("slab")
        k.tag(o, "fx")

    k.sun(azimuth=-125, elevation=38, color=(1, 1, 1), strength=4.0, angle=0.3)
    k.camera((-9.4, -0.3, 0.75), (0, -0.1, 1.45), lens=50)
    k.post(ink=0.5, contrast=8, vignette=0.15)
