"""Simple muscle simulation for a hero rig (study 091, FxForge "MONSTER in 1h vs 10h vs 100h").

His method: a few muscle objects ride the armature, carry a cloth sim for jiggle and settle, and the body
follows them through a Surface Deform modifier limited by a weight-painted mask. Same here on a Rigify rig:

  1. one ellipsoid per listed DEF bone (biceps, pecs, thighs), joined into one "MUSCLES" mesh,
     skinned 100 % to its bone, core vertices pinned
  2. cloth on MUSCLES (stiff, light, pinned core -> only the surface wobbles)
  3. body vertex group "muscle_mask" = falloff around each ellipsoid
  4. Surface Deform (target MUSCLES, vertex group muscle_mask) after the body's Armature modifier, bound

  blender -b bhima_rig.blend -P muscle_jiggle.py -- --body BHIMA_body --rig BHIMA_rig [--strength 0.6]
Blender 5.x. Saves <file>_muscles.blend. Cloth bakes on playback / Bake in the Physics tab.
"""
import argparse
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

# bone -> (offset along bone 0..1, radius x/y/z in metres, offset toward the front in metres)
MUSCLES = {
    "DEF-upper_arm.L": (0.45, (0.045, 0.045, 0.10), 0.02),
    "DEF-upper_arm.R": (0.45, (0.045, 0.045, 0.10), 0.02),
    "DEF-spine.003":   (0.55, (0.13, 0.05, 0.08), 0.07),   # chest / pectorals
    "DEF-thigh.L":     (0.35, (0.07, 0.07, 0.16), 0.03),
    "DEF-thigh.R":     (0.35, (0.07, 0.07, 0.16), 0.03),
}


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--body", required=True)
    p.add_argument("--rig", required=True)
    p.add_argument("--strength", type=float, default=0.6, help="Surface Deform strength (0 = off)")
    p.add_argument("--falloff", type=float, default=0.06, help="mask falloff in metres outside each muscle")
    return p.parse_args(argv)


def build_muscles(rig):
    me = bpy.data.meshes.new("MUSCLES")
    ob = bpy.data.objects.new("MUSCLES", me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    groups = {}  # bone -> list of vertex indices
    shapes = []  # (centre, radii, matrix) for the body mask
    for bone_name, (t, radii, fwd) in MUSCLES.items():
        pb = rig.pose.bones.get(bone_name)
        if pb is None:
            print("skip missing bone", bone_name)
            continue
        bone = rig.data.bones[bone_name]
        head = rig.matrix_world @ bone.head_local
        tail = rig.matrix_world @ bone.tail_local
        axis = (tail - head).normalized()
        front = (rig.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()  # Rigify faces -Y
        centre = head.lerp(tail, t) + front * fwd
        rot = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mat = Matrix.Translation(centre) @ rot @ Matrix.Diagonal((*radii, 1.0))
        before = len(bm.verts)
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=mat)
        groups[bone_name] = list(range(before, len(bm.verts)))
        shapes.append((centre, max(radii)))
    bm.to_mesh(me)
    bm.free()
    for bone_name, idx in groups.items():
        vg = ob.vertex_groups.new(name=bone_name)
        vg.add(idx, 1.0, "REPLACE")
    # pin group: vertices nearest each muscle axis stay locked to the bone, the surface may swing
    pin = ob.vertex_groups.new(name="pin")
    for bone_name, idx in groups.items():
        c = sum((me.vertices[i].co for i in idx), Vector()) / len(idx)
        far = max((me.vertices[i].co - c).length for i in idx)
        for i in idx:
            pin.add([i], 1.0 - min(1.0, (me.vertices[i].co - c).length / far) ** 2, "REPLACE")
    arm = ob.modifiers.new("Armature", "ARMATURE")
    arm.object = rig
    cloth = ob.modifiers.new("Jiggle", "CLOTH")
    s = cloth.settings
    s.quality = 6
    s.mass = 0.15
    s.tension_stiffness = s.compression_stiffness = 40.0
    s.bending_stiffness = 5.0
    s.vertex_group_mass = "pin"           # pinned core follows the bone
    s.pin_stiffness = 1.0
    s.use_internal_springs = True         # keeps the volume, like a muscle belly
    s.use_pressure = True
    s.uniform_pressure_force = 2.0
    cloth.collision_settings.use_collision = False
    ob.display_type = "WIRE"
    ob.hide_render = True
    return ob, shapes


def body_mask(body, shapes, falloff):
    vg = body.vertex_groups.get("muscle_mask") or body.vertex_groups.new(name="muscle_mask")
    mw = body.matrix_world
    for v in body.data.vertices:
        p = mw @ v.co
        w = 0.0
        for centre, r in shapes:
            d = (p - centre).length - r
            w = max(w, 1.0 - max(0.0, d) / falloff)
        if w > 0:
            vg.add([v.index], min(1.0, w), "REPLACE")
    return vg.name


def main():
    a = args()
    body, rig = bpy.data.objects[a.body], bpy.data.objects[a.rig]
    rig.data.pose_position = "REST"  # bind in rest pose
    bpy.context.view_layer.update()
    muscles, shapes = build_muscles(rig)
    mask = body_mask(body, shapes, a.falloff)
    sd = body.modifiers.new("MuscleDeform", "SURFACE_DEFORM")
    sd.target = muscles
    sd.vertex_group = mask
    sd.strength = a.strength
    # Surface Deform must sit right after the Armature modifier
    arm_idx = next((i for i, m in enumerate(body.modifiers) if m.type == "ARMATURE"), -1)
    body.modifiers.move(body.modifiers.find(sd.name), arm_idx + 1)
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    rig.data.pose_position = "POSE"
    print("muscles:", len(shapes), "mask:", mask, "bound:", sd.is_bound)
    if bpy.data.filepath:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace(".blend", "_muscles.blend"), copy=True)


main()
