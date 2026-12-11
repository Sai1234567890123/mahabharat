"""CON-0167 Cavalry rig-check viewport: Arjuna seated on a galloping horse, side profile, in a neutral grey clay
'viewport' with lime/yellow/cyan/red rig control curves, a red constraint vector, axis locators, grid floor and dark UI
bars (pipeline/workbench look for Kurukshetra cavalry and ratha warriors locked to moving mounts)."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Cavalry Rig Check: Rider Locked to a Galloping Mount (Viewport Clay)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armoured rider seated on the mount", src="description", tags=["arjuna"], min=0.02),
    dict(item="Running quadruped mount (galloping horse)", src="description / story_purpose", tags=["horse"], min=0.08),
    dict(item="Bright lime/yellow/cyan rig control curves on rider and mount", src="description / palette", tags=["rig_curves"], min=0.004),
    dict(item="Red constraint / alignment vector lines and locators", src="vfx_elements", tags=["constraint"], min=0.0008),
    dict(item="Grey viewport grid floor and dark UI header/footer bars", src="palette / art_style", tags=["grid", "ui"], min=0.05),
    dict(item="Level side-profile medium-full framing", src="camera_plan", cam=dict(pitch_min=-8, pitch_max=8, z_min=1.0, z_max=2.4)),
    dict(item="Flat neutral clay shading with crisp speculars", src="lighting", visual=True),
]
VISUAL = {6: "pass: neutral grey clay rider/mount with soft studio key, crisp lime/yellow/cyan rig rings, red constraint vector + locator, grid floor and charcoal UI bars; the mount is a horse not a reptile (Kurukshetra cavalry), gallop pose reads only mildly"}
CAM = (0.15, -5.0, 1.5)


def build(k):
    import bpy
    import horse_gaits
    import horse_team
    import moves
    import _agent3
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0, look="AgX - Base Contrast")
    k.world_sky(zenith=(0.24, 0.245, 0.25), horizon=(0.3, 0.305, 0.31), ground=(0.2, 0.2, 0.2), strength=1.0)
    k.sun(azimuth=-35, elevation=50, color=(1, 1, 1), strength=2.0, angle=10)
    k.light("AREA", (-3, -6, 5), color=(1, 1, 1), energy=500, size=6, target=(0, 0, 1.3))
    fl = k.plane("grid_floor", 200, 200, (0, 0, 0), k.mat("grid_grey", (0.22, 0.22, 0.225), 0.9))
    k.tag(fl, "grid")
    line = k.emission("grid_line", (0.12, 0.12, 0.13), 1.0)
    G = []
    for i in range(-15, 16):
        G.append(k.box(f"gx{i}", (0.02, 60, 0.002), (i, 15, 0.001), line))
        G.append(k.box(f"gy{i}", (60, 0.02, 0.002), (0, i + 15, 0.001), line))
    G.append(k.box("gaxis_x", (60, 0.04, 0.003), (0, 0, 0.002), k.emission("axis_red", (0.6, 0.12, 0.1), 1.0)))
    G.append(k.box("gaxis_y", (0.04, 60, 0.003), (0, 15, 0.002), k.emission("axis_green", (0.25, 0.55, 0.15), 1.0)))
    for o in G:
        k.tag(o, "grid")
    clay_h = k.mat("clay_mount", (0.36, 0.4, 0.3), 0.45, spec=0.6)          # muted olive/sage hide
    clay_r = k.mat("clay_rider", (0.72, 0.72, 0.7), 0.35, spec=0.7)         # off-white armour
    horse = horse_team._rigged_horse("bay", "mount")
    horse.location = (0, 0, 0); horse.rotation_euler = (0, 0, math.radians(90))
    horse_gaits.pose(horse, "gallop", 0.45)
    k.set_mat(horse, clay_h)
    k.tag(horse, "horse")
    f = bpy.context.scene.frame_current
    h = k.hero("arjuna", (0.1, 0, 0.62), face=90, pose_name="stand", silhouette=clay_r)
    h.reset()
    from moves import arm
    arm(h, "L", (0.15, -0.6, -0.6), (0.05, -1, 0.05), (0, -1, 0)); arm(h, "R", (0.15, -0.6, -0.6), (0.05, -1, 0.05), (0, -1, 0))
    h.move("foot_ik.L", (0.3, 0.15, 0.45)); h.move("foot_ik.R", (-0.3, 0.15, 0.45))
    h.turn("chest", "X", 12, keep=True)
    h.key_all(f)
    _agent3.no_hero_subsurf()
    bpy.context.view_layer.update()
    # rig gizmos: control rings (lime/yellow/cyan), red constraint vector + locators
    lime, yel, cyan, red = [k.emission(f"nurbs_{n}", c, 3.0) for n, c in
                            (("lime", (0.4, 1.0, 0.1)), ("yel", (1.0, 0.9, 0.1)), ("cyan", (0.1, 0.9, 1.0)), ("red", (1.0, 0.08, 0.05)))]
    R = []
    hip = h.rig.matrix_world @ h.pb["DEF-spine"].head if "DEF-spine" in h.pb else Vector((0.1, 0, 1.6))
    R.append(k.torus("rc_hips", 0.38, 0.012, hip, yel, rot=(0, 0, 0), seg=48, minor=4))
    R.append(k.torus("rc_chest", 0.3, 0.012, hip + Vector((0, 0, 0.45)), lime, seg=48, minor=4))
    R.append(k.torus("rc_saddle", 0.55, 0.014, (0.1, 0, 1.45), cyan, seg=48, minor=4, scale=(1.4, 1, 1)))
    for nm, sz, lc in (("a", (2.6, 0.03, 0.012), (0, -0.6, 0.02)), ("b", (2.6, 0.03, 0.012), (0, 0.6, 0.02)),
                       ("c", (0.03, 1.2, 0.012), (-1.3, 0, 0.02)), ("d", (0.03, 1.2, 0.012), (1.3, 0, 0.02))):
        R.append(k.box("rc_root_" + nm, sz, lc, lime))
    for i, x in enumerate((-0.9, -0.3, 0.35, 0.9)):
        R.append(k.torus(f"rc_spine{i}", 0.42, 0.01, (x, 0, 1.25 + 0.06 * i), lime, rot=(0, 90, 0), seg=40, minor=4))
    for i, x in enumerate((-0.7, -0.5, 0.6, 0.8)):
        R.append(k.torus(f"rc_hoof{i}", 0.16, 0.01, (x, (-0.2 if i % 2 else 0.2), 0.05), yel, seg=32, minor=4))
    R.append(k.torus("rc_head", 0.25, 0.012, (1.35, 0, 1.75), cyan, rot=(0, 60, 0), seg=40, minor=4))
    for o in R:
        o.visible_shadow = False
        k.tag(o, "rig_curves")
    C = [k.arrow((0.1, 0, 1.45), hip + Vector((0, 0, 0.02)), r=0.025, m=red, name="constraint_vec"),
         k.arrow((-1.6, 0, 1.0), (0.1, 0, 1.45), r=0.02, m=red, name="constraint_vec2")]
    for p in ((0.1, 0, 1.45), (-1.6, 0, 1.0)):
        for ax in ((0.35, 0.025, 0.025), (0.025, 0.35, 0.025), (0.025, 0.025, 0.35)):
            C.append(k.box("locator", ax, p, red))
    for o in C:
        o.visible_shadow = False
        k.tag(o, "constraint")
    cam = k.camera(CAM, (0.15, 0, 1.2), lens=34)
    # dark charcoal UI header / footer bars, parented to the camera
    ui = k.emission("ui_charcoal", (0.03, 0.03, 0.035), 1.0)
    hh = 36 / 34 * 9 / 16 / 2 - 0.02
    for name, yy in (("ui_header", hh), ("ui_footer", -hh)):
        b = k.plane(name, 1.3, 0.05, (0, yy, -1.0), ui)
        b.parent = cam
        k.tag(b, "ui")
        for j in range(6):
            t = k.plane(f"{name}_btn{j}", 0.05, 0.022, (-0.52 + j * 0.065, yy, -0.999), k.emission(f"ui_btn{j}", (0.25, 0.25, 0.27), 1.0))
            t.parent = cam
            k.tag(t, "ui")
    k.post(bloom=0.2, bloom_threshold=1.5, saturation=1.0, contrast=4)
