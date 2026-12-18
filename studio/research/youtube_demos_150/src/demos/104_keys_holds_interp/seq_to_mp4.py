"""Study 104 demo: join a rendered frame folder into an MP4 with Blender's Video Sequencer (Blender 5.x).

blender -b -P seq_to_mp4.py -- --frames DIR --mp4 OUT.mp4 [--fps 24]
"""
import sys, os, argparse
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--mp4", required=True)
ap.add_argument("--fps", type=int, default=24)
a = ap.parse_args(argv)

files = sorted(f for f in os.listdir(a.frames) if f.lower().endswith((".png", ".jpg", ".jpeg")))
if not files:
    sys.exit("no frames in " + a.frames)
scn = bpy.context.scene
scn.render.fps = a.fps                                   # video: frame rate must match the render
se = scn.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences    # Blender 5 renamed sequences -> strips
strip = strips.new_image("frames", os.path.join(a.frames, files[0]), channel=1, frame_start=1)
for f in files[1:]:
    strip.elements.append(f)
img = bpy.data.images.load(os.path.join(a.frames, files[0]))
scn.render.resolution_x, scn.render.resolution_y = img.size   # video: "Set Render Size" from the strip
scn.render.resolution_percentage = 100
scn.frame_start, scn.frame_end = 1, len(files)
r = scn.render
setattr(r.image_settings, "media_type", "VIDEO") if hasattr(r.image_settings, "media_type") else None; r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"
r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = "MEDIUM"
r.ffmpeg.audio_codec = "NONE"
r.filepath = a.mp4
bpy.ops.render.render(animation=True)
print("[demo104] wrote", a.mp4)
