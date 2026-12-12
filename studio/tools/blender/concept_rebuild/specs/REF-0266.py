"""REF-0266 rig snapping demo as a Mahabharata lookdev frame: Arjuna (rigged hero, clay re-skin) seated on a white
war horse (kit horse, clay re-skin) in a grey Blender-style viewport, side three-quarter, medium-full framing.
Lime-green / yellow wireframe control boxes on pelvis, chest, hands, feet and the saddle, an octahedral spine bone
chain, red constraint lines locking the pelvis to the saddle locator, RGB axis locators, viewport grid floor, dark
charcoal UI header/footer/tool shelf and an open "align to target" pop-up menu."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Locking Arjuna to the Saddle: Rig Snap Viewport"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Armored rider seated atop the quadruped mount", src="camera_angle / shot_scale", tags=["rider", "mount"],
         min=0.03),
    dict(item="Lime-green / yellow wireframe control boxes on the rig", src="start_beats / middle_beats", tags=["controls"],
         min=0.006),
    dict(item="Red constraint / alignment vector lines and pivot locators", src="lighting / vfx_elements",
         tags=["constraints"], min=0.002),
    dict(item="Spine and limb bones locked to the mount's back", src="end_beats", tags=["bones"], min=0.002),
    dict(item="Dark charcoal UI header / footer and the alignment menu", src="palette / start_beats", tags=["ui"], min=0.06),
    dict(item="Steady side three-quarter medium-full viewport framing", src="camera_angle", cam=dict(lens_max=45)),
    dict(item="Flat neutral clay shading with high-contrast green/yellow gizmos", src="lighting / art_style", visual=True),
    dict(item="Viewport grey, charcoal UI, lime/yellow cages, red vector lines", src="palette", visual=True),
]
VISUAL = {
    6: "pass: flat neutral clay rider and horse under soft even light, crisp lime and yellow wire control boxes pop against them",
    7: "pass: mid-grey viewport with grid, charcoal header/footer/tool shelf and pop-up menu, lime/yellow cages, red constraint lines and locator",
}
# no Blender UI text is drawn (menus are blank bars); the hero is re-skinned to one clay material


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A2
    import _agent4 as A4
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.17, 0.17, 0.18), horizon=(0.24, 0.24, 0.25), ground=(0.2, 0.2, 0.2), strength=1.0)
    clay = k.mat("clay", (0.55, 0.55, 0.56), 0.75)
    # viewport floor and grid lines
    k.plane("vp_floor", 60, 60, (0, 0, -0.005), k.mat("vp_floor_m", (0.16, 0.16, 0.17), 0.9, spec=0.1))
    gm = k.emission("grid_m", (0.26, 0.26, 0.27), 1.0)
    G = []
    for i in range(-12, 13):
        G.append(k.box(f"gx{i}", (24, 0.012, 0.004), (0, i, 0.0), gm))
        G.append(k.box(f"gy{i}", (0.012, 24, 0.004), (i, 0, 0.0), gm))
    G.append(k.box("axis_x", (24, 0.03, 0.006), (0, 0, 0.002), k.emission("axx", (0.6, 0.15, 0.15), 1.0)))
    G.append(k.box("axis_y", (0.03, 24, 0.006), (0, 0, 0.002), k.emission("axy", (0.35, 0.55, 0.15), 1.0)))
    g = k.join(G, "vp_grid"); g.visible_shadow = False
    k.tag(g, "ground_grid")
    # mount: kit white horse re-skinned clay, facing -Y, back ~1.45 m
    k.tag(k.kit("krk_horse_white", (0, 0, 0), 0, 1.0, clay), "mount")
    # rider: Arjuna, straddling pose, clay re-skin
    h = k.hero("arjuna", (0, 0.05, 1.0), face=0, pose_name="stand", tag_name="rider")
    from moves import arm
    h.move("torso", (0, 0.0, -0.42))
    h.move("foot_ik.L", (-0.3, -0.12, -0.35)); h.move("foot_ik.R", (0.3, -0.12, -0.35))
    arm(h, "L", (-0.15, -0.3, -0.9), (0.1, -0.95, -0.2), (0.0, -0.95, -0.2))
    arm(h, "R", (-0.15, -0.3, -0.9), (0.1, -0.95, -0.2), (0.0, -0.95, -0.2))
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    A4.no_hero_subsurf()
    A2.reskin_hero(h, clay)
    W = lambda b: (h.rig.matrix_world @ h.pb[b].matrix).translation.copy()
    pel, chest, neck, head = W("torso"), W("chest"), W("neck"), W("head")
    # control boxes: yellow on the core, lime green on the extremities and the saddle
    yel = k.emission("ctl_yellow", (1.0, 0.85, 0.05), 2.0)
    grn = k.emission("ctl_green", (0.35, 1.0, 0.1), 2.0)
    C = [A4.wire_box(k, "ctl_pelvis", (0.6, 0.5, 0.25), tuple(pel), yel, 0.018),
         A4.wire_box(k, "ctl_chest", (0.55, 0.42, 0.3), tuple(chest + Vector((0, 0, 0.1))), yel, 0.018),
         A4.wire_box(k, "ctl_head", (0.3, 0.3, 0.32), tuple(head + Vector((0, 0, 0.12))), grn, 0.014),
         A4.wire_box(k, "ctl_saddle", (0.7, 0.9, 0.18), (0, 0.05, 1.5), grn, 0.02)]
    for s in "LR":
        C.append(A4.wire_box(k, f"ctl_hand{s}", (0.16, 0.16, 0.16), tuple(W(f"hand_fk.{s}")), grn, 0.012))
        C.append(A4.wire_box(k, f"ctl_foot{s}", (0.2, 0.3, 0.14), tuple(W(f"foot_ik.{s}")), yel, 0.014))
    for i, (y, z) in enumerate(((-0.75, 1.75), (0.75, 1.5), (-1.15, 1.95))):
        C.append(A4.wire_box(k, f"ctl_mount{i}", (0.55, 0.45, 0.45), (0, y, z), grn, 0.016))
    for o in C:
        k.tag(o, "controls")
    # spine / neck bone chain (octahedral, light green selected)
    bm = k.emission("bone_m", (0.6, 1.0, 0.55), 1.6)
    B = [A4.bone_octa(k, pel, chest, bm, "bone_spine"), A4.bone_octa(k, chest, neck, bm, "bone_neck"),
         A4.bone_octa(k, neck, head + Vector((0, 0, 0.2)), bm, "bone_head"),
         A4.bone_octa(k, Vector((0, 1.2, 1.4)), Vector((0, 0.05, 1.5)), bm, "bone_back"),
         A4.bone_octa(k, Vector((0, 0.05, 1.5)), Vector((0, -0.9, 1.75)), bm, "bone_withers")]
    for s in "LR":
        B.append(A4.bone_octa(k, pel, W(f"foot_ik.{s}"), bm, f"bone_leg{s}"))
        B.append(A4.bone_octa(k, chest, W(f"hand_fk.{s}"), bm, f"bone_arm{s}"))
    for o in B:
        o.visible_shadow = False
        k.tag(o, "bones")
    # red constraint lines + alignment vectors + axis locators
    red = k.emission("constraint_red", (1.0, 0.08, 0.05), 2.5)
    saddle = Vector((0, 0.05, 1.5))
    L = [A4.line_bar(k, pel, saddle, 0.045, red, "con_pelvis"),
         A4.line_bar(k, saddle + Vector((0, 0, -0.1)), saddle + Vector((0, 0, 1.6)), 0.035, red, "con_up"),
         A4.line_bar(k, saddle, saddle + Vector((0, -1.4, 0.0)), 0.035, red, "con_fwd")]
    for s in "LR":
        L.append(A4.line_bar(k, W(f"foot_ik.{s}"), saddle, 0.03, red, f"con_foot{s}"))
    L += [A4.axis_locator(k, tuple(saddle), 0.8, 0.04, "loc_saddle"), A4.axis_locator(k, tuple(pel), 0.6, 0.035, "loc_pelvis")]
    for o in L:
        k.tag(o, "constraints")
    # flat clay light: big soft key + fill
    k.sun(azimuth=-40, elevation=55, color=(1, 1, 1), strength=2.0, angle=20)
    k.light("AREA", (-4, -5, 4), color=(1, 1, 1), energy=400, size=6, target=(0, 0, 1.2))
    cam = k.camera((-3.0, -2.3, 2.15), (0, -0.15, 1.55), lens=30)
    ui = A4.cam_overlay(k, cam, [
        (0.0, 0.94, 1.0, 1.0, (0.035, 0.035, 0.04), 1.0),      # header
        (0.0, 0.0, 1.0, 0.07, (0.03, 0.03, 0.035), 1.0),       # footer / timeline
        (0.0, 0.07, 0.08, 0.94, (0.045, 0.045, 0.05), 1.0),    # tool shelf
        (0.60, 0.70, 0.97, 0.93, (0.07, 0.07, 0.075), 1.0),    # align pop-up menu
        (0.61, 0.865, 0.96, 0.895, (0.22, 0.4, 0.75), 1.0),    # highlighted "align to target" row
        (0.61, 0.82, 0.96, 0.835, (0.16, 0.16, 0.17), 1.0),
        (0.61, 0.78, 0.96, 0.795, (0.16, 0.16, 0.17), 1.0),
        (0.61, 0.74, 0.96, 0.755, (0.16, 0.16, 0.17), 1.0),
        (0.61, 0.715, 0.96, 0.725, (0.16, 0.16, 0.17), 1.0),
        (0.015, 0.86, 0.065, 0.90, (0.2, 0.2, 0.22), 1.0),
        (0.015, 0.80, 0.065, 0.84, (0.2, 0.2, 0.22), 1.0),
        (0.015, 0.74, 0.065, 0.78, (0.22, 0.4, 0.75), 1.0),
        (0.10, 0.03, 0.95, 0.036, (0.9, 0.55, 0.15), 1.0),     # keyframe track
        (0.02, 0.955, 0.2, 0.985, (0.12, 0.12, 0.13), 1.0),
    ], d=0.3, name="ui")
    for o in ui:
        k.tag(o, "ui")
    k.post(bloom=0.05, contrast=4, saturation=1.0, vignette=0.05)
