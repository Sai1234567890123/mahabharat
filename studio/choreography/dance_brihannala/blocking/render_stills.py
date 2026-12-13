"""A few Cycles CPU key stills of the blocking .blend (640x360, 12 samples, no denoise).
    python3 render_stills.py BLEND OUT_DIR FRAME [FRAME ...]"""
import sys
import bpy

blend, out, frames = sys.argv[1], sys.argv[2], [int(f) for f in sys.argv[3:]]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 12; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.render.threads = 2
sc.render.image_settings.file_format = "JPEG"
for f in frames:
    sc.frame_set(f); sc.render.filepath = f"{out}/cycles_still_f{f:04d}.jpg"
    bpy.ops.render.render(write_still=True)
