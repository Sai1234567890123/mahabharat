"""India pack kit library: shared helpers for the period Indian asset generators.

Runs in Blender 5.3 headless (`blender -b --factory-startup -P gen.py -- ...`) or with the
PyPI module (`pip install bpy==5.3.1`, then `python gen.py ...`).

Conventions (same as the rest of the repo): metres, Z up, the asset's base sits on Z=0,
front faces -Y, pivot at the base centre unless the generator says otherwise.
Materials are plain Principled BSDF values so they survive GLB export (base colour,
metallic, roughness); a small noise bump is added for the check renders only.

Typical generator:

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
    import ipk
    def build_kalash(v):          # v = variant dict
        ipk.reset()
        body = ipk.lathe("kalash", [(0, 0), (0.12, 0.01), ...], "brass")
        ...
        return ipk.finish("IPK_Kalash_A")   # joins every mesh into one object, applies transforms
    ipk.run_cli({"kalash": build_kalash}, variants={...})

`run_cli` writes <out>/glb/<name>.glb, <out>/previews/<name>.jpg (front | 3/4 | top) and
appends a row to <out>/kit_index.json (name, tris, size, glb, preview, notes).
"""
import json
import math
import os
import sys
import time

import bpy  # noqa: E402  (bpy first: the PyPI module registers bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector

# ------------------------------------------------------------------ materials
# name: (base colour linear-ish sRGB, roughness, metallic)
PALETTE = {
    "sandstone":    ((0.62, 0.42, 0.27), 0.85, 0.0),   # Kuru red-buff sandstone
    "sandstone_lt": ((0.78, 0.62, 0.45), 0.85, 0.0),
    "marble":       ((0.88, 0.84, 0.76), 0.30, 0.0),   # Hastinapur white marble
    "granite":      ((0.30, 0.29, 0.28), 0.70, 0.0),
    "laterite":     ((0.50, 0.24, 0.14), 0.90, 0.0),
    "plaster":      ((0.86, 0.80, 0.68), 0.90, 0.0),   # lime plaster
    "mud":          ((0.45, 0.32, 0.20), 0.95, 0.0),   # mud wall
    "thatch":       ((0.62, 0.50, 0.28), 0.95, 0.0),
    "bamboo":       ((0.64, 0.55, 0.32), 0.60, 0.0),
    "teak":         ((0.30, 0.16, 0.07), 0.60, 0.0),
    "teak_dark":    ((0.14, 0.07, 0.03), 0.55, 0.0),
    "sal_wood":     ((0.42, 0.28, 0.15), 0.70, 0.0),
    "lacquer_red":  ((0.45, 0.04, 0.03), 0.35, 0.0),
    "lacquer_blk":  ((0.03, 0.025, 0.02), 0.30, 0.0),  # black enamel #14110E
    "gold":         ((1.00, 0.62, 0.16), 0.30, 1.0),   # carved gold #D9A21B
    "brass":        ((0.86, 0.60, 0.22), 0.28, 1.0),
    "bronze":       ((0.55, 0.34, 0.16), 0.38, 1.0),
    "copper":       ((0.85, 0.42, 0.25), 0.30, 1.0),
    "silver":       ((0.85, 0.85, 0.86), 0.22, 1.0),
    "iron":         ((0.20, 0.20, 0.21), 0.55, 1.0),
    "terracotta":   ((0.62, 0.28, 0.14), 0.85, 0.0),
    "clay_black":   ((0.10, 0.08, 0.07), 0.70, 0.0),
    "leather":      ((0.35, 0.16, 0.07), 0.70, 0.0),
    "horn":         ((0.10, 0.07, 0.05), 0.40, 0.0),
    "ivory":        ((0.90, 0.85, 0.72), 0.40, 0.0),
    "shell":        ((0.95, 0.93, 0.88), 0.25, 0.0),   # conch
    "palm_leaf":    ((0.72, 0.60, 0.38), 0.75, 0.0),
    "silk_saffron": ((0.91, 0.55, 0.16), 0.55, 0.0),   # #E9982A
    "silk_green":   ((0.12, 0.35, 0.24), 0.55, 0.0),   # #1F5A3C
    "silk_red":     ((0.55, 0.06, 0.06), 0.55, 0.0),
    "silk_white":   ((0.92, 0.90, 0.85), 0.60, 0.0),
    "silk_blue":    ((0.10, 0.18, 0.45), 0.55, 0.0),
    "cotton":       ((0.85, 0.80, 0.70), 0.90, 0.0),
    "rope":         ((0.55, 0.42, 0.25), 0.95, 0.0),
    "malachite":    ((0.03, 0.26, 0.13), 0.15, 0.0),
    "lapis":        ((0.07, 0.12, 0.42), 0.25, 0.0),
    "ruby":         ((0.60, 0.02, 0.05), 0.10, 0.0),
    "ash":          ((0.35, 0.33, 0.31), 0.95, 0.0),
    "ember":        ((1.00, 0.35, 0.05), 0.80, 0.0),   # gets emission
    "ghee_flame":   ((1.00, 0.70, 0.25), 0.50, 0.0),   # gets emission
    "water":        ((0.05, 0.25, 0.28), 0.05, 0.0),
    "grass":        ((0.13, 0.25, 0.06), 0.90, 0.0),
    "foliage":      ((0.07, 0.20, 0.04), 0.60, 0.0),
    "ground":       ((0.42, 0.33, 0.22), 0.95, 0.0),
    "flower_mari":  ((0.95, 0.45, 0.02), 0.70, 0.0),   # marigold
}
EMISSIVE = {"ember": 6.0, "ghee_flame": 12.0}


