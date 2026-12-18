import bpy, json, sys
rig = bpy.data.objects["KRISHNA_rig"]; h = bpy.data.objects["KRISHNA_head"]
rig.data.pose_position = "REST"; bpy.context.view_layer.update()
hb = rig.data.bones["head"]; base = rig.matrix_world @ hb.head_local
dg = bpy.context.evaluated_depsgraph_get(); he = h.evaluated_get(dg); me = he.to_mesh()
ws = [he.matrix_world @ v.co for v in me.vertices]
band = [p for p in ws if base.z < p.z < base.z + 0.2 and abs(p.x - base.x) < 0.02]
nose = min(band, key=lambda p: p.y)
z = nose.z + 0.04; y = nose.y + 0.035
L = {"eye_L": [base.x + 0.031, y, z], "eye_R": [base.x - 0.031, y, z], "eye_radius": 0.012, "nose": list(nose)}
json.dump(L, open(sys.argv[sys.argv.index("--") + 1], "w")); print("LM", L)
