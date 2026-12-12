"""Shared helpers for the production pipeline (cloud Blender 5.3, `pip install bpy==5.3.1`, run with `python3 -I`).

Conventions every stage follows (see README.md, "Contract"):
  * metres, Z up, the asset faces -Y, a character's left is +X, feet (or the prop's base) at z = 0, origin at the base centre;
  * objects are named <NAME>_body (character mesh), <NAME>_rig (Rigify armature), <NAME>_<part> for extras, <NAME>_LOD1..;
  * a stage reads one input (.glb or .blend) and writes into OUT_DIR, never over its input, never into git:
        OUT_DIR/<name>_<stage>.blend  (+ .glb where useful)   OUT_DIR/<name>_<stage>.json (report)   OUT_DIR/checks/*.jpg
  * the default OUT_DIR root is /mnt/project-files/production_assets/<name>/ (shared, outlives the container).
"""
import json, math, os, pathlib, sys, time

import bpy
from mathutils import Vector

OUT_ROOT = pathlib.Path(os.environ.get("PROD_OUT", "/mnt/project-files/production_assets"))


def argv():
    """script arguments, whether run as `python3 -I x.py a b` or `blender -b -P x.py -- a b`"""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]


def out_dir(name, sub=None):
    d = OUT_ROOT / name if sub is None else OUT_ROOT / name / sub
    d.mkdir(parents=True, exist_ok=True)
    return d


def no_overwrite(path):
    """path, or path with _v2, _v3 ... added before the suffix if it already exists"""
    p = pathlib.Path(path)
    if not p.exists():
        return p
    i = 2
    while True:
        q = p.with_name(f"{p.stem}_v{i}{p.suffix}")
        if not q.exists():
            return q
        i += 1


def load(path):
    """open a .blend, or import a .glb/.gltf/.fbx/.obj into an empty scene; returns the mesh objects"""
    path = str(path)
    if path.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ext = path.rsplit(".", 1)[-1].lower()
        if ext in ("glb", "gltf"):
            bpy.ops.import_scene.gltf(filepath=path)
        elif ext == "fbx":
            bpy.ops.import_scene.fbx(filepath=path)
        elif ext == "obj":
            bpy.ops.wm.obj_import(filepath=path)
        else:
            raise SystemExit(f"cannot load {path}")
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def apply_all_transforms(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def normalize(objs, height=None, size=None):
    """scale so the asset is HEIGHT m tall (or its longest side SIZE m), base centre at the origin, transforms applied.
    Orientation is not guessed here: TRELLIS GLBs import Y-up -> Z-up already, facing -Y."""
    apply_all_transforms(objs)
    lo, hi = bbox(objs)
    ext = hi - lo
    s = 1.0
    if height:
        s = height / max(ext.z, 1e-9)
    elif size:
        s = size / max(ext.x, ext.y, ext.z, 1e-9)
    off = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    for o in objs:
        me = o.data
        for v in me.vertices:
            v.co = (v.co + off) * s
        me.update()
    return s


def stats(o):
    me = o.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    quads = sum(1 for p in me.polygons if len(p.vertices) == 4)
    return dict(verts=len(me.vertices), faces=len(me.polygons), tris=tris,
                quad_ratio=round(quads / max(len(me.polygons), 1), 3), uv_layers=len(me.uv_layers),
                materials=[m.name for m in me.materials if m])


def report(path, data):
    data = dict(data, written=time.strftime("%Y-%m-%d %H:%M:%S"), blender=bpy.app.version_string)
    pathlib.Path(path).write_text(json.dumps(data, indent=2))
    print("report", path)


def save(path):
    path = no_overwrite(path)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("saved", path)
    return path


def export_glb(path, objs=None, anim=False):
    path = no_overwrite(path)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs or []:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=bool(objs),
                              export_animations=anim, export_apply=False, export_yup=True)
    print("exported", path)
    return path


def studio_scene(target_height=1.9, size=900, samples=24, engine="CYCLES"):
    """three-point light and a neutral backdrop for check renders (Cycles on the CPU works headless)"""
    sc = bpy.context.scene
    sc.render.engine = engine
    if engine == "CYCLES":
        sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.resolution_x = size; sc.render.resolution_y = int(size * 4 / 3); sc.render.film_transparent = False
    w = bpy.data.worlds.new("W") if not sc.world else sc.world
    sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.2, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    def light(name, kind, loc, energy, color):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
        if kind == "AREA":
            d.size = 2.0
        o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
        o.rotation_euler = (Vector((0, 0, target_height * 0.55)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    light("key", "AREA", (2.5, -3.0, 3.0), 600, (1.0, 0.92, 0.82))
    light("fill", "AREA", (-3.0, -2.0, 1.6), 180, (0.8, 0.88, 1.0))
    light("rim", "AREA", (0.5, 3.5, 2.8), 450, (0.85, 0.9, 1.0))
    return sc


def camera_views(objs, out_prefix, angles=(0, 45, 90, 180), size=700, samples=24, lens=70, focus=None):
    """render the objects from each angle (0 = front, from -Y), returns png paths. focus=(lo, hi) to frame a part."""
    sc = studio_scene(size=size, samples=samples)
    lo, hi = focus if focus else bbox(objs)
    c = (lo + hi) / 2; r = max((hi - lo).length / 2, 0.05)
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = lens
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    dist = r / math.tan(cam_d.angle / 2) * 1.15
    paths = []
    for a in angles:
        t = math.radians(a)
        cam.location = c + Vector((math.sin(t) * dist, -math.cos(t) * dist, r * 0.15))
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = f"{out_prefix}_{a:03d}.png"; sc.render.filepath = p
        bpy.ops.render.render(write_still=True); paths.append(p)
    return paths


def contact_sheet(pngs, out_jpg, cols=4, label=None):
    """paste PNGs into one JPG (uses Blender's image API, no PIL needed)"""
    imgs = [bpy.data.images.load(p) for p in pngs]
    w, h = imgs[0].size
    rows = math.ceil(len(imgs) / cols)
    import numpy as np
    sheet = np.zeros((rows * h, cols * w, 4), dtype=np.float32); sheet[..., 3] = 1
    for i, im in enumerate(imgs):
        a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
        r, cidx = divmod(i, cols)
        y0 = (rows - 1 - r) * h
        sheet[y0:y0 + a.shape[0], cidx * w:cidx * w + a.shape[1]] = a[:h, :w]
    out = bpy.data.images.new("sheet", cols * w, rows * h)
    out.pixels = sheet.ravel()
    out.filepath_raw = str(out_jpg); out.file_format = "JPEG"; out.save()
    print("sheet", out_jpg)
    return out_jpg
