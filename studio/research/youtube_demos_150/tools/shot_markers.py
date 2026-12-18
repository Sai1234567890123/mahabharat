"""Stand-in layout markers: one timeline marker per CAM_Sxx camera, 24 frames apart, bound to that camera."""
import bpy
sc = bpy.context.scene
cams = sorted((o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")), key=lambda o: o.name)
for i, c in enumerate(cams):
    m = sc.timeline_markers.new(c.name[4:7], frame=1 + i * 24); m.camera = c
sc.frame_start, sc.frame_end = 1, len(cams) * 24
print("[markers]", len(cams))
