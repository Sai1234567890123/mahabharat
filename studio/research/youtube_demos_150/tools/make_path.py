import bpy
cu = bpy.data.curves.new("VillagePath", "CURVE"); cu.dimensions = "3D"
sp = cu.splines.new("POLY"); pts = [(-8, 6, 0), (-3, 9, 0), (3, 10, 0), (9, 8, 0)]
sp.points.add(len(pts) - 1)
for p, c in zip(sp.points, pts): p.co = (*c, 1)
ob = bpy.data.objects.new("VillagePath", cu); bpy.context.scene.collection.objects.link(ob)
