"""Painted dot shader: Guilty-Gear-style control (dot-product light, lit/shadow colours, rim, inverted hull,
proxy face normals) with a soft band instead of hard cel, per studio/bible.md "painted 3D".
Blender 5.x: blender -b <hero.blend> -P painted_dot_shader.py -- [--objects A,B] [--head Head] [--band 0.25] [--render out.png]
Not run in the study container (no Blender here)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--objects", default="")
ap.add_argument("--head", default="")
ap.add_argument("--band", type=float, default=0.25, help="width of the soft light/shadow transition")
ap.add_argument("--outline", type=float, default=0.004, help="outline thickness in m")
ap.add_argument("--render", default="")
a = ap.parse_args(argv)
GOLD, BLUE = (1.0, 0.761, 0.478), (0.243, 0.353, 0.525)   # #FFC27A, #3E5A86

# --- key light: the shader reads its direction, the scene light does not need to cast shadows on skin
sun = bpy.data.objects.get("KEY_SUN")
if not sun:
    sun = bpy.data.objects.new("KEY_SUN", bpy.data.lights.new("KEY_SUN", "SUN"))
    bpy.context.scene.collection.objects.link(sun)
    sun.rotation_euler = (0.9, 0.0, 0.7)   # low warm sun from camera-left
sun.data.color = GOLD

def node_group():
    ng = bpy.data.node_groups.get("PaintedDot")
    if ng: return ng
    ng = bpy.data.node_groups.new("PaintedDot", "ShaderNodeTree")
    I = ng.interface
    I.new_socket("Albedo", in_out="INPUT", socket_type="NodeSocketColor").default_value = (0.8, 0.6, 0.5, 1)
    I.new_socket("Threshold", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 0.0
    I.new_socket("Rim", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 0.0
    I.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    geo = N.new("ShaderNodeNewGeometry")
    lvec = N.new("ShaderNodeCombineXYZ"); lvec.name = "LightDir"
    for i, ax in enumerate("XYZ"):   # sun +Z axis (direction toward the light) via drivers
        d = lvec.inputs[ax].driver_add("default_value").driver
        v = d.variables.new(); v.targets[0].id = sun; v.targets[0].data_path = f"matrix_world[{i}][2]"
        d.expression = v.name
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dot.inputs[0]); L.new(lvec.outputs[0], dot.inputs[1])
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    L.new(dot.outputs["Value"], sub.inputs[0]); L.new(gi.outputs["Threshold"], sub.inputs[1])
    band = N.new("ShaderNodeMapRange"); band.interpolation_type = "SMOOTHSTEP"
    band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = -a.band / 2, a.band / 2
    L.new(sub.outputs[0], band.inputs["Value"])
    lit = N.new("ShaderNodeMix"); lit.data_type = "RGBA"; lit.blend_type = "MULTIPLY"; lit.inputs[0].default_value = 1
    lit.inputs[7].default_value = GOLD + (1,); L.new(gi.outputs["Albedo"], lit.inputs[6])
    # shadow: hue-shift toward blue and keep saturation (video 16:05), not just darker
    hsv = N.new("ShaderNodeHueSaturation")
    hsv.inputs["Hue"].default_value, hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = 0.56, 1.1, 0.55
    L.new(gi.outputs["Albedo"], hsv.inputs["Color"])
    shd = N.new("ShaderNodeMix"); shd.data_type = "RGBA"; shd.blend_type = "MIX"; shd.inputs[0].default_value = 0.35
    L.new(hsv.outputs[0], shd.inputs[6]); shd.inputs[7].default_value = BLUE + (1,)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(band.outputs[0], mix.inputs[0]); L.new(shd.outputs[2], mix.inputs[6]); L.new(lit.outputs[2], mix.inputs[7])
    # rim: 1 - |N.V| narrowed, added warm
    fres = N.new("ShaderNodeLayerWeight"); fres.inputs["Blend"].default_value = 0.15
    rim = N.new("ShaderNodeMath"); rim.operation = "MULTIPLY"
    L.new(fres.outputs["Facing"], rim.inputs[0]); L.new(gi.outputs["Rim"], rim.inputs[1])
    add = N.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"
    L.new(rim.outputs[0], add.inputs[0]); L.new(mix.outputs[2], add.inputs[6]); add.inputs[7].default_value = GOLD + (1,)
    em = N.new("ShaderNodeEmission"); L.new(add.outputs[2], em.inputs["Color"])   # unlit: our shader IS the light
    L.new(em.outputs[0], go.inputs["Shader"])
    return ng

def wrap_material(mat, ng):
    nt = mat.node_tree
    if not nt or "PaintedDot" in nt.nodes: return
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = ng; g.name = "PaintedDot"
    if bsdf and bsdf.inputs["Base Color"].is_linked:
        nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, g.inputs["Albedo"])
    elif bsdf:
        g.inputs["Albedo"].default_value = bsdf.inputs["Base Color"].default_value
    if out: nt.links.new(g.outputs["Shader"], out.inputs["Surface"])

def outline_mat():
    m = bpy.data.materials.get("Outline_InvHull") or bpy.data.materials.new("Outline_InvHull")
    m.use_nodes = True; m.use_backface_culling = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.04, 0.06, 1)
    return m

def add_outline(ob):
    if "InvHull" in ob.modifiers: return
    ob.data.materials.append(outline_mat())
    if "outline_w" not in ob.vertex_groups:   # 1 everywhere; paint 0 on the face to drop face lines (video 2:20)
        vg = ob.vertex_groups.new(name="outline_w"); vg.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    s = ob.modifiers.new("InvHull", "SOLIDIFY")
    s.thickness, s.offset, s.use_flip_normals, s.use_rim = a.outline, 1.0, True, False
    s.vertex_group = "outline_w"; s.material_offset = len(ob.data.materials) - 1

def proxy_normals(head):
    px = bpy.data.objects.get("Head_proxy")
    if not px:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
        px = bpy.context.active_object; px.name = "Head_proxy"
        px.location = head.matrix_world.translation
        px.dimensions = head.dimensions; px.hide_render = True; px.display_type = "WIRE"
        # unparented on purpose: the proxy stays in rest pose, so posing never changes the transferred normals
    dt = head.modifiers.new("ProxyNormals", "DATA_TRANSFER")   # added last = after Armature (video 24:33)
    dt.object = px; dt.use_loop_data = True; dt.data_types_loops = {"CUSTOM_NORMAL"}
    dt.loop_mapping = "POLYINTERP_NEAREST"; dt.mix_factor = 0.8
    dt.use_object_transform = False   # match in local space so the posed head still finds its proxy

ng = node_group()
names = [n for n in a.objects.split(",") if n]
targets = [bpy.data.objects[n] for n in names if n in bpy.data.objects] or \
          [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
for ob in targets:
    for slot in ob.material_slots:
        if slot.material: wrap_material(slot.material, ng)
    add_outline(ob)
if a.head and a.head in bpy.data.objects:
    proxy_normals(bpy.data.objects[a.head])
print(f"painted_dot_shader: {len(targets)} objects")
if a.render:
    bpy.context.scene.render.filepath = bpy.path.abspath(a.render); bpy.ops.render.render(write_still=True)
else:
    p = bpy.data.filepath.replace(".blend", "_painted.blend") or "//painted.blend"
    bpy.ops.wm.save_as_mainfile(filepath=p, copy=True); print("saved", p)
