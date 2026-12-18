import bpy, json
d={"cams":[o.name for o in bpy.data.objects if o.type=="CAMERA"],
"arm":[o.name for o in bpy.data.objects if o.type=="ARMATURE"],
"cols":[c.name for c in bpy.data.collections],
"n":len(bpy.data.objects),"engine":bpy.context.scene.render.engine,
"res":[bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y],
"frames":[bpy.context.scene.frame_start,bpy.context.scene.frame_end],
"some":[o.name for o in bpy.data.objects][:80]}
print("INSPECT", json.dumps(d))
