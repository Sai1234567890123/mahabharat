"""Runs after a demo script in the same Blender process: renders the resulting scene and optionally saves it.
Env: YD_OUT (dir), YD_CAM, YD_FRAME, YD_SAVE=1, YD_SNAP=0 to skip."""
import bpy, os
o = os.environ.get("YD_OUT"); sc = bpy.context.scene
if o and os.environ.get("YD_SNAP", "1") == "1":
    cam = os.environ.get("YD_CAM", "")
    if cam and cam in bpy.data.objects: sc.camera = bpy.data.objects[cam]
    if sc.camera is None:
        cams = [x for x in bpy.data.objects if x.type == "CAMERA"]
        if cams: sc.camera = cams[0]
    if os.environ.get("YD_FRAME"): sc.frame_set(int(os.environ["YD_FRAME"]))
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type in ("SUBSURF", "MULTIRES") and ob.type == "MESH" and len(ob.data.polygons) > 20000: m.show_render = False
    r = sc.render
    if r.engine == "CYCLES": sc.cycles.samples = min(sc.cycles.samples, 24); sc.cycles.device = "CPU"
    else:
        try: sc.eevee.taa_render_samples = min(sc.eevee.taa_render_samples, 24)
        except Exception: pass
    r.resolution_percentage = max(1, min(100, int(64000 / max(r.resolution_x, 1))))
    r.image_settings.file_format = "PNG"; r.filepath = os.path.join(o, "result.png")
    if sc.camera is not None:
        try:
            bpy.ops.render.render(write_still=True); print("YD_SNAP_OK")
        except Exception as e: print("YD_SNAP_FAIL", e)
    else: print("YD_SNAP_NOCAM")
if o and os.environ.get("YD_SAVE", "0") == "1":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(o, "result.blend"), copy=True, compress=True); print("YD_SAVED")
