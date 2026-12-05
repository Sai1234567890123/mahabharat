"""Turn TRELLIS .glb models into Unreal-ready FBX + base-colour PNG at real-world size.

blender -b --factory-startup -P glb_to_fbx.py -- <in_dir> <out_dir> name=height_m [name=height_m ...]
Writes SM_<name>.fbx and T_<name>_BaseColor.png (the names import_trellis.py expects).
"""
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
IN, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
jobs = dict(a.split("=") for a in argv[2:])
done = {}
for name, h in jobs.items():
    src = os.path.join(IN, f"{name}_1536.glb")
    if not os.path.exists(src):
        src = os.path.join(IN, f"{name}_1024.glb")
    if not os.path.exists(src):
        print("MISSING", name)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in bpy.context.scene.objects:
        o.select_set(o in meshes)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = float(h) / max(1e-6, mx.z - mn.z)
    ob.data.transform(__import__("mathutils").Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
    ob.scale = (s, s, s)
    bpy.ops.object.transform_apply(scale=True)
    # base-colour texture out of the glTF material
    img = None
    for slot in ob.material_slots:
        if slot.material and slot.material.use_nodes:
            for n in slot.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img = img or n.image
    if img:
        img.filepath_raw = os.path.join(OUT, f"T_{name}_BaseColor.png")
        img.file_format = "PNG"
        img.save()
    path = os.path.join(OUT, f"SM_{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE")
    d = ob.dimensions
    done[name] = [round(d.x, 1), round(d.y, 1), round(d.z, 1), bool(img)]
print("CONVERTED", done)
