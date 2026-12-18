"""Step 10 render-pass template: beauty and utility EXRs written next to the shot by path rule. Blender 5.x, headless.

Study 111 (Alfie Vaughan, "A Hollywood VFX Workflow You Can Do At Home"): every project has the same folders, so output
paths are derived, never picked by hand; the render goes out as two EXR sets, a beauty (RGBA plus light/emission and
shadow passes) and a utility set (depth, position, normal, cryptomatte) for the comp. Here the same for our shots:

  <shot folder>/<shot>.blend  ->  <shot folder>/../renders/<shot>/beauty/<shot>_beauty_####.exr
                                  <shot folder>/../renders/<shot>/utility/<shot>_util_####.exr

  blender -b <shot.blend> -P pass_outputs.py -- [--shot S02] [--render]
Beauty: multilayer EXR, half float, DWAB (small files). Utility: multilayer EXR, full float, ZIP (exact depth/position).
"""
import os, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

sc = bpy.context.scene
shot = opt("--shot") or os.path.splitext(os.path.basename(bpy.data.filepath))[0] or "shot"
root = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), "..", "renders", shot)

vl = sc.view_layers[0]
vl.use_pass_combined = True
vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_emit = True
for attr in ("use_pass_position", "use_pass_cryptomatte_object", "use_pass_cryptomatte_material",
             "use_pass_shadow", "use_pass_diffuse_color", "use_pass_glossy_direct"):
    if hasattr(vl, attr): setattr(vl, attr, True)
if hasattr(vl, "eevee"):
    for attr in ("use_pass_volume_direct", "use_pass_bloom"):
        if hasattr(vl.eevee, attr): setattr(vl.eevee, attr, attr == "use_pass_volume_direct")

if hasattr(sc, "compositing_node_group"):                      # Blender 5.x
    nt = sc.compositing_node_group or bpy.data.node_groups.new(f"{shot}_passes", "CompositorNodeTree")
    sc.compositing_node_group = nt
else:                                                          # 4.x fallback
    sc.use_nodes = True; nt = sc.node_tree
for n in [n for n in nt.nodes if n.name.startswith("PASS_")]: nt.nodes.remove(n)
rl = nt.nodes.get("Render Layers") or nt.nodes.new("CompositorNodeRLayers"); rl.location = (-500, 0)

def file_out(name, sub, prefix, depth, codec, sockets, y):
    fo = nt.nodes.new("CompositorNodeOutputFile"); fo.name = f"PASS_{name}"; fo.label = name; fo.location = (300, y)
    fmt = fo.format; setattr(fmt, "media_type", "MULTI_LAYER_IMAGE") if hasattr(fmt, "media_type") else None; fmt.file_format = "OPEN_EXR_MULTILAYER"; fmt.color_depth = depth; fmt.exr_codec = codec
    path = os.path.join(root, sub, f"{shot}_{prefix}_")
    if "directory" in fo.bl_rna.properties: fo.directory, fo.file_name = os.path.dirname(path), os.path.basename(path)
    else: fo.base_path = path
    items = fo.layer_slots if hasattr(fo, "layer_slots") else fo.file_output_items
    items.clear()
    for s in sockets:
        if s in rl.outputs and rl.outputs[s].enabled:
            if hasattr(fo, "file_output_items"):        # 5.x: new(socket_type, name)
                items.new({"VALUE": "FLOAT", "VECTOR": "VECTOR"}.get(rl.outputs[s].type, "RGBA"), s)
            else:
                items.new(s)
            nt.links.new(rl.outputs[s], fo.inputs[s])
    return fo

file_out("beauty", "beauty", "beauty", "16", "DWAB", ["Image", "Alpha", "Emit", "Shadow", "DiffCol", "GlossDir", "VolumeDir"], 200)
file_out("utility", "utility", "util", "32", "ZIP", ["Depth", "Normal", "Position", "CryptoObject00", "CryptoObject01",
                                                       "CryptoMaterial00", "CryptoMaterial01"], -200)
sc.render.film_transparent = True                              # alpha for the comp; world still lights the shot
print(f"{shot}: beauty -> {os.path.normpath(os.path.join(root, 'beauty'))}; utility -> {os.path.normpath(os.path.join(root, 'utility'))}")
if "--render" in argv:
    bpy.ops.render.render(animation=True)
