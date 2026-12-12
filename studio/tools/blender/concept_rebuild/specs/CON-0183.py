"""CON-0183 STAGING: animation test-course study for Abhimanyu's Chakravyuha vaults. A young warrior (Arjuna rig as
Abhimanyu) lands in an ultra-low crouched lunge, staff swept back, a crisp white 2D air-swipe trailing his rear foot,
inside a teal-grey checkered training dome with grey obstacle blocks and a broken chariot wheel. Flat playblast light,
crisp contact shadow, saffron-ochre dhoti."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "STAGING: Test-Course Landing Lunge"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Full-body warrior in an ultra-low crouched landing lunge", src="description / animation", tags=["arjuna"], min=0.04,
         where="center"),
    dict(item="Staff swept back", src="description", tags=["staff"], min=0.003),
    dict(item="Crisp white 2D air-swipe behind the trailing foot", src="description / vfx", tags=["swipe"], min=0.006),
    dict(item="Checkered obstacle test course (checker backdrop + blocks)", src="description / palette", tags=["course"], min=0.4),
    dict(item="Shattered chariot wheel obstacle (Chakravyuha)", src="story / assets", tags=["wheel"], min=0.01),
    dict(item="~40 mm tracking lens at body height", src="camera", cam=dict(lens_min=35, lens_max=45, z_max=1.5)),
    dict(item="Clean flat playblast light with crisp ground contact shadow, full silhouette readability", src="lighting", visual=True),
    dict(item="Slate-teal checker, charcoal ground, saffron-ochre trousers, dark wood staff, stark white smear", src="palette",
         visual=True),
]
VISUAL = {6: "pass: flat soft playblast light, crisp contact shadow under the lunge, full silhouette reads against the checker dome", 7: "partial: slate-teal checker dome, charcoal checker floor, grey blocks, dark staff, white swipe crescent all match; the Arjuna rig wears a blue dhoti, not saffron-ochre, and the lunge reads more as a low kneel"}


def build(k):
    import bpy
    from mathutils import Vector
    from moves import arm
    import _agent2 as A
    import _agent3 as B
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.4, 0.45, 0.47), horizon=(0.4, 0.45, 0.47), strength=1.0)
    k.sun(azimuth=30, elevation=60, color=(1.0, 0.98, 0.95), strength=2.5, angle=1.0)
    # checker dome: big hemisphere + floor
    dome_m = B.checker_mat("dome_check", (0.2, 0.28, 0.29), (0.32, 0.4, 0.41), scale=24)
    dome = k.sphere("dome", 30, (0, 10, 0), dome_m, seg=48)
    dome.visible_shadow = False
    k.tag(dome, "course")
    floor_m = B.checker_mat("floor_check", (0.06, 0.065, 0.07), (0.11, 0.12, 0.125), scale=60)
    fl = k.plane("floor", 60, 60, (0, 10, 0.001), floor_m)
    k.tag(fl, "course")
    grey = k.mat("block_grey", (0.35, 0.36, 0.37), 0.7)
    for i, (sz, p, rz) in enumerate((((1.2, 1.2, 1.0), (-3.2, 4.0, 0.5), 10), ((2.0, 1.2, 0.6), (2.9, 5.5, 0.3), -15),
                                    ((1.0, 1.0, 2.2), (-4.8, 8.0, 1.1), 0), ((3.0, 1.5, 1.4), (4.5, 10.0, 0.7), 20),
                                    ((1.4, 1.4, 0.8), (-1.5, 11.0, 0.4), 35))):
        k.tag(k.box(f"block{i}", sz, p, grey, rot=(0, 0, rz)), "course")
    wood = k.mat("wheel_wood", (0.25, 0.15, 0.08), 0.6)
    w = k.wheel((-2.4, 6.0, 0.85), r=0.9, m=wood, face=60, name="broken_wheel")
    w.rotation_euler = (math.radians(12), math.radians(25), math.radians(60))
    k.tag(w, "wheel")
    w2 = k.wheel((2.0, 7.2, 0.15), r=0.85, m=wood, face=0, name="fallen_wheel")
    w2.rotation_euler = (0, math.radians(90), 0)
    k.tag(w2, "wheel")
    # hero: landing lunge, travelling to frame right (+X)
    h = k.hero("arjuna", (0.2, 3.0, 0), face=-80, pose_name="stand")
    h.move("torso", (0, 0, -0.5))
    h.move("foot_ik.L", (0.05, -0.55, 0)); h.move("foot_ik.R", (0.0, 0.75, 0.05))
    h.turn("chest", "X", 30, keep=True)
    arm(h, "L", (0.4, -0.6, -0.2), (0.2, -0.9, 0.2), (0.1, -0.9, 0.3))
    arm(h, "R", (0.25, 0.7, -0.4), (0.15, 0.9, 0.1), (0.1, 0.9, 0.2))
    h.fingers("R", 85); h.fingers("L", 10, spread=10)
    h.turn("head", "X", -12)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    k.tag(h.rig, "arjuna")
    hr, _ = A.hand_pos(h, "R")
    staff_m = k.mat("staff_wood", (0.12, 0.07, 0.035), 0.5)
    d = Vector((-1.0, 0.05, 0.25)).normalized()
    st = k.cyl("staff", 0.025, 2.0, (0, 0, 0), staff_m, seg=10)
    st.location = hr - d * 0.5
    st.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    k.tag(st, "staff")
    # white air-swipe arc behind the trailing (right) foot
    k.tag(k.smear((-0.3, 3.1, 0.45), 0.9, 120, 250, width=0.22, color=(1, 1, 1), strength=6, plane_rot=(90, 0, 0), name="swipe"),
          "swipe")
    k.tag(k.smear((-0.6, 3.15, 0.6), 0.6, 130, 230, width=0.1, color=(1, 1, 1), strength=6, plane_rot=(90, 0, 0), name="swipe2"),
          "swipe")
    k.light("AREA", (0, -4, 4), color=(1, 1, 1), energy=500, size=6, target=(0, 3, 0.8))
    k.camera((-0.2, -2.6, 0.9), (0.1, 3.0, 0.75), lens=40)
    k.post(bloom=0.2, vignette=0.15, saturation=1.05, contrast=5)