def mat(name):
    """Get or make a palette material named M_<name>."""
    mname = "M_" + name
    m = bpy.data.materials.get(mname)
    if m:
        return m
    col, rough, metal = PALETTE[name]
    m = bpy.data.materials.new(mname)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if name in EMISSIVE:
        bsdf.inputs["Emission Color"].default_value = (*col, 1)
        bsdf.inputs["Emission Strength"].default_value = EMISSIVE[name]
    m.diffuse_color = (*col, 1)
    return m


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in (bpy.data.meshes, bpy.data.materials, bpy.data.objects, bpy.data.curves):
        for b in list(c):
            c.remove(b)


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def obj_from_bm(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(material) if isinstance(material, str) else material)
    ob = bpy.data.objects.new(name, me)
    return _link(ob)


def box(name, size, loc=(0, 0, 0), material="sandstone", rot=(0, 0, 0), bevel=0.0):
    """Axis box; size=(x,y,z) full extents; loc is the centre of the BOTTOM face."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, 0, size[2] / 2)), verts=bm.verts)
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel > 0:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return ob


def cyl(name, r, h, loc=(0, 0, 0), material="sandstone", segs=24, r2=None, rot=(0, 0, 0)):
    """Cylinder / cone frustum standing on loc (bottom centre). r2 = top radius."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=Vector((0, 0, h / 2)), verts=bm.verts)
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def sphere(name, r, loc=(0, 0, 0), material="brass", segs=24, rings=12, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.scale = scale
    return ob


def torus(name, R, r, loc=(0, 0, 0), material="gold", segs=32, rsegs=10, rot=(0, 0, 0)):
    bm = bmesh.new()
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for j in range(rsegs):
            b = 2 * math.pi * j / rsegs
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            bm.verts.new((x, y, z))
    bm.verts.ensure_lookup_table()
    for i in range(segs):
        for j in range(rsegs):
            a = i * rsegs + j
            b = ((i + 1) % segs) * rsegs + j
            c = ((i + 1) % segs) * rsegs + (j + 1) % rsegs
            d = i * rsegs + (j + 1) % rsegs
            bm.faces.new((bm.verts[a], bm.verts[b], bm.verts[c], bm.verts[d]))
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def lathe(name, profile, material="brass", segs=32, loc=(0, 0, 0), cap=True, rot=(0, 0, 0)):
    """Revolve a list of (radius, z) points around Z. Radius 0 at an end closes it."""
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = (rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i])
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    if cap:
        for ring in (rings[0], rings[-1]):
            try:
                bm.faces.new(ring)
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def extrude_profile(name, pts2d, depth, material="sandstone", loc=(0, 0, 0), rot=(0, 0, 0), axis="Y"):
    """Extrude a closed 2D outline (x, z) along Y (default) by depth, centred on 0."""
    bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in pts2d]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in pts2d]
    n = len(pts2d)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj_from_bm(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def tube(name, pts, r, material="rope", segs=8):
    """Sweep a circle along a 3D polyline (list of xyz)."""
    bm = bmesh.new()
    rings = []
    for k, p in enumerate(pts):
        p = Vector(p)
        a = Vector(pts[max(k - 1, 0)])
        b = Vector(pts[min(k + 1, len(pts) - 1)])
        t = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(up).normalized()
        v = t.cross(u).normalized()
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * i / segs) * u +
                                            math.sin(2 * math.pi * i / segs) * v)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, material)


