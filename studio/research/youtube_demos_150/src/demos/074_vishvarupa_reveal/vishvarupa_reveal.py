"""E16-12-02 universal form: halo + thumb-sized gods + light swell, locked symmetrical 24mm with slow crane up.
Blender 5.x headless: blender -b -P vishvarupa_reveal.py -- --krishna <krishna_hero_v3.blend> --out <dir> [--still 60] [--save]
Not run in the study container (no Blender here)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--krishna", default="")
ap.add_argument("--out", default="//e16_12_02")
ap.add_argument("--still", type=int, default=0)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 96
sc.render.fps = 24

def hexc(h, a=1.0):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def mat(name, base="202028", emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hexc(base)
    if emit:
        p.inputs["Emission Color"].default_value = hexc(emit)
        p.inputs["Emission Strength"].default_value = strength
    return m

# --- Krishna: appended hero or a stand-in capsule at the origin
kr = None
if a.krishna and os.path.exists(a.krishna):
    with bpy.data.libraries.load(a.krishna) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o: sc.collection.objects.link(o)
    kr = next((o for o in dst.objects if o and o.type == "ARMATURE"), None)
if kr is None:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.8, location=(0, 0, 0.9))
    kr = bpy.context.active_object; kr.name = "Krishna_standin"
    kr.data.materials.append(mat("KrishnaStandin", "3B5BA8"))

# --- hall blockout: floor + two rows of pillars (symmetry around X = 0)
bpy.ops.mesh.primitive_plane_add(size=40)
bpy.context.active_object.data.materials.append(mat("Floor", "3A2E22"))
for side in (-1, 1):
    for i in range(5):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=8, location=(side * 5, 2 + i * 3.5, 4))
        bpy.context.active_object.data.materials.append(mat("Pillar", "4A3A28"))

# --- halo: three emissive rings behind Krishna, scaling up over frames 12-60
ring_mats = [mat("HaloCore", "FFF1C2", "FFF1C2", 25), mat("HaloRim", "FF8A1E", "FF8A1E", 12),
             mat("HaloOuter", "FF8A1E", "FF8A1E", 4)]
for i, (r, m) in enumerate(zip((1.2, 1.6, 2.3), ring_mats)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.03 + 0.02 * i,
                                     location=(0, 0.6, 1.5), rotation=(math.radians(90), 0, 0))
    ring = bpy.context.active_object; ring.data.materials.append(m)
    ring.scale = (0.05,) * 3; ring.keyframe_insert("scale", frame=12 + i * 4)
    ring.scale = (1,) * 3;    ring.keyframe_insert("scale", frame=48 + i * 4)

# --- thumb-sized gods: Geometry Nodes points on a spiral, instanced as tiny emissive spheres
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.025)
spark = bpy.context.active_object; spark.name = "GodSpark"
spark.data.materials.append(mat("Spark", "F2FAFF", "FFF1C2", 40)); spark.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=0.01, location=(0, 0.3, 1.5))
host = bpy.context.active_object; host.name = "Gods"
ng = bpy.data.node_groups.new("GodsSpiral", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N = ng.nodes; L = ng.links
gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
line = N.new("GeometryNodeMeshLine"); line.inputs["Count"].default_value = 400
idx = N.new("GeometryNodeInputIndex")
frame = N.new("GeometryNodeInputSceneTime")
# radius grows with time and index; angle = index * golden angle
t = N.new("ShaderNodeMath"); t.operation = "MULTIPLY"; t.inputs[1].default_value = 0.0008
L.new(idx.outputs[0], t.inputs[0])
tf = N.new("ShaderNodeMath"); tf.operation = "MULTIPLY"
L.new(t.outputs[0], tf.inputs[0]); L.new(frame.outputs["Frame"], tf.inputs[1])
ang = N.new("ShaderNodeMath"); ang.operation = "MULTIPLY"; ang.inputs[1].default_value = 2.39996
L.new(idx.outputs[0], ang.inputs[0])
cx, sx = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); cx.operation, sx.operation = "COSINE", "SINE"
L.new(ang.outputs[0], cx.inputs[0]); L.new(ang.outputs[0], sx.inputs[0])
mx, mz = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); mx.operation = mz.operation = "MULTIPLY"
L.new(cx.outputs[0], mx.inputs[0]); L.new(tf.outputs[0], mx.inputs[1])
L.new(sx.outputs[0], mz.inputs[0]); L.new(tf.outputs[0], mz.inputs[1])
comb = N.new("ShaderNodeCombineXYZ")
L.new(mx.outputs[0], comb.inputs["X"]); L.new(mz.outputs[0], comb.inputs["Z"])
setp = N.new("GeometryNodeSetPosition")
L.new(line.outputs[0], setp.inputs["Geometry"]); L.new(comb.outputs[0], setp.inputs["Position"])
pts = N.new("GeometryNodeMeshToPoints"); L.new(setp.outputs[0], pts.inputs["Mesh"])
inst = N.new("GeometryNodeInstanceOnPoints"); L.new(pts.outputs[0], inst.inputs["Points"])
oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = spark
L.new(oi.outputs["Geometry"], inst.inputs["Instance"])
real = N.new("GeometryNodeRealizeInstances"); L.new(inst.outputs[0], real.inputs[0])
L.new(real.outputs[0], gout.inputs[0])
host.modifiers.new("GodsSpiral", "NODES").node_group = ng

# --- foreground courtier silhouettes (bottom third), symmetrical pairs
for x in (-2.6, -1.6, -0.9, 0.9, 1.6, 2.6):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.7, location=(x, -5.5 + abs(x) * 0.3, 0.85))
    bpy.context.active_object.data.materials.append(mat("Silhouette", "0B0B10"))

# --- lights: key keyed from dawn blue to gold as the form appears; halo point light
key = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN")); sc.collection.objects.link(key)
key.rotation_euler = (math.radians(55), 0, math.radians(20))
key.data.color = hexc("3E5A86")[:3]; key.data.energy = 1.5
key.data.keyframe_insert("color", frame=12); key.data.keyframe_insert("energy", frame=12)
key.data.color = hexc("FFC27A")[:3]; key.data.energy = 4.0
key.data.keyframe_insert("color", frame=56); key.data.keyframe_insert("energy", frame=56)
glow = bpy.data.objects.new("HaloLight", bpy.data.lights.new("HaloLight", "POINT")); sc.collection.objects.link(glow)
glow.location = (0, 0.8, 1.6); glow.data.color = hexc("FFC27A")[:3]
glow.data.energy = 0;    glow.data.keyframe_insert("energy", frame=12)
glow.data.energy = 3000; glow.data.keyframe_insert("energy", frame=56)
sc.world = bpy.data.worlds.new("Hall"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = hexc("0A0E18")

# --- camera: 24mm, centred on X = 0 (locked symmetrical), crane up 0.6 m over the shot
cam = bpy.data.objects.new("CAM_E16_12_02", bpy.data.cameras.new("CAM_E16_12_02")); sc.collection.objects.link(cam)
cam.data.lens = 24; sc.camera = cam
for f, z in ((1, 1.2), (96, 1.8)):
    cam.location = (0, -9.0, z)
    cam.rotation_euler = (Vector((0, 0, 1.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in eng else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = "AgX"
if a.still:
    sc.frame_set(a.still); sc.render.filepath = os.path.join(out, f"e16_12_02_f{a.still:03d}.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(out, "e16_12_02_"); bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "e16_12_02_reveal.blend"))
print("vishvarupa_reveal: done ->", out)
