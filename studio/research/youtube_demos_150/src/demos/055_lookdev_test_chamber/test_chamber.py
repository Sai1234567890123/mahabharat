"""Study 055 demo: lookdev test chamber (coat ladder) and S08 rack focus.
blender -b --factory-startup -P test_chamber.py -- --mode chamber [--asset file.blend:Object] --out DIR
blender -b hermitage_set.blend -P test_chamber.py -- --mode rackfocus --out DIR"""
import bpy, sys, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mode", default="chamber", choices=["chamber", "rackfocus"])
ap.add_argument("--asset", default="")
ap.add_argument("--out", default="lookdev")
ap.add_argument("--samples", type=int, default=128)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = 640, 640

def mat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m

def plane(name, loc, rot, size, m):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o

if a.mode == "chamber":
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    from math import radians as r
    S = 2.0
    plane("floor", (0, 0, 0), (0, 0, 0), S, mat("earth", (0.32, 0.20, 0.12)))
    plane("ceiling", (0, 0, S), (r(180), 0, 0), S, mat("white", (0.8, 0.78, 0.72)))
    plane("back", (0, 1, 1), (r(90), 0, 0), S, mat("warmwhite", (0.8, 0.76, 0.66)))
    plane("left_gold", (-1, 0, 1), (0, r(90), 0), S, mat("gold_ochre", (0.75, 0.50, 0.12)))
    plane("right_blue", (1, 0, 1), (0, r(-90), 0), S, mat("dusk_blue", (0.12, 0.22, 0.55)))
    bpy.ops.object.light_add(type="AREA", location=(0, 0, S - 0.01))
    lt = bpy.context.object
    lt.data.energy, lt.data.size = 150, 0.6
    lt.data.color = (1.0, 0.86, 0.66)            # warm key
    bpy.ops.object.camera_add(location=(0, -3.2, 1.0), rotation=(r(90), 0, 0))
    sc.camera = bpy.context.object
    sc.camera.data.lens = 40
    subj = None
    if a.asset and ":" in a.asset:
        path, name = a.asset.rsplit(":", 1)
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            if name in src.objects:
                dst.objects = [name]
            else:
                print("objects in file:", ", ".join(src.objects[:80]))
        for o in dst.objects or []:
            sc.collection.objects.link(o)
            subj = o
    if subj is None:
        bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 0.5))
        subj = bpy.context.object
        bpy.ops.object.modifier_add(type="SUBSURF")
        subj.data.materials.append(mat("brass_placeholder", (0.8, 0.55, 0.22), 0.35))
        subj.active_material.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    # fit subject to ~0.8 m tall, centred on the floor
    dims = max(subj.dimensions) or 1
    subj.scale = subj.scale * (0.8 / dims)
    bpy.context.view_layer.update()
    subj.location = (0, 0, subj.location.z - min((subj.matrix_world @ Vector(c)).z for c in subj.bound_box))
    m = subj.active_material
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
    for coat in (0.0, 0.5, 1.0):
        if bsdf:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = 0.08
        sc.render.filepath = os.path.join(a.out, f"chamber_coat_{coat:.1f}.png")
        bpy.ops.render.render(write_still=True)
else:
    cam = bpy.data.objects["CAM_S08_writing_speed"]
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 2.0
    stylus = Vector((0.98, -0.22, 0.055))            # S08 target, sc01/set_cameras.md
    face = Vector((1.45, 0.08, 0.62))                 # Ganesha head height above his mat (estimate)
    for f, p in ((1, stylus), (24, face)):
        cam.data.dof.focus_distance = (cam.matrix_world.translation - p).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    for f in (1, 12, 24):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(a.out, f"s08_rackfocus_{f:02d}.png")
        bpy.ops.render.render(write_still=True)
print("done ->", a.out)
