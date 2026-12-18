"""Gaussian splat (or plain point-cloud PLY) as a far backdrop behind the hermitage, Blender 5.3+ (study 031).
  blender -b world/hermitage/hermitage_set.blend -P splat_backdrop.py -- --ply C:/captures/riverbank.ply [--dist 45] [--scale 1.0] [--cam CAM_S01_hermitage_dawn]
Only for captures we made ourselves or CC0 captures with a licence note (house rule: no third-party footage).
Imports the PLY with the stock importer (5.3 reads splat attributes: opacity, scale, rotation, SH colour),
places it across the Malini river side (+Y), dims and blue-shifts it as a far layer, renders one still.
Not run in the study container (no Blender there)."""
import bpy, sys, os, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--ply", required=True)
ap.add_argument("--dist", type=float, default=45.0, help="metres from the altar along +Y")
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--cam", default="CAM_S01_hermitage_dawn")
ap.add_argument("--out", default="//splat_check/S01_splat.png")
a = ap.parse_args(argv)
sc = bpy.context.scene

before = set(bpy.data.objects)
bpy.ops.wm.ply_import(filepath=a.ply, forward_axis="Y", up_axis="Z")
new = [o for o in bpy.data.objects if o not in before]
if not new:
    raise SystemExit("[031] PLY import produced no object")
sp = new[0]; sp.name = "BG_splat_far"
sp.location = Vector((0.0, 0.35 + a.dist, 0.0))
sp.scale = (a.scale,) * 3
attrs = [at.name for at in getattr(sp.data, "attributes", [])]
print("[031] splat attributes:", attrs[:20], "points:", len(getattr(sp.data, "vertices", getattr(sp.data, "points", []))))
sp.visible_shadow = False

# far-layer treatment: if the importer made a material, multiply its colour toward the bible blue shadow
BLUE = (0.243, 0.353, 0.525, 1.0)
for slot in sp.material_slots:
    m = slot.material
    if m and m.use_nodes:
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        src = out.inputs["Surface"].links[0].from_socket if out and out.inputs["Surface"].links else None
        if src is not None:
            mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.35
            em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = BLUE; em.inputs["Strength"].default_value = 0.6
            nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])

sc.camera = bpy.data.objects[a.cam]
sc.render.resolution_x, sc.render.resolution_y = 960, 540
p = bpy.path.abspath(a.out); os.makedirs(os.path.dirname(p), exist_ok=True)
sc.render.filepath = p
bpy.ops.render.render(write_still=True)
print("[031] wrote", p)
