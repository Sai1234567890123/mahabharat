"""Study 149 demo: double-sphere eyes (textured eyeball + clear glossy cornea) for a hero head (Blender 5.x).

blender hero.blend -b -P double_eye.py -- --landmarks landmarks.json --iris iris.png --save out.blend
landmarks.json needs "eye_L" and "eye_R" centres in world metres and optionally "eye_radius" (default 0.012).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arg = lambda n, d=None: a[a.index(n) + 1] if n in a else d
L = json.load(open(arg("--landmarks", "landmarks.json")))
IRIS = arg("--iris")
SAVE = arg("--save")
R = float(L.get("eye_radius", 0.012))


def eyeball_mat():
    m = bpy.data.materials.new("M_eye_ball")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)          # white sclera; iris image on top
    b.inputs["Roughness"].default_value = 0.35
    if IRIS and os.path.exists(IRIS):
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(IRIS)
        t.extension = "CLIP"
        # project the iris straight onto the front cap (object space), not along the sphere's equirect UVs,
        # which put the top row of the image (white) on the cap
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (0.5, 0.5, 0)
        mp.inputs["Scale"].default_value = (1 / (1.7 * R), 1 / (1.7 * R), 1)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


def cornea_mat():
    m = bpy.data.materials.new("M_eye_cornea")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.376
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Alpha"].default_value = 0.15                       # EEVEE: mostly see-through, keeps the glint
    m.surface_render_method = "BLENDED"
    return m


rig = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
mb, mc = eyeball_mat(), cornea_mat()
for side in "LR":
    c = Vector(L[f"eye_{side}"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R, location=c)
    ball = bpy.context.active_object
    ball.name = f"EYE_ball.{side}"
    ball.rotation_euler = (math.radians(90), 0, 0)              # pole faces -Y (front): iris cap
    # push the iris cap in a little, as in the video, so the cornea bulges over it
    for v in ball.data.vertices:
        if v.co.z > R * 0.8:
            v.co.z -= R * 0.12
    ball.data.materials.append(mb)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R * 1.04, location=c)
    cor = bpy.context.active_object
    cor.name = f"EYE_cornea.{side}"
    cor.data.materials.append(mc)
    bpy.ops.object.shade_smooth()
    for o in (ball, cor):
        if rig and "DEF-spine.006" in rig.data.bones:
            mw = o.matrix_world.copy()
            o.parent, o.parent_type, o.parent_bone = rig, "BONE", "DEF-spine.006"
            o.matrix_world = mw
print("[d149] eyes built at", L["eye_L"], L["eye_R"])
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
