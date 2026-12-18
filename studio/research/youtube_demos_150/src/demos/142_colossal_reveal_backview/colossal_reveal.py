"""E13 key-frame layout: Bhima from behind, Hanuman's great form as a colossal rim-lit silhouette.
Blender 5.x: blender -b --factory-startup -P colossal_reveal.py -- --out <dir> [--hero <object name>]
Not run in the study container (no Blender there)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//e13_reveal")
ap.add_argument("--hero", default=None, help="existing object to use as Bhima")
a = ap.parse_args(argv)
sc = bpy.context.scene
OUT = bpy.path.abspath(a.out); os.makedirs(OUT, exist_ok=True)

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

def mat(name, col, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = 0.9
    if emit:
        b.inputs["Emission Color"].default_value = lin(col); b.inputs["Emission Strength"].default_value = emit
    return m

def prim(op, m, **kw):
    op(**kw); o = bpy.context.active_object; o.data.materials.append(m); return o

dark = mat("silhouette", "#14110E")
ground = mat("ground", "#5C6B3A")
leaf = mat("banana_leaf", "#2F5A2A")

# ground and ridge
prim(bpy.ops.mesh.primitive_plane_add, ground, size=400, location=(0, 0, 0))
ridge = prim(bpy.ops.mesh.primitive_uv_sphere_add, ground, radius=60, location=(0, 140, -38))
ridge.scale = (2.5, 1.0, 0.8)

# Hanuman's great form: seated mass, head, tail arc (silhouette only; detail is painted over)
G = Vector((0, 150, 12))
giant = [prim(bpy.ops.mesh.primitive_uv_sphere_add, dark, radius=14, location=G + Vector((0, 0, 10))),
         prim(bpy.ops.mesh.primitive_uv_sphere_add, dark, radius=7, location=G + Vector((0, -2, 30))),
         prim(bpy.ops.mesh.primitive_torus_add, dark, major_radius=16, minor_radius=1.6,
              location=G + Vector((14, 4, 22)), rotation=(math.radians(90), 0, 0))]
giant[0].scale = (1.0, 0.8, 1.25)

# Bhima stand-in from behind, frame-left third
if a.hero and a.hero in bpy.data.objects:
    hero = bpy.data.objects[a.hero]; hero.location = (-2.2, 6, 0); hero.rotation_euler = (0, 0, 0)
else:
    hero = prim(bpy.ops.mesh.primitive_cylinder_add, dark, radius=0.28, depth=1.4, location=(-2.2, 6, 0.95))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, dark, radius=0.14, location=(-2.2, 6, 1.78))
    prim(bpy.ops.mesh.primitive_cylinder_add, dark, radius=0.05, depth=1.2, location=(-1.85, 6, 0.9),
         rotation=(0, math.radians(15), 0))      # the mace

# foreground banana-grove cards (kadali vana), frame-right corner
for i, (x, y, r) in enumerate(((3.4, 3.2, 20), (4.2, 3.6, -15), (2.8, 2.6, 40))):
    card = prim(bpy.ops.mesh.primitive_plane_add, leaf, size=2.4, location=(x, y, 1.4),
                rotation=(math.radians(80), math.radians(r), 0))
    card.scale = (0.35, 1.0, 1.0)

# light: low sun straight behind the giant -> gold rim; sky gradient; haze for scale
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4.0; sun.data.color = lin("#FFC27A")[:3]; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(-82), 0, 0)          # pointing toward camera from behind the ridge
halo = prim(bpy.ops.mesh.primitive_uv_sphere_add, mat("halo", "#FFF1C2", emit=25), radius=9,
            location=G + Vector((0, 12, 30)))
rim = prim(bpy.ops.mesh.primitive_torus_add, mat("rim", "#FF8A1E", emit=12), major_radius=12, minor_radius=0.4,
           location=G + Vector((0, 11, 30)), rotation=(math.radians(90), 0, 0))
w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
grad = nt.nodes.new("ShaderNodeTexGradient"); ramp = nt.nodes.new("ShaderNodeValToRGB")
coord = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(coord.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = lin("#F4E6C8"); ramp.color_ramp.elements[1].color = lin("#A9C4DD")
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.8
haze = prim(bpy.ops.mesh.primitive_cube_add, mat("haze_dummy", "#FFFFFF"), size=1, location=(0, 80, 20))
haze.scale = (150, 70, 25); haze.data.materials.clear()
hm = bpy.data.materials.new("haze"); hm.use_nodes = True; hn = hm.node_tree
hn.nodes.remove(hn.nodes["Principled BSDF"])
vol = hn.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.004
vol.inputs["Color"].default_value = lin("#E9CF9A")
hn.links.new(vol.outputs[0], hn.nodes["Material Output"].inputs["Volume"]); haze.data.materials.append(hm)

# locked, low, symmetric camera on the giant
cam = bpy.data.objects.new("CAM_E13_reveal", bpy.data.cameras.new("CAM_E13_reveal")); sc.collection.objects.link(cam)
cam.data.lens = 24; cam.location = (0, -4, 1.1)
tr = cam.constraints.new("TRACK_TO"); tr.target = giant[1]; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
sc.camera = cam

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
for tag, (x, y) in (("16x9", (1280, 720)), ("9x16", (720, 1280))):
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.filepath = os.path.join(OUT, f"e13_reveal_{tag}.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "e13_reveal_layout.blend"))
