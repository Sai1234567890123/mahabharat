"""Dailies: render one shot of a layout file as a versioned, burned-in quick movie and log it.
Blender 5.x: blender -b layout_sc01.blend -P dailies.py -- --shot S09 [--note "..."] [--out dailies]
Not run in the study container (no Blender here)."""
import bpy, sys, os, argparse, datetime, re

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--shot", required=True, help="shot id, e.g. S09")
ap.add_argument("--note", default="")
ap.add_argument("--out", default="dailies", help="folder, relative to the current directory")
a = ap.parse_args(argv)
sc = bpy.context.scene

# shot range from timeline markers: start = this marker, end = next marker - 1 (or scene end)
marks = sorted(sc.timeline_markers, key=lambda m: m.frame)
idx = next((i for i, m in enumerate(marks) if m.name.startswith(a.shot) or
            (m.camera and m.camera.name.startswith(f"LAY_{a.shot}_"))), None)
if idx is None:
    sys.exit(f"dailies: no marker for {a.shot}; markers: {[m.name for m in marks]}")
m = marks[idx]
start = m.frame
end = marks[idx + 1].frame - 1 if idx + 1 < len(marks) else sc.frame_end
cam = m.camera or next((o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith(f"LAY_{a.shot}_")), None)
if cam: sc.camera = cam

# next free version
shot_dir = os.path.abspath(os.path.join(a.out, a.shot)); os.makedirs(shot_dir, exist_ok=True)
vers = [int(x) for f in os.listdir(shot_dir) for x in re.findall(rf"{a.shot}_v(\d+)\.mp4$", f)]
v = max(vers, default=0) + 1
name = f"{a.shot}_v{v:03d}"
today = datetime.date.today().isoformat()

# fast render: Workbench, small, burned-in stamp
r = sc.render
r.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 268, 100   # 2.39:1 like the layout
sc.frame_start, sc.frame_end = start, end
r.use_stamp = True
for k in ("use_stamp_date", "use_stamp_time", "use_stamp_render_time", "use_stamp_memory", "use_stamp_hostname",
          "use_stamp_camera", "use_stamp_lens", "use_stamp_scene", "use_stamp_marker", "use_stamp_filename",
          "use_stamp_sequencer_strip"):
    if hasattr(r, k): setattr(r, k, False)
r.use_stamp_frame = True; r.use_stamp_note = True
r.stamp_note_text = f"{a.shot} v{v:03d} | {today} | {a.note}"
r.stamp_font_size = 12
setattr(r.image_settings, "media_type", "VIDEO") if hasattr(r.image_settings, "media_type") else None; r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "MEDIUM"
r.filepath = os.path.join(shot_dir, name)
r.use_file_extension = True
bpy.ops.render.render(animation=True)

log = os.path.abspath(os.path.join(a.out, "dailies_log.md"))
new = not os.path.exists(log)
with open(log, "a", encoding="utf-8") as f:
    if new:
        f.write("# Dailies log\n\nReview each new row; write notes, then set status to `notes`, `approved` or `cut`.\n\n"
                "| Shot | Version | Date | Frames | Artist note | Review notes | Status |\n|---|---|---|---|---|---|---|\n")
    f.write(f"| {a.shot} | v{v:03d} | {today} | {start}-{end} | {a.note} |  | review |\n")
print(f"dailies: {name}.mp4 frames {start}-{end} -> {shot_dir}")
