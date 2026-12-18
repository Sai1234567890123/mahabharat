"""Save a numbered round snapshot + check render + ROUNDS.md line (study 131). Blender 5.x.
blender -b file.blend -P round_snapshot.py -- [--note "..."] [--turntable]"""
import bpy, os, sys, math, datetime, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--note", default=""); ap.add_argument("--turntable", action="store_true")
a = ap.parse_args(argv)

src = bpy.data.filepath
assert src, "save the working file first"
folder, base = os.path.split(src); stem = os.path.splitext(base)[0]
n = 1
while os.path.exists(os.path.join(folder, f"{stem}_r{n:03d}.blend")):
    n += 1
tag = f"{stem}_r{n:03d}"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, tag + ".blend"), copy=True)   # working file untouched

sc = bpy.context.scene
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 960, 540, 100
checks = []
if a.turntable:
    rig = next((o for o in sc.objects if o.type == "ARMATURE"), None)
    centre = rig.matrix_world.translation if rig else (0, 0, 1)
    cd = bpy.data.cameras.new("SNAP_cam"); cd.lens = 50
    cam = bpy.data.objects.new("SNAP_cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("SNAP_target", None); sc.collection.objects.link(tgt); tgt.location = (centre[0], centre[1], centre[2] + 1.0)
    tc = cam.constraints.new("TRACK_TO"); tc.target = tgt
    for i in range(8):                                   # 8 views, 45 degrees apart
        ang = math.radians(45 * i)
        cam.location = (centre[0] + 5 * math.sin(ang), centre[1] - 5 * math.cos(ang), centre[2] + 1.3)
        path = os.path.join(folder, f"{tag}_turn{i}.png"); sc.render.filepath = path
        bpy.ops.render.render(write_still=True); checks.append(os.path.basename(path))
else:
    path = os.path.join(folder, f"{tag}_check.png"); sc.render.filepath = path
    bpy.ops.render.render(write_still=True); checks.append(os.path.basename(path))

log = os.path.join(folder, "ROUNDS.md")
new = not os.path.exists(log)
with open(log, "a") as fh:
    if new:
        fh.write("| Round | Time (UTC) | Snapshot | Check | Note (what changed; what was NOT checked) |\n|---|---|---|---|---|\n")
    fh.write(f"| {n} | {datetime.datetime.utcnow():%Y-%m-%d %H:%M} | {tag}.blend | {', '.join(checks)} | {a.note} |\n")
print("round", n, "saved:", tag)
