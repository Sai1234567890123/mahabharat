"""CON-0279 Blender Weight Paint & Armature viewport inspection for stylized chunky hair rigging (Krishna's locks /
Draupadi's unbound hair): close-up 3/4 head-and-shoulders rig bust on dark Blender UI grey showing cobalt-to-red
vertex weight-paint heatmaps across chunky hair clumps and bright armature bone widgets."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Blender Viewport Rig: Chunky Hair Clumps with Weight-Paint Heatmap"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Close-up head-and-shoulders character rig bust in 3/4 view", src="original_shot_description / camera_plan", tags=["hero"], min=0.08),
    dict(item="Stylized chunky hair clumps shaded with cobalt-blue-to-red weight-paint heatmap", src="original_shot_description / lighting_plan", tags=["hair_weights"], min=0.04),
    dict(item="Visible armature bone sticks and joint ring widgets around hair and neck", src="lighting_plan", tags=["bones"], min=0.004),
    dict(item="Dark Blender viewport grey floor grid", src="style palette", tags=["grid"], min=0.12),
    dict(item="Close-up 3/4 portrait bust lens", src="camera_plan", cam=dict(lens_min=40)),
    dict(item="Clean Blender workbench shading with blue-green-yellow-crimson heatmap spectrum over dark viewport grey", src="lighting_plan", visual=True),
]
VISUAL = {5: "pending: ready for L4 render"}


def _weight_heatmap_mat():
    import bpy
    m = bpy.data.materials.new("weight_heatmap")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.85, 0.04, 0.04, 1.0)    # red tip (high jiggle weight)
    el[1].position, el[1].color = 0.95, (0.04, 0.12, 0.78, 1.0)   # cobalt root
    c1 = el.new(0.28); c1.color = (0.95, 0.85, 0.08, 1.0)         # yellow
    c2 = el.new(0.60); c2.color = (0.08, 0.78, 0.25, 1.0)         # emerald green
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.45
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def build(k):
    import _agent4 as a4
    k.render_setup(samples=18, style="3d", exposure=0.1)
    k.world_sky(zenith=(0.11, 0.11, 0.12), horizon=(0.17, 0.17, 0.18), ground=(0.09, 0.09, 0.1), strength=1.2)
    k.sun(azimuth=35, elevation=52, color=(1.0, 0.98, 0.95), strength=2.4, angle=12)
    # dark Blender UI viewport grid floor
    ui_bg = k.mat("blender_ui_grey", (0.14, 0.14, 0.15), rough=0.9)
    grid_line = k.mat("grid_line", (0.24, 0.24, 0.26), rough=0.8)
    grid = [k.plane("vp_floor", 30, 30, (0, 2, 0), ui_bg)]
    for i in range(-6, 7):
        grid.append(k.box(f"gx{i}", (12.0, 0.012, 0.005), (0, i * 0.5, 0.003), grid_line))
        grid.append(k.box(f"gy{i}", (0.012, 12.0, 0.005), (i * 0.5, 0, 0.003), grid_line))
    grid.append(k.box("axis_x", (12.0, 0.018, 0.006), (0, 0, 0.005), k.mat("ax_r", (0.65, 0.15, 0.15))))
    grid.append(k.box("axis_y", (0.018, 12.0, 0.006), (0, 0, 0.005), k.mat("ax_g", (0.15, 0.65, 0.15))))
    for o in grid:
        k.tag(o, "grid")
    # character rig bust
    k.hero("krishna", (0.0, 0.0, 0.0), -25, "stand", scale=1.0, tag_name="hero")
    # chunky sculpted hair clumps with cobalt-to-red weight-paint heatmap
    hm_m = _weight_heatmap_mat()
    clumps = []
    for i, (sx, oy, oz) in enumerate([(-0.18, 0.02, 1.62), (0.18, 0.02, 1.62), (-0.24, 0.08, 1.56), (0.24, 0.08, 1.56), (0.0, 0.14, 1.58)]):
        pts = [(sx * 0.6, oy, oz + 0.08), (sx * 1.15, oy + 0.08, oz - 0.12), (sx * 1.35, oy + 0.14, oz - 0.34)]
        clumps.append(a4.tube(k, pts, 0.065, 0.022, hm_m, name=f"hair_clump{i}", seg=10))
    for o in clumps:
        k.tag(o, "hair_weights")
    # armature bone sticks and widget rings
    bone_cyan = k.emission("bone_widget_cyan", (0.15, 0.85, 1.0), 3.0)
    bone_orange = k.emission("bone_widget_orange", (1.0, 0.58, 0.12), 3.5)
    bones = [
        k.torus("head_wgt", 0.24, 0.008, (0.0, 0.0, 1.66), bone_cyan, rot=(10, 0, 0), seg=32, minor=6),
        k.torus("neck_wgt", 0.16, 0.007, (0.0, 0.0, 1.46), bone_cyan, seg=32, minor=6),
    ]
    for i, sx in enumerate((-0.26, 0.26)):
        bones.append(k.cyl(f"jiggle_bone{i}", 0.012, 0.22, (sx, 0.08, 1.38), bone_orange, seg=4, r2=0.003, rot=(15, sx * 25, 0)))
        bones.append(k.torus(f"jiggle_ring{i}", 0.055, 0.006, (sx * 1.15, 0.1, 1.32), bone_orange, rot=(70, 0, 0), seg=20, minor=6))
    for o in bones:
        o.visible_shadow = False
        k.tag(o, "bones")
    k.light("AREA", (-1.5, -1.8, 2.2), color=(1.0, 0.98, 0.95), energy=140, size=1.8, target=(0, 0, 1.55))
    k.light("AREA", (1.8, 0.8, 2.0), color=(0.78, 0.88, 1.0), energy=100, size=1.5, target=(0, 0, 1.55))
    k.camera((-0.58, -1.25, 1.62), (0.0, 0.0, 1.55), lens=50)
    k.post(contrast=6, saturation=1.15, vignette=0.15)
