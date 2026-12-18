"""Blender 5.x: point the current shot's render output at its 03_post folder as a PNG image sequence, so a fix
re-renders only the broken frames (study 121). Run inside the shot .blend:
  blender -b <shot>.blend -P render_to_sequence.py -- --root C:\\Users\\dharm\\MahabharatBuild\\s1e01 --shot S09_pen_failing_mid_verse --scene 03 [--from 40 --to 52]
"""
import bpy, sys, os, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--root", required=True); ap.add_argument("--shot", required=True); ap.add_argument("--scene", required=True)
ap.add_argument("--from", dest="f0", type=int); ap.add_argument("--to", dest="f1", type=int)
a = ap.parse_args(argv)
sc = bpy.context.scene
out = os.path.join(a.root, "03_post", f"scene{a.scene}", a.shot, "frames")
os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, "")          # frames named 0001.png, 0002.png ...
sc.render.image_settings.file_format = "PNG"
sc.render.use_overwrite = a.f0 is not None          # overwrite only when re-rendering a chosen range
if a.f0 is not None:
    sc.frame_start, sc.frame_end = a.f0, a.f1 or a.f0
print(f"[seq] {a.shot}: frames {sc.frame_start}-{sc.frame_end} -> {out}")
bpy.ops.render.render(animation=True)
