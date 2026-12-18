"""Study 146 demo: layered projection backdrop for S1E01 sc01 (Blender 5.x).

blender hermitage_set.blend -b -P layered_backdrop.py -- --stage planes --stage trunk --stage move --save out.blend
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CAM = "CAM_S01_hermitage_dawn"
TRUNK = "Banyan_MainTrunk"
# layer name -> distance from camera in metres (far river/forest, mid treeline, near reeds)
LAYERS = {"far": 60.0, "mid": 25.0, "near": 9.0}


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    stages = [a[i + 1] for i, x in enumerate(a) if x == "--stage"]
    save = a[a.index("--save") + 1] if "--save" in a else None
    return stages or ["planes"], save


def frame_size_at(cam, dist):
    """Width and height of the camera frame at a given distance (perspective camera)."""
    sc = bpy.context.scene
    aspect = sc.render.resolution_x / sc.render.resolution_y
    w = 2.0 * dist * math.tan(cam.data.angle_x / 2.0)  # sensor_fit AUTO, landscape 16:9
    return w, w / aspect


def layer_material(name, path):
    mat = bpy.data.materials.new(f"M_D146_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.extension = "CLIP"
    emit = nt.nodes.new("ShaderNodeEmission")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    mat.surface_render_method = "BLENDED"  # EEVEE Next alpha
    return mat


def stage_planes():
    cam = bpy.data.objects[CAM]
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    for name, dist in LAYERS.items():
        path = os.path.join(HERE, "layers", f"{name}.png")
        if not os.path.exists(path):
            print(f"[d146] skip {name}: {path} missing")
            continue
        w, h = frame_size_at(cam, dist)
        bpy.ops.mesh.primitive_plane_add(size=1.0)
        pl = bpy.context.active_object
        pl.name = f"D146_layer_{name}"
        pl.matrix_world = cam.matrix_world.copy()
        pl.location = cam.matrix_world.translation + fwd * dist
        pl.scale = (w * 1.08, h * 1.08, 1)  # 8 % overscan so the push-in never shows an edge
        pl.data.materials.append(layer_material(name, path))
        pl.visible_shadow = False
        print(f"[d146] {name}: {dist} m, {w:.1f} x {h:.1f} m")
    # planes stay put in world space (facing the frame-1 camera); the camera moves past them


def stage_trunk():
    ob = bpy.data.objects.get(TRUNK)
    if ob is None:
        print(f"[d146] {TRUNK} not in file")
        return
    me = ob.data
    uv = me.uv_layers.get("PAINT_UV") or me.uv_layers.new(name="PAINT_UV")
    me.uv_layers.active = uv
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.get("T_banyan_paint") or bpy.data.images.new("T_banyan_paint", 2048, 2048, alpha=False)
    img.generated_color = (0.45, 0.42, 0.38, 1)
    mat = ob.active_material
    if mat and mat.use_nodes:
        n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = img
        n.location = (-700, 300)
        uvn = mat.node_tree.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "PAINT_UV"
        uvn.location = (-900, 300)
        mat.node_tree.links.new(uvn.outputs["UV"], n.inputs["Vector"])
        mat.node_tree.nodes.active = n  # Quick Edit paints the active image node
    ip = bpy.context.scene.tool_settings.image_paint
    ip.seam_bleed = 4
    ip.screen_grab_size = (1920, 1080)
    print("[d146] trunk ready for Quick Edit (see quick_edit_steps.md)")


def stage_move():
    sc = bpy.context.scene
    cam = bpy.data.objects[CAM]
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, 120
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    cam.keyframe_insert("location", frame=1)
    cam.keyframe_insert("rotation_euler", frame=1)
    cam.location = cam.location + fwd * 0.6  # ~0.6 m dolly in
    cam.rotation_euler.z += math.radians(3)
    cam.keyframe_insert("location", frame=120)
    cam.keyframe_insert("rotation_euler", frame=120)


def main():
    stages, save = args()
    for s in stages:
        {"planes": stage_planes, "trunk": stage_trunk, "move": stage_move}[s]()
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, save))


main()
