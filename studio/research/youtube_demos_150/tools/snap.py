"""Render the scene camera (or a given camera) to a small PNG. blender -b f.blend -P snap.py -- out.png [CAM] [frame]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
if len(a) > 1 and a[1] in bpy.data.objects: sc.camera = bpy.data.objects[a[1]]
if sc.camera is None:
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    if cams: sc.camera = cams[0]
if len(a) > 2: sc.frame_set(int(a[2]))
r = sc.render
if r.engine not in ("BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES"): r.engine = "BLENDER_EEVEE"
if r.engine == "CYCLES": sc.cycles.samples = min(sc.cycles.samples, 32)
else:
    try: sc.eevee.taa_render_samples = min(sc.eevee.taa_render_samples, 32)
    except Exception: pass
s = 640 / max(r.resolution_x, 1); r.resolution_percentage = max(1, min(100, int(100 * s)))
r.image_settings.file_format = "PNG"; r.filepath = a[0]
bpy.ops.render.render(write_still=True); print("SNAP_OK", a[0])
