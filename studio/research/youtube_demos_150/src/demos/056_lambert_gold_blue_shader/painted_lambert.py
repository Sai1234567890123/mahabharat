"""Study 056 demo: PaintedLambert node group (colour x light x max(cos,0) + blue ambient).
blender -b hermitage_set.blend -P painted_lambert.py -- [--apply] [--objects a,b] [--out DIR]"""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
ap.add_argument("--objects", default="vyasa,ganesha")
ap.add_argument("--camera", default="CAM_S02_vyasa_cu")
ap.add_argument("--out", default="shading")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)

GOLD = (1.0, 0.80, 0.52, 1.0)      # key tint (bible: gold key)
BLUE = (0.30, 0.40, 0.75, 1.0)     # ambient / shadow tint (bible: blue shadow)

def build_group():
    g = bpy.data.node_groups.get("PaintedLambert")
    if g:
        return g
    g = bpy.data.node_groups.new("PaintedLambert", "ShaderNodeTree")
    io = g.interface
    io.new_socket("Base Color", in_out="INPUT", socket_type="NodeSocketColor").default_value = (0.8, 0.6, 0.4, 1)
    io.new_socket("Key Gold", in_out="INPUT", socket_type="NodeSocketColor").default_value = GOLD
    io.new_socket("Ambient Blue", in_out="INPUT", socket_type="NodeSocketColor").default_value = BLUE
    s = io.new_socket("Ambient Strength", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.35
    s = io.new_socket("Band1", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.18
    s = io.new_socket("Band2", in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = 0.55
    io.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    diff = n.new("ShaderNodeBsdfDiffuse")                 # light x max(cos,0), shadows included
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = n.new("ShaderNodeShaderToRGB")                  # EEVEE only
    bw = n.new("ShaderNodeRGBToBW")
    # bands: map light value to 0 / 0.5 / 1 using two Greater Than steps
    gt1, gt2 = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    gt1.operation = gt2.operation = "GREATER_THAN"
    add = n.new("ShaderNodeMath"); add.operation = "ADD"
    half = n.new("ShaderNodeMath"); half.operation = "MULTIPLY"; half.inputs[1].default_value = 0.5
    lit = n.new("ShaderNodeMix"); lit.data_type = "RGBA"; lit.blend_type = "MULTIPLY"; lit.inputs["Factor"].default_value = 1
    amb = n.new("ShaderNodeMix"); amb.data_type = "RGBA"; amb.blend_type = "MULTIPLY"; amb.inputs["Factor"].default_value = 1
    ambs = n.new("ShaderNodeMix"); ambs.data_type = "RGBA"; ambs.blend_type = "MIX"   # base -> base*blue by strength
    final = n.new("ShaderNodeMix"); final.data_type = "RGBA"; final.blend_type = "MIX"
    emit = n.new("ShaderNodeEmission")
    l.new(diff.outputs[0], s2r.inputs[0]); l.new(s2r.outputs["Color"], bw.inputs[0])
    l.new(bw.outputs[0], gt1.inputs[0]); l.new(gi.outputs["Band1"], gt1.inputs[1])
    l.new(bw.outputs[0], gt2.inputs[0]); l.new(gi.outputs["Band2"], gt2.inputs[1])
    l.new(gt1.outputs[0], add.inputs[0]); l.new(gt2.outputs[0], add.inputs[1])
    l.new(add.outputs[0], half.inputs[0])                                     # 0, 0.5, 1
    l.new(gi.outputs["Base Color"], lit.inputs["A"]); l.new(gi.outputs["Key Gold"], lit.inputs["B"])
    l.new(gi.outputs["Base Color"], amb.inputs["A"]); l.new(gi.outputs["Ambient Blue"], amb.inputs["B"])
    l.new(gi.outputs["Ambient Strength"], ambs.inputs["Factor"])
    l.new(gi.outputs["Base Color"], ambs.inputs["A"]); l.new(amb.outputs["Result"], ambs.inputs["B"])
    # shadow colour is darkened ambient-tinted base; lit colour is gold-tinted base
    dark = n.new("ShaderNodeMix"); dark.data_type = "RGBA"; dark.blend_type = "MULTIPLY"
    dark.inputs["Factor"].default_value = 1; dark.inputs["B"].default_value = (0.45, 0.45, 0.45, 1)
    l.new(ambs.outputs["Result"], dark.inputs["A"])
    l.new(half.outputs[0], final.inputs["Factor"])
    l.new(dark.outputs["Result"], final.inputs["A"]); l.new(lit.outputs["Result"], final.inputs["B"])
    l.new(final.outputs["Result"], emit.inputs["Color"]); l.new(emit.outputs[0], go.inputs["Shader"])
    return g

def wrap(mat, group):
    if not mat.use_nodes or any(nd.type == "GROUP" and nd.node_tree == group for nd in mat.node_tree.nodes):
        return False
    nt = mat.node_tree
    out = next((nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL"), None)
    bsdf = next((nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED"), None)
    if not out or not bsdf:
        return False
    gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = group
    base = bsdf.inputs["Base Color"]
    if base.is_linked:
        nt.links.new(base.links[0].from_socket, gn.inputs["Base Color"])
    else:
        gn.inputs["Base Color"].default_value = base.default_value
    nt.links.new(gn.outputs["Shader"], out.inputs["Surface"])
    return True

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.camera = bpy.data.objects[a.camera]
sc.render.filepath = os.path.join(a.out, "S02_original.png")
bpy.ops.render.render(write_still=True)

group = build_group()
if a.apply:
    keys = [k.strip().lower() for k in a.objects.split(",") if k.strip()]
    done = set()
    for ob in bpy.data.objects:
        if ob.type == "MESH" and any(k in ob.name.lower() for k in keys):
            for slot in ob.material_slots:
                if slot.material and slot.material.name not in done and wrap(slot.material, group):
                    done.add(slot.material.name)
    print("wrapped materials:", sorted(done))
    sc.render.filepath = os.path.join(a.out, "S02_painted.png")
    bpy.ops.render.render(write_still=True)
