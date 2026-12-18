import bpy, os
r = bpy.data.objects["KRISHNA_rig"]; bpy.context.view_layer.objects.active = r; r.select_set(True)
bpy.context.scene.frame_set(40)
with bpy.context.temp_override(active_object=r, object=r):
    print("D096", bpy.ops.d096.save_pose_ref())
