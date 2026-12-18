"""Screen-direction / line-of-action check for every shot camera in a set (study 041: Acrylic mirrored clips so
hero and pursuers kept one screen direction; our bible locks screen direction, so check it in layout, before any
render or generation).

Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P screen_direction_check.py -- --left Vyasa_mat --right Ganesha_mat
  blender -b <kurukshetra shot.blend> -P screen_direction_check.py -- --left arjuna_hero_v4 --right karna_hero_v4 --cams CAM_A
Each --left/--right is an object name or a point "x,y,z". For every camera whose name starts with --cams (default
CAM_S), the two points are projected to the frame; the script reports their screen x (0 = left edge, 1 = right) and
flags any camera where LEFT is not left of RIGHT (line crossed), or where either point is off frame.
Writes <blend dir>/screen_direction_report.md. Nothing is changed or saved. Not run in the study container."""
import bpy, sys, os, argparse
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--left", default="-1.45,0.08,0.55", help="must stay screen-left (Vyasa's mat by default)")
ap.add_argument("--right", default="1.45,0.08,0.55", help="must stay screen-right (Ganesha's mat by default)")
ap.add_argument("--cams", default="CAM_S")
ap.add_argument("--allow", default="S08,S12", help="comma list of shot ids where one subject may be absent (inserts)")
a = ap.parse_args(argv)
sc = bpy.context.scene


def point(s):
    ob = bpy.data.objects.get(s)
    if ob:
        return ob.matrix_world.translation.copy() + Vector((0, 0, 0.5 if ob.type != "EMPTY" else 0))
    return Vector([float(v) for v in s.split(",")])


L, R = point(a.left), point(a.right)
allow = {x.strip() for x in a.allow.split(",") if x.strip()}
rows, bad = [], 0
for cam in sorted((o for o in sc.objects if o.type == "CAMERA" and o.name.startswith(a.cams)), key=lambda o: o.name):
    pl, pr = world_to_camera_view(sc, cam, L), world_to_camera_view(sc, cam, R)
    vis = lambda p: 0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0
    shot = cam.name.split("_")[1] if "_" in cam.name else cam.name
    if vis(pl) and vis(pr):
        verdict = "ok" if pl.x < pr.x else "CROSSED"
    elif pl.z > 0 and pr.z > 0 and pl.x < pr.x:
        verdict = "ok (one off frame)"
    else:
        verdict = "CROSSED (behind camera)" if (pl.z <= 0 or pr.z <= 0) and shot not in allow else "insert / one subject"
    if verdict.startswith("CROSSED"):
        bad += 1
    rows.append("| %s | %.2f | %.2f | %s |" % (cam.name, pl.x, pr.x, verdict))

report = ["# Screen direction report", "", "LEFT = %s, RIGHT = %s (screen x: 0 left edge, 1 right edge)" % (a.left, a.right), "",
          "| Camera | LEFT x | RIGHT x | Verdict |", "|---|---|---|---|"] + rows + ["", "Crossed: %d" % bad,
          "Fix a crossed shot by moving the camera back to its side of the line, not by mirroring the render: a mirror",
          "flips asymmetric costume details (Arjuna's sash, Karna's earrings, Ganesha's broken right tusk)."]
path = os.path.join(os.path.dirname(bpy.data.filepath) or ".", "screen_direction_report.md")
try:
    open(path, "w").write("\n".join(report))
except OSError:
    path = os.path.join(bpy.app.tempdir, "screen_direction_report.md"); open(path, "w").write("\n".join(report))
print("\n".join(report))
print("[041] report:", path)
