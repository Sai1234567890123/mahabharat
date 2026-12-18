"""Grey previs stills + 'too close' check per camera.
blender -b <shot.blend> -P previs_readability.py -- --out <dir> [--max-fill 0.6] [--allow S08,S12]
Blender 5.x. Not run here (no Blender in the study container)."""
import bpy, sys, os, csv, argparse
from collections import Counter
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//previs_grey"); ap.add_argument("--max-fill", type=float, default=0.6)
ap.add_argument("--allow", default=""); ap.add_argument("--grid", type=int, default=24)
a = ap.parse_args(argv)
allow = {s.strip() for s in a.allow.split(",") if s.strip()}
scene = bpy.context.scene
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

# Workbench flat grey look (what the video calls "plain grey preview")
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.6, 0.6, 0.6)
sh.show_cavity = True; sh.show_object_outline = True
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 960, 540, 100
scene.render.image_settings.file_format = "PNG"

depsgraph = bpy.context.evaluated_depsgraph_get()
cams = sorted([o for o in scene.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")], key=lambda o: o.name)
rows = []
for cam in cams:
    shot = cam.name.split("_")[1]  # CAM_S09_broken_tusk -> S09
    scene.camera = cam
    scene.render.filepath = os.path.join(out, f"{shot}_grey.png")
    bpy.ops.render.render(write_still=True)
    # cast a grid of rays through the camera frame and count which object each ray hits first
    frame = cam.data.view_frame(scene=scene)  # 4 corners in camera space
    mw = cam.matrix_world; origin = mw.translation
    tr, br, bl, tl = [mw @ c for c in frame]
    hits = Counter(); n = a.grid
    for i in range(n):
        for j in range(n):
            u, v = (i + 0.5) / n, (j + 0.5) / n
            p = bl + (br - bl) * u + (tl - bl) * v
            ok, loc, nrm, idx, ob, m = scene.ray_cast(depsgraph, origin, (p - origin).normalized())
            hits[ob.name if ok else "<sky>"] += 1
    big, cnt = max(((k, c) for k, c in hits.items() if k != "<sky>"), key=lambda kc: kc[1], default=("<none>", 0))
    fill = cnt / (n * n)
    verdict = "ok" if fill <= a.max_fill or shot in allow else "TOO CLOSE: pull camera back"
    rows.append((cam.name, big, round(fill, 3), verdict)); print(cam.name, big, round(fill, 3), verdict)

with open(os.path.join(out, "readability.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["camera", "biggest_object", "fill", "verdict"]); w.writerows(rows)
print("wrote", os.path.join(out, "readability.csv"))
