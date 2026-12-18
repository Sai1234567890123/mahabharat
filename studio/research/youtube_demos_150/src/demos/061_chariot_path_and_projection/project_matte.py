"""Study 061 demo: camera-projected painted matte on simple hill geometry (step 6 far ground).
blender -b hermitage_set.blend -P project_matte.py -- [--image matte.png] [--mesh OBJ] [--camera CAM] [--out DIR] [--save f.blend]"""
import bpy, sys, os, argparse, math

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--image", default="")
ap.add_argument("--mesh", default="")
ap.add_argument("--camera", default="CAM_S01_hermitage_dawn")
ap.add_argument("--y", type=float, default=9.0)          # backdrop distance behind the river (river at Y > +4.65 m)
ap.add_argument("--out", default="matte_test")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene
cam = bpy.data.objects[a.camera]

# 1. Projector = a frozen copy of the shot camera (projection stays put if the shot camera later moves).
proj = cam.copy(); proj.data = cam.data.copy(); proj.name = "MATTE_PROJECTOR"
sc.collection.objects.link(proj)
proj.animation_data_clear()

# 2. Backdrop geometry: a wide subdivided strip with gentle hills, or a given mesh.
if a.mesh:
    hill = bpy.data.objects[a.mesh]
else:
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=64, y_subdivisions=8, size=1, location=(0, a.y, 0))
    hill = bpy.context.object
    hill.name = "MATTE_HILLS"
    hill.scale = (40, 6, 1)
    hill.rotation_euler = (math.radians(80), 0, 0)        # nearly vertical, leaning back
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for v in hill.data.vertices:                          # cheap hill silhouette: sum of sines
        x = v.co.x
        v.co.z += 0.6 * (math.sin(x * 0.35) + 0.5 * math.sin(x * 0.9 + 1.3)) * max(0.0, (v.co.z + 3) / 6)
uv = hill.data.uv_layers.get("matte_uv") or hill.data.uv_layers.new(name="matte_uv")

# 3. UV Project modifier from the projector, with the render aspect.
mod = hill.modifiers.new("MatteProject", "UV_PROJECT")
mod.uv_layer = uv.name
mod.projector_count = 1
mod.projectors[0].object = proj
mod.aspect_x = sc.render.resolution_x / sc.render.resolution_y
mod.aspect_y = 1.0

# 4. Material: image through the projected UVs, emission so the painted value is kept (paint already holds light).
img = None
if a.image and os.path.exists(a.image):
    img = bpy.data.images.load(os.path.abspath(a.image))
else:  # placeholder: dawn sky-to-hill gradient with blue shadow bands (bible colours)
    w, h = 512, 288
    img = bpy.data.images.new("matte_placeholder", w, h)
    px = []
    for y in range(h):
        t = y / h
        for x in range(w):
            ridge = 0.45 + 0.08 * math.sin(x * 0.03) + 0.04 * math.sin(x * 0.11)
            if t < ridge:   # hills: blue-violet shadow mass
                px += [0.22, 0.26 + 0.1 * t, 0.45 + 0.2 * t, 1]
            else:           # dawn sky: gold to pale
                px += [1.0, 0.78 + 0.15 * t, 0.5 + 0.4 * t, 1]
    img.pixels = px
m = bpy.data.materials.new("MATTE_projected")
m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = uv.name
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.extension = "CLIP"
em = nt.nodes.new("ShaderNodeEmission")
nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
nt.links.new(tex.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs[0], out.inputs["Surface"])
hill.data.materials.clear(); hill.data.materials.append(m)

# 5. Render the shot, plus a 0.5 m push-in to check parallax.
sc.camera = cam
sc.render.filepath = os.path.join(a.out, "S01_matte.png")
bpy.ops.render.render(write_still=True)
cam.location = cam.location + (cam.matrix_world.to_quaternion() @ __import__("mathutils").Vector((0, 0, -0.5)))
sc.render.filepath = os.path.join(a.out, "S01_matte_pushin.png")
bpy.ops.render.render(write_still=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
print("matte projected ->", a.out)
