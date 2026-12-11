"""Re-import rigged GLBs in a fresh scene and check bones, skin and animation.

    python3 verify_rig.py glb/IPK_Veh_Ratha_Royal.glb [more.glb ...]

Prints one JSON line per file: bones, skinned meshes, actions (frame range), and how far a wheel vertex
moved between the first frame and mid-animation (points on a wheel axis do not move; see bone_deg_at_quarter).
"""
import json
import math
import sys

import bpy
from mathutils import Vector


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arms = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    res = {"file": path.split("/")[-1], "armatures": len(arms), "meshes": len(meshes)}
    if not arms:
        return res
    arm = arms[0]
    res["bones"] = [b.name for b in arm.data.bones]
    res["skinned_meshes"] = [m.name for m in meshes if any(md.type == "ARMATURE" for md in m.modifiers)]
    res["vertex_groups"] = sorted({g.name for m in meshes for g in m.vertex_groups})
    acts = [a for a in bpy.data.actions]
    res["actions"] = [{"name": a.name, "range": [round(a.frame_range[0], 1), round(a.frame_range[1], 1)]} for a in acts]
    ad = arm.animation_data
    if ad and not ad.action and acts:
        ad.action = acts[0]
    sc = bpy.context.scene
    lo, hi = (acts[0].frame_range if acts else (1, 49))
    # track a point on each animated bone's tail in world space
    moved = {}
    def tails():
        return {b.name: (arm.matrix_world @ b.matrix @ Vector((0, 0.3, 0.0))).copy() for b in arm.pose.bones}
    sc.frame_set(int(lo))
    t0 = tails()
    sc.frame_set(int(lo + (hi - lo) / 4))
    t1 = tails()
    for k in t0:
        moved[k] = round((t1[k] - t0[k]).length, 3)
    res["bone_point_moved_at_quarter"] = moved
    # each bone's pose rotation at a quarter of the action (a wheel turning once per action reads ~90)
    res["bone_deg_at_quarter"] = {b.name: round(math.degrees(b.matrix_basis.to_quaternion().angle), 1)
                                  for b in arm.pose.bones}
    return res


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    for p in args:
        print("VERIFY " + json.dumps(check(p)))
