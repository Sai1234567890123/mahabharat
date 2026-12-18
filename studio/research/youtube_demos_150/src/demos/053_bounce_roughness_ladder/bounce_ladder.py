"""Study 053 demo: bounce ladder and roughness swatch on the hermitage set.
Blender 5.x:  blender -b hermitage_set.blend -P bounce_ladder.py -- --mode bounces|rough --out DIR [--device CPU|CUDA]
Never saves the .blend."""
import bpy, sys, os, time, argparse, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mode", default="bounces", choices=["bounces", "rough"])
ap.add_argument("--out", default="ladder")
ap.add_argument("--camera", default="CAM_S02_vyasa_cu")
ap.add_argument("--device", default="CPU")
ap.add_argument("--samples", type=int, default=64)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU" if a.device == "CUDA" else "CPU"
if a.device == "CUDA":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 270, 100
sc.render.image_settings.file_format = "PNG"
cam = bpy.data.objects.get(a.camera)
if cam is None:
    raise SystemExit(f"camera {a.camera} not found; see studio/episodes/s1e01_the_scribe/sc01/set_cameras.md")
sc.camera = cam

def render(path):
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t

def tile(paths, cols, out):
    """Tile PNGs into one sheet using Blender images only (no PIL needed)."""
    imgs = [bpy.data.images.load(p) for p in paths]
    w, h = imgs[0].size
    rows = math.ceil(len(imgs) / cols)
    sheet = bpy.data.images.new("sheet", w * cols, h * rows, alpha=False)
    px = [0.0] * (w * cols * h * rows * 4)
    for i, im in enumerate(imgs):
        src = list(im.pixels)
        cx, cy = i % cols, rows - 1 - i // cols  # first tile top-left
        for y in range(h):
            row = src[y * w * 4:(y + 1) * w * 4]
            start = ((cy * h + y) * w * cols + cx * w) * 4
            px[start:start + w * 4] = row
    sheet.pixels = px
    sheet.filepath_raw = out
    sheet.file_format = "PNG"
    sheet.save()

if a.mode == "bounces":
    paths = []
    for b in (0, 1, 2, 4):
        c = sc.cycles
        c.max_bounces = b
        c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = b
        c.volume_bounces = min(b, 1)
        p = os.path.join(a.out, f"bounce_{b}.png")
        secs = render(p)
        os.rename(p, os.path.join(a.out, f"bounce_{b}_{secs:.0f}s.png"))
        paths.append(os.path.join(a.out, f"bounce_{b}_{secs:.0f}s.png"))
        print(f"bounces={b}: {secs:.1f}s")
    tile(paths, 2, os.path.join(a.out, "bounce_ladder.png"))
else:
    # Base colours (linear-ish) for our hero metals and earth; tweak to match step 5 repaints.
    mats = {"brass": (0.80, 0.55, 0.22, 1.0), "gold": (0.95, 0.70, 0.30, 1.0),
            "clay": (0.45, 0.25, 0.15, 0.0), "cloth": (0.85, 0.78, 0.62, 0.0)}  # 4th = metallic
    roughs = (0.0, 0.3, 0.6, 1.0)
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    right = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    up = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    centre = cam.matrix_world.translation + fwd * 1.2
    coll = bpy.data.collections.new("ROUGH_SWATCH")
    sc.collection.children.link(coll)
    for r_i, (name, col) in enumerate(mats.items()):
        for c_i, r in enumerate(roughs):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, segments=32, ring_count=16)
            s = bpy.context.object
            for c in s.users_collection:
                c.objects.unlink(s)
            coll.objects.link(s)
            s.location = centre + right * ((c_i - 1.5) * 0.11) + up * ((1.5 - r_i) * 0.11)
            bpy.ops.object.shade_smooth()
            m = bpy.data.materials.new(f"sw_{name}_{r}")
            m.use_nodes = True
            bsdf = m.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Base Color"].default_value = (*col[:3], 1.0)
            bsdf.inputs["Metallic"].default_value = col[3]
            bsdf.inputs["Roughness"].default_value = r
            s.data.materials.append(m)
    sc.cycles.max_bounces = 4
    secs = render(os.path.join(a.out, "rough_swatch.png"))
    print(f"swatch rows brass/gold/clay/cloth, cols roughness {roughs}: {secs:.1f}s")
