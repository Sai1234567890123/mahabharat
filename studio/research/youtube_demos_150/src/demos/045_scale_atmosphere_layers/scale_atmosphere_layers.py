"""Sell scale with atmosphere layers between camera and a huge subject (study 045, ErikDoesVFX: a giant creature
looked pasted on until clouds, moving fog and smoke were put IN FRONT of it, and the person was kept small in frame).

Blender 5.x (EEVEE or Cycles), inside a shot .blend:
  blender -b <shot.blend> -P scale_atmosphere_layers.py -- --camera CAM_S03_brahma_appears --subject Brahma_standin \
        --layers 4 --near 3 --far-pad 2 --render C:/tmp/s03_atmos.png
1 Creates a collection ATMOS_045 with N thin volume slabs facing the camera, spaced from --near metres to just past
  the subject; density grows with distance (aerial perspective), colour shifts from warm dawn gold near camera to
  cool blue-grey far (bible: gold key, blue shadow).
2 Adds a slow drift (noise texture W driven by frame) so the haze moves, as his moving fog did.
3 Prints a scale check: the subject's height on screen and how many "person heights" (1.7 m) it is, so the
  human in front can be placed small enough (he deliberately filmed himself smaller than the reference).
Optional --render writes a still. Nothing is saved unless --save. Not run in the study container."""
import bpy, sys, argparse, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", required=True)
ap.add_argument("--subject", required=True)
ap.add_argument("--layers", type=int, default=4)
ap.add_argument("--near", type=float, default=3.0)
ap.add_argument("--far-pad", type=float, default=2.0)
ap.add_argument("--density", type=float, default=0.02, help="density of the farthest slab")
ap.add_argument("--render", default="")
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)

sc = bpy.context.scene
cam = bpy.data.objects[a.camera]
subj = bpy.data.objects[a.subject]
cpos = cam.matrix_world.translation
fwd = (cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()

# subject depth and size
corners = [subj.matrix_world @ Vector(c) for c in subj.bound_box]
depth = max((c - cpos).dot(fwd) for c in corners)
hmin = min(c.z for c in corners); hmax = max(c.z for c in corners)
proj = [world_to_camera_view(sc, cam, c) for c in corners]
frac = max(p.y for p in proj) - min(p.y for p in proj)
print("[045] subject %.1f m tall = %.1f person heights; fills %.0f%% of frame height; depth %.1f m"
      % (hmax - hmin, (hmax - hmin) / 1.7, frac * 100, depth))

col = bpy.data.collections.get("ATMOS_045") or bpy.data.collections.new("ATMOS_045")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)
for o in list(col.objects):
    bpy.data.objects.remove(o, do_unlink=True)

NEAR_COL = Vector((1.0, 0.86, 0.66))      # warm, from key #FFC27A toward cream
FAR_COL = Vector((0.50, 0.58, 0.72))      # ambient #7F93B8
far = depth + a.far_pad
width = 2 * far * math.tan(cam.data.angle / 2) * 1.6
for i in range(a.layers):
    t = (i + 1) / a.layers
    d = a.near + (far - a.near) * t
    bpy.ops.mesh.primitive_cube_add(size=1)
    slab = bpy.context.active_object
    slab.name = "ATMOS_%02d" % i
    for c in slab.users_collection:
        c.objects.unlink(slab)
    col.objects.link(slab)
    slab.location = cpos + fwd * d
    slab.rotation_euler = cam.matrix_world.to_euler()
    slab.scale = (width * d / far, width * d / far * 0.6, (far - a.near) / a.layers * 0.5)
    m = bpy.data.materials.new(slab.name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 0.15
    drv = noise.inputs["W"].driver_add("default_value").driver
    drv.expression = "frame / 240"                 # slow drift, about one noise unit per 10 s
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = a.density * t * t * 0.4
    ramp.inputs["To Max"].default_value = a.density * t * t
    colr = NEAR_COL.lerp(FAR_COL, t)
    vol.inputs["Color"].default_value = (colr.x, colr.y, colr.z, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    slab.data.materials.append(m)
    slab.display_type = "WIRE"
print("[045] %d atmosphere slabs from %.1f m to %.1f m" % (a.layers, a.near, far))

if a.render:
    sc.render.filepath = a.render
    bpy.ops.render.render(write_still=True)
if a.save:
    bpy.ops.wm.save_mainfile()
