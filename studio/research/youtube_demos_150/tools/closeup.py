import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:]; x, y, z = map(float, a[1].split(","))
sc = bpy.context.scene
c = bpy.data.objects.new("CU", bpy.data.cameras.new("CU")); sc.collection.objects.link(c)
c.location = (x, y - float(a[2]) if len(a) > 2 else y - 0.55, z); c.rotation_euler = (math.radians(90), 0, 0); c.data.lens = 85; sc.camera = c
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100
sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print("CU_OK")
