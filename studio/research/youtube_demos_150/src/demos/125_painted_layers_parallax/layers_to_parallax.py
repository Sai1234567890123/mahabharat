"""Stand painted PNG layers on planes at their depths and push the camera in (study 125). Blender 5.x.
blender -b -P layers_to_parallax.py -- --layers <dir> --seconds 6 --push 2 --out <dir> [--norender]"""
import bpy, os, re, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--layers", default=""); ap.add_argument("--seconds", type=float, default=6.0)
ap.add_argument("--push", type=float, default=2.0); ap.add_argument("--lens", type=float, default=24.0)
ap.add_argument("--out", default="//S01_parallax/"); ap.add_argument("--norender", action="store_true")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = int(a.seconds * 24)
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"           # painted colours stay as painted

cam_data = bpy.data.cameras.new("CAM_S01"); cam_data.lens = a.lens; cam_data.sensor_width = 36
cam = bpy.data.objects.new("CAM_S01", cam_data); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, 0, 1.6); cam.rotation_euler = (math.radians(90), 0, 0)   # looking down +Y

def layers():
    """(name, depth, image or None). Test cards when no folder is given."""
    if a.layers and os.path.isdir(a.layers):
        out = []
        for f in sorted(os.listdir(a.layers)):
            m = re.match(r"\d+_(.+?)_(\d+(?:\.\d+)?)m\.png$", f)
            if m:
                out.append((m.group(1), float(m.group(2)), bpy.data.images.load(os.path.join(a.layers, f))))
        return out
    return [("sky", 200, (0.95, 0.78, 0.45)), ("trees", 40, (0.20, 0.35, 0.38)),
            ("hut", 12, (0.70, 0.50, 0.25)), ("grass", 3, (0.08, 0.10, 0.08))]

half_w = (36 / 2) / a.lens          # frame half-width per metre of depth (36 mm sensor)
for name, depth, src in layers():
    d = depth                         # distance from the starting camera
    w = 2 * half_w * d * 1.25         # 25 % bleed, matches the paint size in layer_plan_S01.md
    h = w * 1080 / 1920
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, d, 1.6), rotation=(math.radians(90), 0, 0))
    p = bpy.context.object; p.name = f"LAYER_{name}"; p.scale = (w, h, 1)
    mat = bpy.data.materials.new(f"M_{name}"); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    if isinstance(src, tuple):
        em.inputs["Color"].default_value = (*src, 1); mix.inputs[0].default_value = 1.0
    else:
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = src
        nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    p.data.materials.append(mat)

# slow push-in with ease-out, as written for S01 in shots.md
cam.keyframe_insert("location", frame=sc.frame_start)
cam.location.y += a.push
cam.keyframe_insert("location", frame=sc.frame_end)

os.makedirs(bpy.path.abspath(a.out), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bpy.path.abspath(a.out), "S01_parallax.blend"))
if not a.norender:
    sc.render.filepath = os.path.join(a.out, "S01_")
    bpy.ops.render.render(animation=True)
