"""Petal manifestation: a figure that assembles from flower petals (study 033's Geometry Nodes 'leaf lady').
Blender 5.x, headless:
  blender -b world/hermitage/hermitage_set.blend -P petal_manifest.py -- [--target GANESHA_body] [--cam CAM_S06_ganesha_arrives]
        [--petal marigold|lotus] [--frames 1-72] [--render] [--save out.blend]
Builds a Geometry Nodes modifier on the target mesh:
  points on the surface -> petal instances lying ALONG the surface (distribute 'Rotation' = surface normal, the
  curvature fix from the video) -> a 'Spread' input pushes each petal out on a random vector and spins it;
  a 'face' vertex group (if present) gets a second, denser layer of smaller petals so the face reads (her trick);
  4D noise keeps petals breathing. Spread is keyed 1 -> 0 over the frame range: the petal cloud gathers into the
  figure, bottom first. The target mesh itself is hidden in render.
Not run in the study container (no Blender there)."""
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--target", default="")
ap.add_argument("--cam", default="CAM_S06_ganesha_arrives")
ap.add_argument("--petal", default="marigold", choices=["marigold", "lotus"])
ap.add_argument("--frames", default="1-72")
ap.add_argument("--render", action="store_true")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene
f0, f1 = (int(v) for v in a.frames.split("-"))

# ---- target: given mesh, or a seated stand-in on Ganesha's mat (+1.45, 0.08), sc01/set_cameras.md ----------
if a.target and a.target in bpy.data.objects:
    tgt = bpy.data.objects[a.target]
else:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(1.45, 0.08, 0.6), segments=48, ring_count=24)
    tgt = bpy.context.active_object; tgt.name = "PETAL_standin"; tgt.scale = (1.0, 0.85, 1.1)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(1.45, 0.02, 1.35), segments=32, ring_count=16)
    head = bpy.context.active_object
    vg = head.vertex_groups.new(name="face"); vg.add([v.index for v in head.data.vertices], 1.0, "REPLACE")
    tgt.select_set(True); head.select_set(True); bpy.context.view_layer.objects.active = tgt
    bpy.ops.object.join()
    print("[033] using stand-in target (sphere body + head with 'face' group)")

# ---- petal mesh: a cupped, tapered quad strip --------------------------------------------------------------
COL = {"marigold": ((1.0, 0.55, 0.06, 1), (1.0, 0.78, 0.2, 1)), "lotus": ((0.95, 0.55, 0.65, 1), (1.0, 0.86, 0.9, 1))}[a.petal]
me = bpy.data.meshes.new("PETAL_mesh")
L, W = 0.05, 0.03
verts = [(0, 0, 0)]
for i in range(1, 5):
    y = L * i / 4; w = W * math.sin(math.pi * i / 4.5); z = 0.006 * (i / 4) ** 2
    verts += [(-w / 2, y, z + 0.004), (w / 2, y, z + 0.004)]
faces = [(0, 2, 1)] + [(1 + 2 * k, 2 + 2 * k, 4 + 2 * k, 3 + 2 * k) for k in range(3)]
me.from_pydata(verts, [], faces)
petal = bpy.data.objects.get("PETAL_src") or bpy.data.objects.new("PETAL_src", me)
if petal.name not in sc.collection.objects:
    sc.collection.objects.link(petal)
petal.hide_render = petal.hide_viewport = True
mat = bpy.data.materials.new("M_petal_" + a.petal); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = COL[0]
if "Subsurface Weight" in b.inputs: b.inputs["Subsurface Weight"].default_value = 0.3   # petals glow when backlit
b.inputs["Roughness"].default_value = 0.6
me.materials.append(mat)

# ---- node group --------------------------------------------------------------------------------------------
ng = bpy.data.node_groups.new("PetalManifest", "GeometryNodeTree")
I = ng.interface
I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
s_spread = I.new_socket("Spread", in_out="INPUT", socket_type="NodeSocketFloat"); s_spread.default_value = 1.0
s_spread.min_value, s_spread.max_value = 0.0, 1.0
s_dens = I.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat"); s_dens.default_value = 900.0
s_rad = I.new_socket("Radius", in_out="INPUT", socket_type="NodeSocketFloat"); s_rad.default_value = 1.6
s_noise = I.new_socket("Noise", in_out="INPUT", socket_type="NodeSocketFloat"); s_noise.default_value = 0.015
I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N, Lk = ng.nodes.new, ng.links.new
gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
pinfo = N("GeometryNodeObjectInfo"); pinfo.inputs["Object"].default_value = petal

def vmath(op, a_=None, b_=None, scale=None):
    n = N("ShaderNodeVectorMath"); n.operation = op
    if a_ is not None: Lk(a_, n.inputs[0])
    if b_ is not None: Lk(b_, n.inputs[1])
    if scale is not None: Lk(scale, n.inputs["Scale"])
    return n