def array_around(ob, count, radius=None, axis="Z"):
    """Duplicate ob count-1 times around the Z axis (rotating copies). Returns list."""
    out = [ob]
    for i in range(1, count):
        c = ob.copy()
        c.data = ob.data
        a = 2 * math.pi * i / count
        if radius is not None:
            c.location = (radius * math.cos(a), radius * math.sin(a), ob.location.z)
        c.rotation_euler = (ob.rotation_euler.x, ob.rotation_euler.y, ob.rotation_euler.z + a)
        _link(c)
        out.append(c)
    return out


def dup(ob, loc=None, rot=None, scale=None):
    c = ob.copy()
    c.data = ob.data
    if loc is not None:
        c.location = loc
    if rot is not None:
        c.rotation_euler = rot
    if scale is not None:
        c.scale = scale
    return _link(c)


def smooth(ob, angle=40):
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(angle))
    except Exception:
        pass
    return ob


def subsurf(ob, levels=1):
    md = ob.modifiers.new("sub", "SUBSURF")
    md.levels = levels
    md.render_levels = levels
    return ob


# ------------------------------------------------------------------ finishing
def finish(name, objects=None, keep_separate=False):
    """Apply modifiers, join meshes into one object named SM_<name> (or keep parts as children
    of an empty if keep_separate), origin at world 0. Returns the root object."""
    objs = objects or [o for o in bpy.context.scene.objects if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear()
            o.data = me
    for o in objs:
        if o.data.users > 1:
            o.data = o.data.copy()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if keep_separate:
        root = bpy.data.objects.new("SM_" + name, None)
        _link(root)
        for o in objs:
            o.parent = root
        return root
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = "SM_" + name
    ob.data.name = "SM_" + name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def tri_count(objs=None):
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    for o in objs or bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        me = o.evaluated_get(dg).to_mesh()
        n += sum(len(p.vertices) - 2 for p in me.polygons)
        o.evaluated_get(dg).to_mesh_clear()
    return n


def bounds(objs=None):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in objs or bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def export_glb(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True,
                              export_yup=True, export_animations=True, export_skins=True)
    return path


# ------------------------------------------------------------------ check renders
def _setup_render(res=360, samples=12):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = int(os.environ.get("IPK_THREADS", "2"))
    w = bpy.data.worlds.new("W") if not sc.world else sc.world
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)   # cool blue fill (#7F93B8-ish)
    bg.inputs["Strength"].default_value = 0.6
    if not bpy.data.objects.get("IPK_Sun"):
        sun = bpy.data.lights.new("IPK_Sun", "SUN")
        sun.energy = 4.0
        sun.color = (1.0, 0.82, 0.6)                              # warm gold key (#FFC27A)
        sun.angle = math.radians(3)
        so = bpy.data.objects.new("IPK_Sun", sun)
        so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
        _link(so)


