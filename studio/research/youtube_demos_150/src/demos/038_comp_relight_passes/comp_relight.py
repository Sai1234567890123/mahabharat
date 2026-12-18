"""Relight a shot in the compositor from render passes (study 038, Noggi: the final light is designed in comp from a
flat colour pass and a normal pass, not taken as the renderer computes it).

Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P comp_relight.py -- --camera CAM_S02_vyasa_cu --out C:/tmp/relight
Writes <out>/beauty.png (the normal render) and <out>/relit.png (base colour x soft gold/blue ramp from the normal
pass + a narrow rim + AO), so sai can compare. Does not save the .blend unless --save is given.
Not run in the study container (no Blender there). Written against the 4.x/5.x compositor API with fallbacks."""
import bpy, sys, os, argparse, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", default="CAM_S02_vyasa_cu")
ap.add_argument("--out", default="//relight")
ap.add_argument("--key", default="-0.55,-0.35,0.75", help="key light direction in camera space (x right, y up, z to camera)")
ap.add_argument("--rim", default="0.9,0.25,-0.35", help="rim light direction, camera space")
ap.add_argument("--res", default="960x540")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--save", action="store_true")
a = ap.parse_args(argv)

GOLD, MID, BLUE = (1.0, 0.76, 0.48, 1), (0.78, 0.62, 0.52, 1), (0.24, 0.35, 0.53, 1)   # bible #FFC27A / mid / #3E5A86
RIM = (1.0, 0.94, 0.80, 1)

sc = bpy.context.scene
sc.camera = bpy.data.objects[a.camera]
w, h = (int(x) for x in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
sc.render.engine = "CYCLES"                    # the video's point: Cycles gives clean, smooth shadow edges
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
out = bpy.path.abspath(a.out)
os.makedirs(out, exist_ok=True)

# 1 passes: flat colour (DiffCol), light (DiffDir+Ind), normal, AO
vl = sc.view_layers[0]
vl.use_pass_diffuse_color = True
vl.use_pass_diffuse_direct = True
vl.use_pass_diffuse_indirect = True
vl.use_pass_normal = True
vl.use_pass_ambient_occlusion = True

# 2 beauty render first, written as-is
sc.render.use_compositing = False
sc.render.filepath = os.path.join(out, "beauty.png")
bpy.ops.render.render(write_still=True)

# 3 compositor tree (5.x: scene.compositing_node_group; 4.x: scene.use_nodes + scene.node_tree)
if hasattr(sc, "compositing_node_group"):
    tree = bpy.data.node_groups.new("RELIGHT_038", "CompositorNodeTree")
    sc.compositing_node_group = tree
else:
    sc.use_nodes = True
    tree = sc.node_tree
nt = tree.nodes
for n in list(nt):
    nt.remove(n)
L = tree.links

def node(*types):
    for t in types:
        try:
            return nt.new(t)
        except RuntimeError:
            continue
    raise RuntimeError("no node type among %s" % (types,))

def mix(blend, a_sock, b_sock, fac=1.0):
    m = node("CompositorNodeMixRGB", "ShaderNodeMix")
    if m.bl_idname == "ShaderNodeMix":
        m.data_type = "RGBA"
        m.blend_type = blend
        m.inputs[0].default_value = fac
        L.new(a_sock, m.inputs[6]); L.new(b_sock, m.inputs[7])
        return m.outputs[2]
    m.blend_type = blend
    m.inputs[0].default_value = fac
    L.new(a_sock, m.inputs[1]); L.new(b_sock, m.inputs[2])
    return m.outputs[0]

def facing(normal_sock, direction):
    """dot(normal, direction) in camera space, via the Normal node."""
    d = Vector([float(x) for x in direction.split(",")]).normalized()
    try:                                            # 5.3: the Normal node has no inputs; use a dot product
        nn = node("ShaderNodeVectorMath"); nn.operation = "DOT_PRODUCT"
        L.new(normal_sock, nn.inputs[0]); nn.inputs[1].default_value = d
        return nn.outputs["Value"]
    except RuntimeError:
        nn = node("CompositorNodeNormal")
    try:
        nn.outputs["Normal"].default_value = d          # 4.x
    except Exception:
        nn.inputs["Direction"].default_value = d
    L.new(normal_sock, nn.inputs["Normal"])
    return nn.outputs["Dot"]

def ramp(sock, stops):
    r = node("CompositorNodeValToRGB", "ShaderNodeValToRGB")
    cr = r.color_ramp
    cr.interpolation = "EASE"                    # soft bands: the bible bans hard cel steps
    while len(cr.elements) < len(stops):
        cr.elements.new(0.5)
    for el, (pos, col) in zip(cr.elements, stops):
        el.position, el.color = pos, col
    L.new(sock, r.inputs[0])
    return r.outputs[0]

rl = node("CompositorNodeRLayers")
rl.scene = sc
o = rl.outputs
# camera-space normals: the Normal pass is world space, so rotate with the camera via a matrix is not available in
# comp; instead we express the key in world space here and feed that to the Normal node.
cam_rot = sc.camera.matrix_world.to_3x3()
def to_world(s):
    v = cam_rot @ Vector([float(x) for x in s.split(",")])
    return ",".join("%.4f" % c for c in v)

key_dot = facing(o["Normal"], to_world(a.key))
shade = ramp(key_dot, [(0.0, BLUE), (0.45, MID), (0.7, GOLD)])
lit = mix("MULTIPLY", (o.get("DiffCol") or o["Diffuse Color"]), shade)

rim_dot = facing(o["Normal"], to_world(a.rim))
rim = ramp(rim_dot, [(0.0, (0, 0, 0, 1)), (0.82, (0, 0, 0, 1)), (0.9, RIM)])
lit = mix("ADD", lit, rim, 0.6)

ao = o.get("AO") or o.get("Ambient Occlusion")
if ao is not None:
    lit = mix("MULTIPLY", lit, ao, 0.5)          # contact darkening stays; drop shadows are optional (video 13:05)

alpha = node("CompositorNodeSetAlpha")
L.new(lit, alpha.inputs["Image"]); L.new(o["Alpha"], alpha.inputs["Alpha"])
try:
    comp = node("CompositorNodeComposite")
    L.new(alpha.outputs[0], comp.inputs[0])
except RuntimeError:
    go = node("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    L.new(alpha.outputs[0], go.inputs[0])

sc.render.use_compositing = True
sc.render.filepath = os.path.join(out, "relit.png")
bpy.ops.render.render(write_still=True)
print("[038] wrote", out)
if a.save:
    bpy.ops.wm.save_mainfile()
