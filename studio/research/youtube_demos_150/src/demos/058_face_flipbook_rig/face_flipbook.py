"""Study 058 demo: drawn mouth flipbook on a 3D head, keyed from Rhubarb Lip Sync.
blender -b rig.blend -P face_flipbook.py -- --rig RIG --bone head --mouths DIR --rhubarb line.tsv [--save out.blend]
blender -b --factory-startup -P face_flipbook.py -- --test"""
import bpy, sys, os, argparse, math

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--rig", default="")
ap.add_argument("--bone", default="head")
ap.add_argument("--mouths", default="mouths")
ap.add_argument("--rhubarb", default="")
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--save", default="")
ap.add_argument("--test", action="store_true")
a = ap.parse_args(argv)
SHAPES = ["A", "B", "C", "D", "E", "F", "G", "H", "X"]   # Rhubarb mouth set; X = rest

def placeholder_mouths(folder, size=256):
    """Write simple painted-looking mouth PNGs mouth_0001..0009 (dark ellipses of varying opening)."""
    os.makedirs(folder, exist_ok=True)
    openness = [0.05, 0.25, 0.45, 0.7, 0.4, 0.2, 0.15, 0.35, 0.0]
    for i, o in enumerate(openness):
        path = os.path.join(folder, f"mouth_{i + 1:04d}.png")
        if os.path.exists(path):
            continue
        img = bpy.data.images.new(f"m{i}", size, size, alpha=True)
        px = [0.0] * (size * size * 4)
        cx, cy, rx, ry = size / 2, size / 2, size * 0.32, max(size * 0.32 * o, 2)
        for y in range(size):
            for x in range(size):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                lip = abs(y - cy) < 3 and abs(x - cx) < rx          # closed line for X/A
                if d <= 1.0 or lip:
                    k = (y * size + x) * 4
                    px[k:k + 4] = (0.18, 0.05, 0.04, 1.0)           # warm dark line colour
        img.pixels = px
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()

def decal_material(folder):
    m = bpy.data.materials.new("MouthFlipbook")
    m.use_nodes = True
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"   # EEVEE Next transparency
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(folder, "mouth_0001.png"))
    img.source = "SEQUENCE"
    tex.image = img
    tex.interpolation = "Closest"
    iu = tex.image_user
    iu.frame_duration = 9
    iu.frame_start = 1
    iu.use_auto_refresh = True
    emit = nt.nodes.new("ShaderNodeEmission")          # flat drawn colour, unaffected by scene light
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, iu

def build(target, bone):
    bpy.ops.mesh.primitive_plane_add(size=0.06)
    decal = bpy.context.object
    decal.name = "MouthDecal"
    decal.rotation_euler = (math.radians(90), 0, 0)       # face -Y (Blender front)
    mat, iu = decal_material(a.mouths)
    decal.data.materials.append(mat)
    if target.type == "ARMATURE" and bone in target.data.bones:
        decal.parent, decal.parent_type, decal.parent_bone = target, "BONE", bone
        decal.location = (0, 0.0, -0.09)                  # tweak in the viewport onto the lips
    else:
        decal.parent = target
        decal.location = (0, -target.dimensions.y / 2 - 0.002, -target.dimensions.z * 0.18)
    holder = target
    holder["mouth"] = 8                                    # X (rest)
    # driver: image_user.frame_offset = mouth  (frame 1 + offset = which PNG shows)
    fc = mat.node_tree.nodes["Image Texture"].image_user.driver_add("frame_offset")
    var = fc.driver.variables.new()
    var.name = "m"
    var.targets[0].id_type = "OBJECT"
    var.targets[0].id = holder
    var.targets[0].data_path = '["mouth"]'
    fc.driver.expression = "int(m) - frame + 1"            # cancel the scene frame so only `mouth` picks the image
    return holder

def key_rhubarb(holder, tsv, fps):
    with open(tsv) as f:
        rows = [l.strip().split("\t") for l in f if l.strip()]
    for t, shape in rows:
        frame = round(float(t) * fps) + 1
        frame -= (frame - 1) % 2                           # snap to twos
        holder["mouth"] = SHAPES.index(shape) if shape in SHAPES else 8
        holder.keyframe_insert('["mouth"]', frame=frame)
    for fc in (holder.animation_data.action.fcurves if holder.animation_data else []):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    print(f"keyed {len(rows)} mouth changes")

placeholder_mouths(a.mouths)
if a.test or not a.rig:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 1.6))
    target = bpy.context.object
    target.name = "TestHead"
else:
    target = bpy.data.objects[a.rig]
holder = build(target, a.bone)
if a.rhubarb:
    key_rhubarb(holder, a.rhubarb, a.fps)
elif a.test:
    for i, s in enumerate("XBCDEFAX"):                     # a short fake line
        holder["mouth"] = SHAPES.index(s)
        holder.keyframe_insert('["mouth"]', frame=1 + i * 4)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
print("flipbook ready on", target.name)
