"""Blender 5.x contact sheet of variants (study 047: compare seeds and guidance values side by side).

  blender -b -P variant_sheet.py -- --dir <folder of PNG/JPG> --out <sheet.png> [--cols 3]
Each image becomes an emissive image plane (aspect kept), labelled with its file name; an orthographic camera
frames the grid; one Eevee render is written. Not run here (no Blender in the container)."""
import bpy, sys, os, argparse, math

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--cols", type=int, default=3)
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
files = sorted(f for f in os.listdir(a.dir) if f.lower().endswith((".png", ".jpg", ".jpeg")))
if not files:
    sys.exit("no images in " + a.dir)

W, GAP = 2.0, 0.35                       # tile width in metres, gap for the label
for i, name in enumerate(files):
    img = bpy.data.images.load(os.path.join(a.dir, name))
    w, h = img.size; aspect = h / w if w else 1
    col, row = i % a.cols, i // a.cols
    x, y = col * (W + GAP), -row * (W * 0.75 + GAP + 0.3)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 0))
    pl = bpy.context.object; pl.scale = (W, W * aspect, 1); pl.name = name
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
    pl.data.materials.append(mat)
    bpy.ops.object.text_add(location=(x - W / 2, y - W * aspect / 2 - 0.22, 0))
    t = bpy.context.object; t.data.body = os.path.splitext(name)[0]; t.data.size = 0.14
    tm = bpy.data.materials.new("label"); tm.use_nodes = True
    tm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.9, 0.8, 0.55, 1)
    tm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
    t.data.materials.append(tm)

rows = math.ceil(len(files) / a.cols)
cw, ch = a.cols * (W + GAP), rows * (W * 0.75 + GAP + 0.3)
cam = bpy.data.cameras.new("SheetCam"); cam.type = "ORTHO"; cam.ortho_scale = max(cw, ch * 16 / 9) + 0.5
co = bpy.data.objects.new("SheetCam", cam); sc.collection.objects.link(co)
co.location = ((a.cols - 1) * (W + GAP) / 2, -(rows - 1) * (W * 0.75 + GAP + 0.3) / 2, 10)
sc.camera = co
sc.world = bpy.data.worlds.new("bg"); sc.world.color = (0.03, 0.03, 0.035)
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"            # show the images as they are, no filmic remap
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.filepath = os.path.abspath(a.out)
bpy.ops.render.render(write_still=True)
print("sheet ->", a.out, len(files), "tiles")
