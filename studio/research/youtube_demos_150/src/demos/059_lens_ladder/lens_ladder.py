"""Study 059 demo: equal-subject-size lens ladder, and a tilt-shift miniature mode.
blender -b set.blend -P lens_ladder.py -- [--camera CAM] [--target x,y,z] [--lenses 24,35,50,85] [--out DIR]
blender -b set.blend -P lens_ladder.py -- --tiltshift --target 0,0,0 --height 120 [--out DIR]"""
import bpy, sys, os, argparse, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--camera", default="CAM_S07_the_condition")
ap.add_argument("--target", default="1.10,-0.05,0.42")     # S07 target, sc01/set_cameras.md
ap.add_argument("--lenses", default="24,35,50,85")
ap.add_argument("--tiltshift", action="store_true")
ap.add_argument("--height", type=float, default=120.0)     # aerial height for tilt-shift (m)
ap.add_argument("--out", default="lenses")
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
target = Vector(tuple(float(v) for v in a.target.split(",")))

sc = bpy.context.scene
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 480, 270, 100

def aim(ob, point):
    d = point - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def new_cam(name, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    return ob

if not a.tiltshift:
    base = bpy.data.objects[a.camera]
    base_lens = base.data.lens
    base_pos = base.matrix_world.translation.copy()
    ray = (base_pos - target)
    base_dist = ray.length
    ray.normalize()
    paths = []
    for f in (int(x) for x in a.lenses.split(",")):
        c = new_cam(f"LADDER_{f}mm", f)
        c.data.sensor_width = base.data.sensor_width
        c.location = target + ray * (base_dist * f / base_lens)   # equal subject size
        aim(c, target)
        sc.camera = c
        p = os.path.join(a.out, f"lens_{f:03d}mm.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
        print(f"{f} mm at {(c.location - target).length:.2f} m")
    # tile 2x2 (or 1xN) with Blender images only
    imgs = [bpy.data.images.load(p) for p in paths]
    w, h = imgs[0].size
    cols = 2 if len(imgs) == 4 else len(imgs)
    rows = math.ceil(len(imgs) / cols)
    sheet = bpy.data.images.new("ladder", w * cols, h * rows)
    px = [0.0] * (w * cols * h * rows * 4)
    for i, im in enumerate(imgs):
        src = list(im.pixels)
        cx, cy = i % cols, rows - 1 - i // cols
        for y in range(h):
            s = ((cy * h + y) * w * cols + cx * w) * 4
            px[s:s + w * 4] = src[y * w * 4:(y + 1) * w * 4]
    sheet.pixels = px
    sheet.filepath_raw = os.path.join(a.out, "lens_ladder.png")
    sheet.file_format = "PNG"
    sheet.save()
else:
    c = new_cam("TILTSHIFT_CAM", 35)
    c.location = target + Vector((0, -a.height * 0.9, a.height))  # ~48 degree look-down
    aim(c, target)
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = (c.location - target).length
    # Miniature look needs a very shallow band at long distance: scale aperture with distance.
    c.data.dof.aperture_fstop = max(0.05, 0.6 * (10.0 / a.height))
    sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = os.path.join(a.out, "tiltshift.png")
    bpy.ops.render.render(write_still=True)
print("done ->", a.out)
