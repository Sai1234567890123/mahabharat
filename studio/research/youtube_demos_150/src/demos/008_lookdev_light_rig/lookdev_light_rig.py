"""Bible look-dev light rig: before/after stills + 4-angle turntable for a hero rig.
blender -b <rig.blend> -P lookdev_light_rig.py -- --out <dir> [--target Obj] [--height 1.8]
Blender 5.x. Not run here (no Blender in the study container)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//lookdev"); ap.add_argument("--target", default="")
ap.add_argument("--height", type=float, default=1.8); ap.add_argument("--res", type=int, default=1080)
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)
scene = bpy.context.scene

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

meshes = [o for o in scene.objects if o.type == "MESH" and o.visible_get()]
tgt = bpy.data.objects.get(a.target) or max(meshes, key=lambda o: o.dimensions.length)
centre = tgt.matrix_world @ (sum((Vector(c) for c in tgt.bound_box), Vector()) / 8)
H = a.height

try: scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = scene.render.resolution_y = a.res
scene.render.image_settings.file_format = "PNG"

# camera: 50 mm, front, chest height, far enough to hold full height
cam = bpy.data.objects.new("LOOKDEV_cam", bpy.data.cameras.new("LOOKDEV_cam")); scene.collection.objects.link(cam)
cam.data.lens = 50
cam.location = centre + Vector((0, -H * 2.4, H * 0.1))
cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

def render(name):
    scene.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True); print("->", name)

render("before.png")

for o in scene.objects:  # hide existing lights, keep them in the file untouched
    if o.type == "LIGHT": o.hide_render = True

def light(name, kind, rgb, energy, loc, size=None):
    d = bpy.data.lights.new(name, kind); d.color = rgb; d.energy = energy
    if size and kind == "AREA": d.size = size
    if kind == "SPOT": d.spot_size = math.radians(40)
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (centre - o.location).to_track_quat("-Z", "Y").to_euler(); return o

rig = bpy.data.objects.new("LOOKDEV_rig", None); scene.collection.objects.link(rig); rig.location = centre
el = math.radians(18)  # low afternoon sun
key = light("LOOKDEV_key", "SUN", hexrgb("#FFC27A"), 4.0, centre + Vector((-math.cos(el) * 5, -3, math.sin(el) * 5)))
fill = light("LOOKDEV_fill", "AREA", hexrgb("#3E5A86"), 250.0, centre + Vector((H * 1.6, -H * 1.2, H * 0.3)), size=H * 1.5)
rim = light("LOOKDEV_rim", "SPOT", hexrgb("#FFE9A8"), 600.0, centre + Vector((H * 0.6, H * 1.8, H * 0.9)))
for o in (key, fill, rim): o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()

w = scene.world or bpy.data.worlds.new("LOOKDEV_world"); scene.world = w; w.use_nodes = True
bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
if bg: bg.inputs[0].default_value = (*hexrgb("#7F93B8"), 1); bg.inputs[1].default_value = 0.35

render("after.png")
for deg in (0, 90, 180, 270):  # turntable: rotate the light rig + camera together around the subject
    rig.rotation_euler = (0, 0, math.radians(deg))
    cam.location = centre + Vector((math.sin(math.radians(deg)) * H * 2.4, -math.cos(math.radians(deg)) * H * 2.4, H * 0.1))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    render(f"turn_{deg:03d}.png")
print("look-dev done; rig file not saved")