def _camera(target, dist, elev_deg, azim_deg, ortho=None):
    cam = bpy.data.cameras.new("IPK_Cam")
    co = bpy.data.objects.new("IPK_Cam", cam)
    _link(co)
    e, a = math.radians(elev_deg), math.radians(azim_deg)
    d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    co.location = target + d * dist
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    else:
        cam.lens = 50
    cam.clip_end = dist * 10 + 100
    bpy.context.scene.camera = co
    return co


def render_views(path, res=360, samples=12, views=(("front", 8, 0), ("3q", 22, 35), ("top", 89.9, 0))):
    """Render front, three-quarter and top views and tile them into one JPG (needs Pillow)."""
    from PIL import Image
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    lo, hi = bounds(meshes)
    size = hi - lo
    target = (lo + hi) / 2
    span = max(size.x, size.y, size.z, 0.05)
    _setup_render(res, samples)
    # ground plane for contact shadow
    gp = None
    if not bpy.data.objects.get("IPK_Ground"):
        gp = box("IPK_Ground", (span * 60, span * 60, 0.001), (target.x, target.y, lo.z - 0.001), "ground")
    tiles = []
    tmp = path + ".tmp"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for label, elev, azim in views:
        co = _camera(target, span * 2.6, elev, azim, ortho=span * 1.25 if label == "top" else None)
        if label != "top":
            co.data.lens = 50
        bpy.context.scene.render.filepath = tmp + label + ".png"
        bpy.ops.render.render(write_still=True)
        tiles.append(Image.open(tmp + label + ".png").convert("RGB"))
        bpy.data.objects.remove(co)
    sheet = Image.new("RGB", (res * len(tiles), res))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * res, 0))
    sheet.save(path, quality=85)
    for label, _, _ in views:
        try:
            os.remove(tmp + label + ".png")
        except OSError:
            pass
    if gp:
        bpy.data.objects.remove(gp)
    return path


# ------------------------------------------------------------------ CLI driver
def record(out_dir, row):
    """Append/replace one row in <out_dir>/kit_index.json."""
    p = os.path.join(out_dir, "kit_index.json")
    rows = []
    if os.path.exists(p):
        rows = json.load(open(p))
    rows = [r for r in rows if r["name"] != row["name"]] + [row]
    rows.sort(key=lambda r: r["name"])
    json.dump(rows, open(p, "w"), indent=1)


def build_one(out_dir, name, fn, variant=None, notes="", render=True, res=360, samples=12):
    t0 = time.time()
    reset()
    fn(variant or {})
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    lo, hi = bounds(meshes)
    tris = tri_count(meshes)
    glb = export_glb(os.path.join(out_dir, "glb", name + ".glb"))
    prev = None
    if render:
        prev = render_views(os.path.join(out_dir, "previews", name + ".jpg"), res, samples)
    row = {"name": name, "tris": tris,
           "size_m": [round(hi.x - lo.x, 3), round(hi.y - lo.y, 3), round(hi.z - lo.z, 3)],
           "glb": os.path.relpath(glb, out_dir), "preview": prev and os.path.relpath(prev, out_dir),
           "materials": sorted({s.material.name for o in meshes for s in o.material_slots if s.material}),
           "notes": notes, "build_s": round(time.time() - t0, 1)}
    record(out_dir, row)
    print(f"[ipk] {name}: {tris} tris, {row['size_m']} m, {row['build_s']} s")
    return row


def argv():
    a = sys.argv
    return a[a.index("--") + 1:] if "--" in a else a[1:]


def run_cli(builders, default_out):
    """builders: {name: (fn, variant_dict, notes)}. CLI: [out_dir] [--only a,b] [--no-render]."""
    args = argv()
    out = default_out
    only = None
    render = "--no-render" not in args
    pos = [x for x in args if not x.startswith("--")]
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
        pos = [x for x in pos if x != args[args.index("--only") + 1]]
    if pos:
        out = pos[0]
    for name, (fn, var, notes) in builders.items():
        if only and name not in only:
            continue
        build_one(out, name, fn, var, notes, render=render)