def layer(selection_attr, density_mult, petal_scale, seed):
    dist = N("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    Lk(gi.outputs["Geometry"], dist.inputs["Mesh"])
    dens = N("ShaderNodeMath"); dens.operation = "MULTIPLY"; dens.inputs[1].default_value = density_mult
    Lk(gi.outputs["Density"], dens.inputs[0]); Lk(dens.outputs[0], dist.inputs["Density"])
    dist.inputs["Seed"].default_value = seed
    if selection_attr:
        na = N("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = selection_attr
        cmp = N("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "GREATER_THAN"; cmp.inputs[1].default_value = 0.5
        Lk(na.outputs["Attribute"], cmp.inputs[0]); Lk(cmp.outputs[0], dist.inputs["Selection"])
    # spread offset: random direction * radius * spread, biased upward; height delays assembly (bottom first)
    rnd = N("FunctionNodeRandomValue"); rnd.data_type = "FLOAT_VECTOR"
    rnd.inputs["Min"].default_value = (-1, -1, -0.2); rnd.inputs["Max"].default_value = (1, 1, 1.2)
    rnd.inputs["Seed"].default_value = seed + 11
    pos = N("GeometryNodeInputPosition"); sep = N("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sep.inputs[0])
    delay = N("ShaderNodeMapRange"); delay.inputs["From Min"].default_value = 0.0; delay.inputs["From Max"].default_value = 2.0
    delay.inputs["To Min"].default_value = 1.0; delay.inputs["To Max"].default_value = 1.6
    Lk(sep.outputs["Z"], delay.inputs["Value"])
    sp = N("ShaderNodeMath"); sp.operation = "MULTIPLY"; sp.use_clamp = True
    Lk(gi.outputs["Spread"], sp.inputs[0]); Lk(delay.outputs["Result"], sp.inputs[1])
    amt = N("ShaderNodeMath"); amt.operation = "MULTIPLY"; Lk(sp.outputs[0], amt.inputs[0]); Lk(gi.outputs["Radius"], amt.inputs[1])
    off = vmath("SCALE", rnd.outputs["Value"], scale=amt.outputs[0])
    # breathing noise (4D, W driven by frame)
    nz = N("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 3.0
    Lk(pos.outputs[0], nz.inputs["Vector"])
    fc = nz.inputs["W"].driver_add("default_value"); fc.driver.expression = "frame/48"
    centred = vmath("SUBTRACT", nz.outputs["Color"]); centred.inputs[1].default_value = (0.5, 0.5, 0.5)
    nscale = vmath("SCALE", centred.outputs[0], scale=gi.outputs["Noise"])
    total = vmath("ADD", off.outputs[0], nscale.outputs[0])
    setp = N("GeometryNodeSetPosition"); Lk(dist.outputs["Points"], setp.inputs["Geometry"]); Lk(total.outputs[0], setp.inputs["Offset"])
    # rotation: along the surface (normal-aligned) plus a spin that fades as spread -> 0
    spin = N("FunctionNodeRandomValue"); spin.data_type = "FLOAT_VECTOR"
    spin.inputs["Min"].default_value = (-math.pi, -math.pi, -math.pi); spin.inputs["Max"].default_value = (math.pi, math.pi, math.pi)
    spin.inputs["Seed"].default_value = seed + 23
    spin_s = vmath("SCALE", spin.outputs["Value"], scale=sp.outputs[0])
    e2r = N("FunctionNodeEulerToRotation"); Lk(spin_s.outputs[0], e2r.inputs[0])
    rot = N("FunctionNodeRotateRotation"); Lk(dist.outputs["Rotation"], rot.inputs["Rotation"]); Lk(e2r.outputs[0], rot.inputs["Rotate By"])
    inst = N("GeometryNodeInstanceOnPoints"); Lk(setp.outputs[0], inst.inputs["Points"])
    Lk(pinfo.outputs["Geometry"], inst.inputs["Instance"]); Lk(rot.outputs[0], inst.inputs["Rotation"])
    rs = N("FunctionNodeRandomValue"); rs.data_type = "FLOAT"
    en = lambda socks, n: [x for x in socks if x.enabled and x.name == n][0]   # socket order changed in 5.x
    en(rs.inputs, "Min").default_value, en(rs.inputs, "Max").default_value = petal_scale * 0.7, petal_scale * 1.3
    Lk(en(rs.outputs, "Value"), inst.inputs["Scale"])
    return inst

body = layer("", 1.0, 1.0, 3)
face = layer("face", 3.0, 0.55, 7)          # denser, smaller petals so the face reads
join = N("GeometryNodeJoinGeometry")
Lk(body.outputs[0], join.inputs[0]); Lk(face.outputs[0], join.inputs[0])
Lk(join.outputs[0], go.inputs["Geometry"])

mod = tgt.modifiers.new("PetalManifest", "NODES"); mod.node_group = ng
key = s_spread.identifier
if hasattr(mod, "properties") and hasattr(mod.properties, "inputs"):     # 5.x: inputs are RNA structs, not ID props
    inp = getattr(mod.properties.inputs, key)
    inp.value = 1.0; inp.keyframe_insert("value", frame=f0)
    inp.value = 0.0; inp.keyframe_insert("value", frame=f1)
else:
    mod[key] = 1.0; mod.keyframe_insert(f'["{key}"]', frame=f0)
    mod[key] = 0.0; mod.keyframe_insert(f'["{key}"]', frame=f1)
print(f"[033] PetalManifest on {tgt.name}: spread 1 -> 0 over frames {f0}-{f1} ({a.petal})")

if a.render:
    sc.camera = bpy.data.objects[a.cam]
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = "//petal_manifest/" + a.cam + "_"
    bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
