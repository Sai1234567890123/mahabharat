"""Height line-up + anchor still per shot (study 119, Jack Vs. AI claymation pipeline), Blender 5.x.

The video's two continuity fixes were (1) a height-comparison line-up so the model never guesses who is taller,
and (2) an 'anchor still' per scene (characters already placed in the set) before any motion is made.
We rebuild both in Blender, free, from the heights in our passports:
  vyasa 170 cm (seated sukhasana), ganesha 195 cm (seated), brahma 200 cm standing-equivalent, 150 cm on lotus.

Run (headless):
  blender -b C:\\Users\\dharm\\MahabharatBuild\\hermitage\\hermitage_set.blend -P height_lineup.py -- --mode lineup
  blender -b <same> -P height_lineup.py -- --mode anchor --shot S06
Outputs next to the .blend: lineup_S1E01.png (orthographic, grey ground, 10 cm grid) and anchor_<shot>.png
(the shot camera from set_cameras.md with scaled stand-ins on their staging marks).
"""
import bpy, sys, os, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="lineup"); ap.add_argument("--shot", default="S06")
a = ap.parse_args(argv)

# name: (standing height m, seated height m, colour, staging mark from set_cameras.md)
CAST = {
    "vyasa":   (1.70, 0.92, (0.55, 0.42, 0.30, 1), (-1.45, 0.08, 0.03)),
    "ganesha": (1.95, 1.15, (0.80, 0.45, 0.25, 1), (1.45, 0.08, 0.03)),
    "brahma":  (2.00, 1.50, (0.95, 0.80, 0.45, 1), (0.0, 1.5, 0.9)),   # on the lotus above the altar
}
# Shot cameras (location, target, lens) copied from studio/episodes/s1e01_the_scribe/sc01/set_cameras.md
SHOTS = {
    "S03": ((0.0, -5.2, 1.35), (0.0, 1.8, 1.58), 35, ["vyasa", "brahma"]),
    "S06": ((0.0, -5.4, 1.36), (0.0, 0.4, 0.86), 35, ["vyasa", "ganesha"]),
    "S10": ((0.0, -3.95, 1.12), (0.0, 0.15, 0.50), 48, ["vyasa", "ganesha"]),
}
sc = bpy.context.scene

def mat(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
    return m

def standin(name, h, rgba, loc):
    """Capsule body + sphere head scaled to height h (head = h/7, as a readable proxy, not a model)."""
    bpy.ops.mesh.primitive_cylinder_add(radius=h * 0.12, depth=h * 0.8, location=(loc[0], loc[1], loc[2] + h * 0.4))
    body = bpy.context.object; body.name = f"H_{name}_body"; body.data.materials.append(mat(f"H_{name}", rgba))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=h / 14, location=(loc[0], loc[1], loc[2] + h * 0.8 + h / 14))
    head = bpy.context.object; head.name = f"H_{name}_head"; head.data.materials.append(mat(f"H_{name}", rgba))
    return body, head

def camera(loc, target, lens, ortho=None):
    cam = bpy.data.objects.new("H_CAM", bpy.data.cameras.new("H_CAM")); sc.collection.objects.link(cam)
    cam.location = loc; cam.data.lens = lens
    if ortho: cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    tgt = bpy.data.objects.new("H_TGT", None); sc.collection.objects.link(tgt); tgt.location = target
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    sc.camera = cam

out_dir = os.path.dirname(bpy.data.filepath) or os.getcwd()
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
if a.mode == "lineup":
    # Standing line-up far from the set, plus 10 cm height bars so the sheet reads like the video's line-up.
    x = -2.0
    for name, (h, _, rgba, _) in CAST.items():
        standin(name, h, rgba, (x, 30.0, 0.0)); x += 2.0
    for i in range(0, 22):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.2, 30.0, i * 0.1))
        bar = bpy.context.object; bar.scale = (0.25 if i % 5 == 0 else 0.1, 0.01, 0.004)
    camera((0.0, 22.0, 1.0), (0.0, 30.0, 1.0), 50, ortho=6.0)
    sc.render.filepath = os.path.join(out_dir, "lineup_S1E01.png")
else:
    loc, tgt, lens, who = SHOTS[a.shot]
    for name in who:
        h_stand, h_seat, rgba, mark = CAST[name]
        standin(name, h_seat, rgba, mark)                 # all S1E01 shots are seated
    camera(loc, tgt, lens)
    sc.render.filepath = os.path.join(out_dir, f"anchor_{a.shot}.png")
bpy.ops.render.render(write_still=True)
print("[height] wrote", sc.render.filepath)
