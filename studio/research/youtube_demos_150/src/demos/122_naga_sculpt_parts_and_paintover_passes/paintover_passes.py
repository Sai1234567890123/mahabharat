"""Render clay + AO + cavity-style passes as separate PNGs for a Krita paintover (study 122, final Krita stage).
Our pipeline step 3 paints key frames over layout grabs; these passes give sai clean light and crevice layers.

Run on any model or shot file:
  blender -b C:\\Users\\dharm\\MahabharatBuild\\cast\\karkotaka\\karkotaka_sculpt_v1.blend -P paintover_passes.py -- --out C:\\Users\\dharm\\MahabharatBuild\\paintover\\karkotaka
Outputs: clay.png, ao.png, normal.png, mist.png (stack in Krita: clay at 100%, AO multiply, mist as depth fade).
"""
import bpy, sys, os, math, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.device = "GPU"
sc.render.resolution_x, sc.render.resolution_y = 1600, 2000

if not sc.camera:  # simple 3/4 portrait camera on the head if the file has none
    cam = bpy.data.objects.new("PO_CAM", bpy.data.cameras.new("PO_CAM")); sc.collection.objects.link(cam)
    cam.location = (1.6, -2.2, 1.9); cam.rotation_euler = (math.radians(82), 0, math.radians(36)); sc.camera = cam
key = bpy.data.objects.new("PO_KEY", bpy.data.lights.new("PO_KEY", "AREA")); sc.collection.objects.link(key)
key.location = (2.0, -1.5, 3.0); key.data.energy = 600; key.data.color = (1.0, 0.86, 0.62)   # our gold key
sc.world = sc.world or bpy.data.worlds.new("PO_WORLD"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.08, 0.14, 1)  # blue shadow fill

clay = bpy.data.materials.new("PO_CLAY"); clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.75, 0.75, 0.74, 1)
vl = sc.view_layers[0]; vl.material_override = clay
vl.use_pass_ambient_occlusion = True; vl.use_pass_normal = True; vl.use_pass_mist = True

# Compositor: write each pass to its own PNG.
if hasattr(sc, "compositing_node_group"):          # Blender 5.x: compositor is a node group
    nt = sc.compositing_node_group or bpy.data.node_groups.new("PO_COMP", "CompositorNodeTree")
    sc.compositing_node_group = nt
else:                                              # Blender 4.x
    sc.use_nodes = True; nt = sc.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
for name, sock in (("clay", "Image"), ("ao", "AO"), ("normal", "Normal"), ("mist", "Mist")):
    out = nt.nodes.new("CompositorNodeOutputFile"); setattr(out.format, "media_type", "IMAGE") if hasattr(out.format, "media_type") else None; out.format.file_format = "PNG"
    if hasattr(out, "file_output_items"):          # 5.x: directory + file name, items made explicitly
        out.directory, out.file_name = a.out, name + "_"; out.file_output_items.new("RGBA", name)
    else:
        out.base_path = a.out; out.file_slots[0].path = name + "_"
    src = rl.outputs.get(sock) or rl.outputs.get({"AO": "Ambient Occlusion"}.get(sock, sock))   # 5.x pass names
    nt.links.new(src, out.inputs[0])
bpy.ops.render.render(write_still=False)
print("[passes] written to", a.out)
