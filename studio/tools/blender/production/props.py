"""Stage 6a: hard-surface production pass for props and vehicles (bows, maces, weapons, chariots, static props).

  python3 -I props.py IN.(glb|blend) NAME --type bow|mace|chariot|weapon|static [--size M] [--out DIR]
          [--mode auto|keep|rebuild] [--tris N] [--tex PX] [--voxel M] [--pivot auto|keep|base|X,Y,Z] [--no-render]

  IN       a raw TRELLIS .glb (about 0.5-1M triangles, base colour + metal/rough textures) or a game .blend
           (e.g. world/kurukshetra/game_props/KRK_*/SM_KRK_*.blend: low-poly, UVs, BC/N/ORM textures, UCX_ hulls)
  NAME     asset id, e.g. karna_bow or KRK_Gandiva. Files use the lower-case name, objects the upper-case one.
  --type   bow: grip pivot, length along Z, string on +X (the archer's side, as bows.py and karna_rig.py), bow rig;
           mace / weapon: shaft along Z, head up, grip pivot, one grip bone;
           chariot: base pivot midway between the axles, front toward -Y, wheel / pole / yoke / flag rig;
           static: base pivot, no rig.
  --size   real-world size in metres: a bow's height, otherwise the longest side. GLB inputs default by type
           (bow 1.8, mace 1.3, weapon 1.0, chariot 7.8, static 1.0); .blend inputs keep their size.
  --mode   keep: the input is already a good low-poly with UVs and textures: weld, join triangles into quads, keep
           the texture set (DirectX normals turned to OpenGL). rebuild: weld, drop floaters, fill holes, voxel remesh,
           collapse decimate to --tris, dissolve planar triangles, join into quads, mark sharp edges, smart UVs,
           bake BC / N / ORM from the original (kept hidden as <NAME>_high). auto (default) picks keep when the
           input has UVs, image textures and fewer triangles than twice the type budget.

Rigs (armature <NAME>_rig, mesh <NAME>_mesh parented with an Armature modifier):
  bow      grip (root), limb_upper, limb_upper.001, limb_upper.002, limb_lower (.001, .002), nock, string_upper,
           string_lower. The old string is cut out and rebuilt as two straight tubes from the limb tips to the nock;
           string_upper / string_lower stretch to the nock (Stretch To), and every limb bone turns toward the archer
           in proportion to the nock's pull (Transformation constraints), so an animator only moves the nock along
           its own Y (toward the archer, limited to the draw length). Action prop_bow_draw shows a draw and release.
  chariot  root (moves the vehicle; local Y = forward), body, wheel.L / wheel.R (and wheel_front.L / .R on a
           four-wheeled car) driven by the root's travel so they roll, pole, yoke, flag.001 ... flag.004.
           Wheels come from the UCX_ hulls when the input has them, otherwise from disc-shaped loose parts.
           Action prop_chariot_roll: 4 m forward with the wheels turning and the flag flying.
  mace     grip (the whole mesh rides on it). weapon: the same.

Outputs (OUT = --out, default /mnt/project-files/production_assets/<name>/):
  OUT/<name>_prop.blend  OUT/<name>_prop.glb (with the test action)  OUT/textures/<name>_{BC,N,ORM}.png
  OUT/<name>_prop.json   (counts, mode and why, size, pivot, bones, textures, timings, warnings)
  OUT/checks/<name>_prop_*.png and <name>_prop_sheet.jpg (rest pose turntable + posed views)
Never writes over an existing file (adds _v2, _v3 ...).
"""
import argparse, json, math, os, pathlib, shutil, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

import common

T0 = time.time()
TYPES = ("bow", "mace", "chariot", "weapon", "static")
DEFAULT_SIZE = dict(bow=1.8, mace=1.3, weapon=1.0, chariot=7.8, static=1.0)
DEFAULT_TRIS = dict(bow=16000, mace=10000, weapon=8000, chariot=80000, static=20000)
DEFAULT_TEX = dict(bow=2048, mace=2048, weapon=2048, chariot=4096, static=2048)
WARN = []
TIMES = {}


def log(*a):
    print(f"[props {time.time() - T0:6.1f}s]", *a, flush=True)


def lap(key, t):
    TIMES[key] = round(time.time() - t, 1)


# ---- small mesh helpers -----------------------------------------------------------------------------------------------
def coords(me):
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def loose_parts(me):
    """label per vertex (0..k-1) for the connected parts of the mesh, numpy union-find over the edges"""
    n = len(me.vertices)
    e = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    lab = np.arange(n)
    while len(e):
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], m)
        np.minimum.at(new, e[:, 1], m)
        for _ in range(4):
            new = new[new]
        if (new == lab).all():
            break
        lab = new
    _, lab = np.unique(lab, return_inverse=True)
    return lab


def select_only(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def apply_modifier(o, md):
    select_only(o)
    bpy.ops.object.modifier_apply(modifier=md.name)


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def delete_verts(o, mask):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(mask)[0]], context="VERTS")
    bm.to_mesh(o.data); bm.free(); o.data.update()


def weld(o, dist):
    bm = bmesh.new(); bm.from_mesh(o.data)
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    n = n0 - len(bm.verts)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return n


def drop_floaters(o, size, min_share=0.002, min_extent=0.03):
    """delete loose parts with few vertices that are also small: TRELLIS crumbs and interior shells"""
    me = o.data
    lab = loose_parts(me)
    co = coords(me)
    k = lab.max() + 1
    cnt = np.bincount(lab, minlength=k)
    lo = np.full((k, 3), np.inf); hi = np.full((k, 3), -np.inf)
    np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
    ext = (hi - lo).max(1)
    bad = (cnt < max(min_share * len(co), 8)) & (ext < min_extent * size)
    kill = bad[lab]
    if kill.any():
        delete_verts(o, kill)
    return int(bad.sum()), int(kill.sum())


def fill_holes(o, sides=48):
    bm = bmesh.new(); bm.from_mesh(o.data)
    edges = [e for e in bm.edges if e.is_boundary]
    n0 = len(bm.faces)
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=sides)
    n = len(bm.faces) - n0
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return n


def join_quads(o, face=40, shape=40):
    bm = bmesh.new(); bm.from_mesh(o.data)
    tris = [f for f in bm.faces if len(f.verts) == 3]
    bmesh.ops.join_triangles(bm, faces=tris, cmp_seam=True, cmp_sharp=True, cmp_uvs=True, cmp_vcols=True,
                             cmp_materials=True, angle_face_threshold=math.radians(face),
                             angle_shape_threshold=math.radians(shape))
    bm.to_mesh(o.data); bm.free(); o.data.update()


# ---- materials and textures ----------------------------------------------------------------------------------------------
def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None


def upstream_image(sock, depth=0):
    """first image texture node feeding this socket (through any converter nodes)"""
    if not sock.is_linked or depth > 8:
        return None
    n = sock.links[0].from_node
    if n.type == "TEX_IMAGE":
        return n
    for i in n.inputs:
        r = upstream_image(i, depth + 1)
        if r:
            return r
    return None


def chain_has_invert(sock, depth=0):
    """True if a Math subtract / Invert sits between the normal texture and the Normal Map node (DirectX green)"""
    if not sock.is_linked or depth > 8:
        return False
    n = sock.links[0].from_node
    if n.type == "INVERT" or (n.type == "MATH" and n.operation == "SUBTRACT"):
        return True
    return any(chain_has_invert(i, depth + 1) for i in n.inputs)


def image_array(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def save_image(arr, path, colorspace):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(pathlib.Path(path).stem, w, h, alpha=False)
    im.colorspace_settings.name = colorspace
    im.pixels.foreach_set(np.ascontiguousarray(arr, np.float32).ravel())
    im.filepath_raw = str(path); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)
    return path


def write_image_file(img, path):
    """write an image as PNG: packed bytes straight to disk when they are a PNG, otherwise re-encode"""
    if img.packed_file and bytes(img.packed_file.data[:4]) == b"\x89PNG":
        pathlib.Path(path).write_bytes(bytes(img.packed_file.data))
    else:
        save_image(image_array(img), path, img.colorspace_settings.name)
    return path


def build_material(ident, tex):
    """standard PBR material from the texture set: BC sRGB, ORM linear (G rough, B metal), N OpenGL tangent"""
    m = bpy.data.materials.new(f"M_{ident}")
    m.use_nodes = True
    nt = m.node_tree
    b = principled(m)
    def img_node(path, cs, loc):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(path), check_existing=True)
        n.image.colorspace_settings.name = cs
        n.location = loc
        return n
    bc = img_node(tex["BC"], "sRGB", (-700, 300))
    nt.links.new(bc.outputs["Color"], b.inputs["Base Color"])
    orm = img_node(tex["ORM"], "Non-Color", (-700, 0))
    sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-400, 0)
    nt.links.new(orm.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    nn = img_node(tex["N"], "Non-Color", (-700, -300))
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-400, -300)
    nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def keep_textures(o, name, tdir):
    """the input's own BC / N / ORM images, written as textures/<name>_{BC,N,ORM}.png (N made OpenGL)"""
    m = next((m for m in o.data.materials if principled(m)), None)
    if not m:
        return None, "no Principled material"
    b = principled(m)
    bc = upstream_image(b.inputs["Base Color"])
    rough = upstream_image(b.inputs["Roughness"])
    nrm = upstream_image(b.inputs["Normal"])
    if not (bc and rough and nrm):
        return None, "missing one of BC / roughness / normal image"
    out = {}
    out["BC"] = write_image_file(bc.image, common.no_overwrite(tdir / f"{name}_BC.png"))
    metal = upstream_image(b.inputs["Metallic"])
    if metal and metal.image == rough.image:                         # already a packed ORM (or glTF metal-rough)
        out["ORM"] = write_image_file(rough.image, common.no_overwrite(tdir / f"{name}_ORM.png"))
    else:
        r = image_array(rough.image)
        orm = np.ones_like(r)
        orm[..., 1] = r[..., 0]
        orm[..., 2] = image_array(metal.image)[..., 0] if metal else b.inputs["Metallic"].default_value
        out["ORM"] = save_image(orm, common.no_overwrite(tdir / f"{name}_ORM.png"), "Non-Color")
    dx = chain_has_invert(b.inputs["Normal"])
    if dx:
        a = image_array(nrm.image)
        a[..., 1] = 1.0 - a[..., 1]
        out["N"] = save_image(a, common.no_overwrite(tdir / f"{name}_N.png"), "Non-Color")
    else:
        out["N"] = write_image_file(nrm.image, common.no_overwrite(tdir / f"{name}_N.png"))
    sizes = {k: list(v.image.size) for k, v in (("BC", bc), ("ORM", rough), ("N", nrm))}
    return out, f"kept the input texture set {sizes}" + (", normal map flipped DirectX to OpenGL" if dx else "")


def emission_swap(mats, input_name):
    """route the source of a Principled input into an Emission shader, for EMIT bakes; returns an undo list"""
    undo = []
    for m in mats:
        b = principled(m)
        if not b:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or \
            next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        old = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
        em = nt.nodes.new("ShaderNodeEmission")
        inp = b.inputs[input_name]
        if inp.is_linked:
            nt.links.new(inp.links[0].from_socket, em.inputs["Color"])
        else:
            v = inp.default_value
            em.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        undo.append((nt, out, old, em))
    return undo


def emission_restore(undo):
    for nt, out, old, em in undo:
        nt.nodes.remove(em)
        if old:
            nt.links.new(old, out.inputs["Surface"])


def bake_set(low, high, name, tdir, px, extrusion, ray):
    """bake BC, roughness, metal (emission trick) and tangent normal from high to low, AO on low; write the set"""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    bm_mat = bpy.data.materials.new("bake_target"); bm_mat.use_nodes = True
    low.data.materials.clear(); low.data.materials.append(bm_mat)
    tnode = bm_mat.node_tree.nodes.new("ShaderNodeTexImage")
    bm_mat.node_tree.nodes.active = tnode
    hmats = [m for m in high.data.materials if m]
    imgs = {}

    def target(key, cs):
        im = bpy.data.images.new(f"bake_{key}", px, px, alpha=False, float_buffer=False)
        im.colorspace_settings.name = cs
        tnode.image = im
        imgs[key] = im
        return im

    def run(kind, selected=True, samples=1):
        sc.cycles.samples = samples
        bpy.ops.object.select_all(action="DESELECT")
        if selected:
            high.hide_set(False); high.hide_render = False
            high.select_set(True)
        low.select_set(True); bpy.context.view_layer.objects.active = low
        kw = dict(type=kind, margin=8, use_clear=True, use_selected_to_active=selected)
        if selected:
            kw.update(cage_extrusion=extrusion, max_ray_distance=ray)
        bpy.ops.object.bake(**kw)

    for key, inp, cs in (("BC", "Base Color", "sRGB"), ("R", "Roughness", "Non-Color"), ("M", "Metallic", "Non-Color")):
        t = time.time()
        undo = emission_swap(hmats, inp)
        target(key, cs)
        run("EMIT")
        emission_restore(undo)
        lap(f"bake_{key}", t)
        log("baked", key)
    t = time.time(); target("N", "Non-Color"); run("NORMAL"); lap("bake_N", t); log("baked N")
    t = time.time(); target("AO", "Non-Color"); run("AO", selected=False, samples=16); lap("bake_AO", t); log("baked AO")
    high.hide_set(True); high.hide_render = True
    out = {}
    bc = image_array(imgs["BC"])
    bc[..., 3] = 1
    out["BC"] = common.no_overwrite(tdir / f"{name}_BC.png")
    imgs["BC"].filepath_raw = str(out["BC"]); imgs["BC"].file_format = "PNG"; imgs["BC"].save()
    orm = np.ones((px, px, 4), np.float32)
    orm[..., 0] = image_array(imgs["AO"])[..., 0]
    orm[..., 1] = image_array(imgs["R"])[..., 0]
    orm[..., 2] = image_array(imgs["M"])[..., 0]
    out["ORM"] = save_image(orm, common.no_overwrite(tdir / f"{name}_ORM.png"), "Non-Color")
    out["N"] = common.no_overwrite(tdir / f"{name}_N.png")
    imgs["N"].filepath_raw = str(out["N"]); imgs["N"].file_format = "PNG"; imgs["N"].save()
    for im in imgs.values():
        bpy.data.images.remove(im)
    bpy.data.materials.remove(bm_mat)
    return out


# ---- orientation, size and pivot ----------------------------------------------------------------------------------------
def transform_all(objs, M):
    for o in objs:
        o.data.transform(M)
        o.data.update()
    bpy.context.view_layer.update()


def long_axis_to_z(objs):
    lo, hi = common.bbox(objs)
    ext = hi - lo
    ax = int(np.argmax([ext.x, ext.y, ext.z]))
    if ax == 0:
        R = Matrix.Rotation(math.pi / 2, 4, "Y")
    elif ax == 1:
        R = Matrix.Rotation(-math.pi / 2, 4, "X")
    else:
        return None
    transform_all(objs, R)
    return "long axis turned to Z"


def find_string_part(o, H):
    """a thin, long loose part along Z (a modelled bow string) -> (vertex mask, part labels) or (None, labels)"""
    me = o.data
    lab = loose_parts(me)
    co = coords(me)
    k = lab.max() + 1
    lo = np.full((k, 3), np.inf); hi = np.full((k, 3), -np.inf)
    np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
    ext = hi - lo
    cand = np.nonzero((ext[:, 2] > 0.5 * H) & (np.minimum(ext[:, 0], ext[:, 1]) < 0.012 * H) &
                      (np.maximum(ext[:, 0], ext[:, 1]) < 0.12 * H))[0]
    if not len(cand):
        return None, lab, lo, hi
    best = cand[np.argmax(ext[cand, 2])]
    return lab == best, lab, lo, hi


def string_side_by_coverage(co, H):
    """for a fused (TRELLIS) bow: the side whose extreme vertices run along most of the bow's height is the string"""
    zb = np.clip(((co[:, 2] - co[:, 2].min()) / H * 50).astype(int), 0, 49)
    best = None
    for ax in (0, 1):
        for s in (1, -1):
            d = s * co[:, ax]
            near = d > d.max() - 0.012 * H
            cov = len(np.unique(zb[near]))
            if best is None or cov > best[0]:
                best = (cov, ax, s)
    return best


def turn_string_to_plus_x(objs, ax, s):
    """rotate about Z so the string side (axis ax, sign s) becomes +X"""
    ang = {(0, 1): 0.0, (1, 1): -math.pi / 2, (0, -1): math.pi, (1, -1): math.pi / 2}[(ax, s)]
    if ang:
        transform_all(objs, Matrix.Rotation(ang, 4, "Z"))
    return ang


def scale_to(objs, size, by_height):
    lo, hi = common.bbox(objs)
    ext = hi - lo
    cur = ext.z if by_height else max(ext)
    s = size / max(cur, 1e-9)
    if abs(s - 1) > 1e-4:
        transform_all(objs, Matrix.Scale(s, 4))
    return s


# ---- bow --------------------------------------------------------------------------------------------------------------
def cut_trellis_string(o, H):
    """slice method (as karna_rig.py): the string is a thin rod at the +X extreme; cut it where it stands clear of the
    limbs; returns (string x, string y, z top, z bottom) of the cut, the stubs at the tips stay on the limbs"""
    co = coords(o.data)
    mid = np.abs(co[:, 2] - (co[:, 2].max() + co[:, 2].min()) / 2) < 0.15 * H
    xm = co[mid, 0].max()
    rod = mid & (co[:, 0] > xm - 0.01 * H)
    sx = float(np.median(co[rod, 0])); sy = float(np.median(co[rod, 1]))
    band = co[:, 0] > sx - 0.008 * H
    gapband = (co[:, 0] > sx - 0.035 * H) & ~band
    z0, z1 = co[:, 2].min(), co[:, 2].max()
    nb = 120
    edges = np.linspace(z0, z1, nb + 1)
    zi = np.clip(((co[:, 2] - z0) / (z1 - z0) * nb).astype(int), 0, nb - 1)
    clear = np.bincount(zi[gapband], minlength=nb) == 0
    c = int(np.clip(((co[mid, 2].mean() - z0) / (z1 - z0) * nb), 0, nb - 1))
    if not clear[c]:
        return None
    a = c
    while a > 0 and clear[a - 1]:
        a -= 1
    b = c
    while b < nb - 1 and clear[b + 1]:
        b += 1
    a += 1; b -= 1                                                    # leave a short stub on each tip
    zlo, zhi = edges[a], edges[b + 1]
    cut = band & (co[:, 2] > zlo) & (co[:, 2] < zhi)
    delete_verts(o, cut)
    return sx, sy, float(zhi), float(zlo), int(cut.sum())


def tube(name, pts, radius, sides=8, uv_box=None, groups=None):
    """a tube object through the points; uv_box=(u0, v0, u1, v1) squeezes its UVs into that box"""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        rings.append([bm.verts.new(p + radius * (math.cos(2 * math.pi * k / sides) * a +
                                                 math.sin(2 * math.pi * k / sides) * b)) for k in range(sides)])
    u0, v0, u1, v1 = uv_box or (0, 0, 1, 1)
    for i in range(len(rings) - 1):
        for k in range(sides):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
            f.smooth = True
            for l, (kk, ii) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                l[uvl].uv = (u0 + (u1 - u0) * kk / sides, v0 + (v1 - v0) * ii / (len(rings) - 1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if groups:
        g = o.vertex_groups.new(name=groups)
        g.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    return o


def build_bow_strings(o, top, bottom, nock, H, uv_box):
    r = max(0.0016, 0.0014 * H)
    parts = []
    for nm, a in (("string_upper", top), ("string_lower", bottom)):
        pts = [a.lerp(nock, t) for t in np.linspace(0, 1, 13)]
        parts.append(tube(f"{o.name}_{nm}", pts, r, 8, uv_box, nm))
    if o.data.uv_layers:
        for p in parts:
            p.data.uv_layers[0].name = o.data.uv_layers[0].name
    if o.data.materials:
        for p in parts:
            p.data.materials.append(o.data.materials[0])
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return r


def rig_bow(o, ident, H, string_x, top, bottom, nock_pt):
    """grip, two 3-bone limbs, nock, two string bones; weights by distance to the limb bones, as karna_rig.py"""
    co = coords(o.data)
    groups = {g.name: g.index for g in o.vertex_groups}
    fixed = np.zeros(len(co), bool)
    for v in o.data.vertices:
        if any(g.group in (groups.get("string_upper"), groups.get("string_lower"), groups.get("nock")) for g in v.groups):
            fixed[v.index] = True
    body = ~fixed
    zt, zb = co[body, 2].max(), co[body, 2].min()

    def limb_xy(z):
        sl = body & (np.abs(co[:, 2] - z) < 0.01 * H) & (co[:, 0] < string_x - 0.012 * H)
        if sl.sum() < 3:
            sl = body & (np.abs(co[:, 2] - z) < 0.03 * H)
        return (float(np.median(co[sl, 0])), float(np.median(co[sl, 1]))) if sl.any() else (0.0, 0.0)

    F = [0.09, 0.40, 0.68, 0.94]
    arm = bpy.data.objects.new(f"{ident}_rig", bpy.data.armatures.new(f"{ident}_rig"))
    bpy.context.scene.collection.objects.link(arm)
    arm.show_in_front = True
    select_only(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    g = eb.new("grip"); g.head, g.tail = Vector((0, 0, 0)), Vector((0, 0, 0.08 * H))
    chains = {}
    for tag, ext in (("upper", zt), ("lower", zb)):
        parent, names = g, []
        for i in range(3):
            z0, z1 = F[i] * ext, F[i + 1] * ext
            nm = f"limb_{tag}" + ("" if i == 0 else f".{i:03d}")
            e = eb.new(nm)
            e.head, e.tail = Vector((*limb_xy(z0), z0)), Vector((*limb_xy(z1), z1))
            e.roll = 0.0
            e.parent, e.use_connect = parent, i > 0
            parent = e; names.append(nm)
        chains[tag] = names
    draw = 0.42 * H
    nk = eb.new("nock"); nk.head, nk.tail = nock_pt.copy(), nock_pt + Vector((0.06 * H, 0, 0)); nk.parent = g
    for tag, a in (("upper", top), ("lower", bottom)):
        e = eb.new(f"string_{tag}")
        e.head, e.tail = a.copy(), nock_pt.copy()
        ext = zt if tag == "upper" else zb
        idx = min(2, max(0, int(np.searchsorted(F, abs(a.z) / abs(ext))) - 1))
        e.parent = eb[chains[tag][idx]]
    bpy.ops.object.mode_set(mode="OBJECT")
    pb = arm.pose.bones
    lim = pb["nock"].constraints.new("LIMIT_LOCATION")
    for ax in "xyz":
        setattr(lim, f"use_min_{ax}", True); setattr(lim, f"use_max_{ax}", True)
    lim.max_y = draw; lim.owner_space = "LOCAL"; lim.use_transform_limit = True
    for tag in ("upper", "lower"):
        c = pb[f"string_{tag}"].constraints.new("STRETCH_TO")
        c.target = arm; c.subtarget = "nock"; c.volume = "NO_VOLUME"
        c.rest_length = arm.data.bones[f"string_{tag}"].length
    flex = 0.12                                                       # radians per limb bone at the full draw
    axes = {}
    for tag in ("upper", "lower"):
        for nm in chains[tag]:
            c = pb[nm].constraints.new("TRANSFORM")
            c.target = arm; c.subtarget = "nock"
            c.owner_space = "LOCAL"; c.target_space = "LOCAL"
            c.map_from = "LOCATION"; c.from_min_y = 0.0; c.from_max_y = draw
            c.map_to = "ROTATION"
            M = arm.data.bones[nm].matrix_local.to_3x3()            # turn about the bone axis nearest world Y
            ax = "x" if abs(M.col[0].y) >= abs(M.col[2].y) else "z"
            setattr(c, f"map_to_{ax}_from", "Y"); setattr(c, f"to_max_{ax}_rot", flex)
            axes[nm] = ax
    # the sign of each limb's turn: the tips must move toward +X (the archer) when the nock is pulled
    tip = {t: arm.data.bones[chains[t][-1]].tail_local.copy() for t in chains}
    pb["nock"].location = (0, draw, 0)
    bpy.context.view_layer.update()
    for t in chains:
        if (arm.matrix_world @ pb[chains[t][-1]].tail).x < tip[t].x:
            for nm in chains[t]:
                c = pb[nm].constraints[-1]
                setattr(c, f"to_max_{axes[nm]}_rot", -flex)
    bpy.context.view_layer.update()
    moved = {t: round((pb[chains[t][-1]].tail - tip[t]).x, 4) for t in chains}
    pb["nock"].location = (0, 0, 0)
    bpy.context.view_layer.update()
    # weights: the limb and grip bones by distance to the bone segments (power 4), the handle rigid on the grip
    defs = ["grip"] + chains["upper"] + chains["lower"]
    bh = np.array([list(arm.data.bones[n].head_local) for n in defs]); bt = np.array([list(arm.data.bones[n].tail_local) for n in defs])
    bh[0] = (0, 0, -0.04 * H); bt[0] = (0, 0, 0.04 * H)
    bs = bt - bh
    rel = co[:, None] - bh[None]
    tt = np.clip((rel * bs[None]).sum(2) / np.maximum((bs ** 2).sum(1), 1e-9)[None], 0, 1)
    d = np.linalg.norm(rel - tt[..., None] * bs[None], axis=2)
    w = 1 / (d + 0.01 * H) ** 4
    w[np.abs(co[:, 2]) < 0.04 * H] = 0; w[np.abs(co[:, 2]) < 0.04 * H, 0] = 1
    w = top4(w)
    for i, n in enumerate(defs):
        vg = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        idx = np.nonzero(body & (w[:, i] > 1e-3))[0]
        for wv in np.unique(np.round(w[idx, i], 3)):
            sel = idx[np.round(w[idx, i], 3) == wv]
            vg.add(sel.tolist(), float(wv), "REPLACE")
    # the string tips ride the limbs: string verts within 2 cm of a tip go to the limb bone the string bone hangs on
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    # test action: rest, full draw at frame 24, hold, release with a little overshoot
    act = bpy.data.actions.new("prop_bow_draw")
    arm.animation_data_create(); arm.animation_data.action = act
    for f, y in ((1, 0.0), (24, draw), (34, draw), (37, -0.02 * H), (40, 0.008 * H), (44, 0.0)):
        pb["nock"].location = (0, y, 0)
        pb["nock"].keyframe_insert("location", frame=f)
    pb["nock"].location = (0, 0, 0)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 44
    return arm, dict(bones=[b.name for b in arm.data.bones], draw_m=round(draw, 3), limb_flex_rad_per_bone=flex,
                     tip_move_at_full_draw_m=moved, action="prop_bow_draw 1-44")


def top4(w):
    w = np.array(w, np.float64)
    if w.shape[1] > 4:
        thr = -np.sort(-w, axis=1)[:, 3:4]
        w = np.where(w >= thr, w, 0)
    s = w.sum(1, keepdims=True)
    return w / np.maximum(s, 1e-12)


# ---- chariot ----------------------------------------------------------------------------------------------------------
def find_wheels(o, hulls):
    """wheel discs: (centre, radius, half-thickness). From UCX hulls (thin in X, round in YZ, touching the ground)
    or from disc-shaped loose parts. Concentric discs merge, the biggest radius wins."""
    discs = []
    def consider(lo, hi):
        ext = hi - lo
        if ext[0] < 0.3 * ext[1] and abs(ext[1] - ext[2]) < 0.12 * ext[2] and ext[2] > 0.3:
            c = (lo + hi) / 2
            r = ext[2] / 2
            if abs(c[2] - r) < 0.15 * r + 0.05:
                discs.append((c, r, max(ext[0] / 2, 0.03)))
    for h in hulls:
        co = coords(h.data); consider(co.min(0), co.max(0))
    if not discs:
        me = o.data; lab = loose_parts(me); co = coords(me); k = lab.max() + 1
        lo = np.full((k, 3), np.inf); hi = np.full((k, 3), -np.inf)
        np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
        for i in range(k):
            consider(lo[i], hi[i])
    wheels = []
    for c, r, t in sorted(discs, key=lambda d: -d[1]):
        if all(np.linalg.norm(c - w[0]) > 0.5 * w[1] for w in wheels):
            wheels.append((c, r, t))
    return wheels


def rig_chariot(o, ident, hulls, H):
    me = o.data
    co = coords(me)
    lab = loose_parts(me)
    k = lab.max() + 1
    lo = np.full((k, 3), np.inf); hi = np.full((k, 3), -np.inf)
    np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
    cen = (lo + hi) / 2; ext = hi - lo
    wheels = find_wheels(o, hulls)
    part_bone = np.array(["body"] * k, dtype=object)
    wheel_bones = []
    axles = sorted({round(float(w[0][1]), 2) for w in wheels}, key=lambda y: -max(w[1] for w in wheels if round(float(w[0][1]), 2) == y))
    for c, r, t in wheels:
        side = "L" if c[0] > 0 else "R"
        main = round(float(c[1]), 2) == axles[0]
        nm = f"wheel.{side}" if main else f"wheel_front.{side}"
        if any(w[0] == nm for w in wheel_bones):
            nm = nm + ".001"
        wheel_bones.append((nm, c, r, t))
        dyz = np.hypot(cen[:, 1] - c[1], cen[:, 2] - c[2])
        rad = np.maximum(np.maximum(np.abs(lo[:, 1] - c[1]), np.abs(hi[:, 1] - c[1])),
                         np.maximum(np.abs(lo[:, 2] - c[2]), np.abs(hi[:, 2] - c[2])))
        inside = (dyz < 0.1 * r) & (np.abs(cen[:, 0] - c[0]) < 0.4 * r) & (rad < 1.05 * r) & \
                 (np.maximum(np.abs(lo[:, 0] - c[0]), np.abs(hi[:, 0] - c[0])) < 0.45 * r)
        part_bone[inside] = nm
    # pole and yoke: parts ahead of the front-most wheel
    front = min((c[1] - r for _, c, r, _ in wheel_bones), default=co[:, 1].min() + 0.4 * np.ptp(co[:, 1]))
    pole_parts = (cen[:, 1] < front - 0.3) & (part_bone == "body")
    pole_min = lo[pole_parts, 1].min() if pole_parts.any() else None
    if pole_parts.any():
        yoke = pole_parts & (cen[:, 1] < pole_min + 0.4)
        part_bone[pole_parts] = "pole"; part_bone[yoke] = "yoke"
    # flag: the biggest thin, sheet-like part high up
    flag = None
    srt = np.sort(ext, axis=1)
    sheet = (srt[:, 0] < 0.2 * srt[:, 1]) & (srt[:, 1] > 0.4) & (cen[:, 2] > 0.55 * co[:, 2].max()) & (part_bone == "body")
    if sheet.any():
        cand = np.nonzero(sheet)[0]
        flag = cand[np.argmax(srt[cand, 1] * srt[cand, 2])]
    arm = bpy.data.objects.new(f"{ident}_rig", bpy.data.armatures.new(f"{ident}_rig"))
    bpy.context.scene.collection.objects.link(arm)
    arm.show_in_front = True
    select_only(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    root = eb.new("root"); root.head, root.tail = Vector((0, 0, 0)), Vector((0, -1.0, 0))
    zc = float(np.median(co[part_bone[lab] == "body", 2])) if (part_bone == "body").any() else H / 3
    body = eb.new("body"); body.head, body.tail = Vector((0, 0, zc)), Vector((0, 0, zc + 0.6)); body.parent = root
    for nm, c, r, t in wheel_bones:
        e = eb.new(nm)
        s = 1 if c[0] > 0 else -1
        e.head = Vector(c.tolist()); e.tail = e.head + Vector((s * max(0.25, 0.3 * r), 0, 0)); e.roll = 0
        e.parent = body
    if pole_parts.any():
        pv = co[np.isin(lab, np.nonzero(pole_parts & (part_bone == "pole"))[0])]
        yv = co[np.isin(lab, np.nonzero(part_bone == "yoke")[0])]
        ph = Vector((0, float(pv[:, 1].max()) if len(pv) else front, float(np.median(pv[:, 2])) if len(pv) else zc))
        yc = Vector((0, float(np.median(yv[:, 1])), float(np.median(yv[:, 2])))) if len(yv) else ph + Vector((0, -2, 0))
        pole = eb.new("pole"); pole.head, pole.tail = ph, Vector((0, yc.y, ph.z + (yc.z - ph.z) * 0.6)); pole.parent = body
        yk = eb.new("yoke"); yk.head, yk.tail = yc, yc + Vector((0, -0.3, 0)); yk.parent = pole
    flag_bones = []
    if flag is not None:
        fv = lab == flag
        fco = co[fv]
        ax = 1 if ext[flag, 1] >= ext[flag, 0] else 0
        centre = (co[:, ax].max() + co[:, ax].min()) / 2
        a0, a1 = fco[:, ax].min(), fco[:, ax].max()
        if abs(a1 - centre) < abs(a0 - centre):
            a0, a1 = a1, a0                                           # a0: the edge at the mast
        zf = float(np.median(fco[:, 2])); of = float(np.median(fco[:, 1 - ax]))
        N = 4
        for i in range(N):
            p0 = [0, 0, zf]; p1 = [0, 0, zf]
            p0[ax] = a0 + (a1 - a0) * i / N; p1[ax] = a0 + (a1 - a0) * (i + 1) / N
            p0[1 - ax] = p1[1 - ax] = of
            e = eb.new(f"flag.{i + 1:03d}"); e.head, e.tail = Vector(p0), Vector(p1); e.roll = 0
            e.parent = eb[flag_bones[-1]] if flag_bones else body; e.use_connect = i > 0
            flag_bones.append(e.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    # weights: rigid per part, the flag blends along its length
    vb = part_bone[lab]
    for nm in sorted(set(vb)):
        g = o.vertex_groups.new(name=nm)
        g.add(np.nonzero(vb == nm)[0].tolist(), 1.0, "REPLACE")
    if flag is not None:
        fv = np.nonzero(lab == flag)[0]
        s = (co[fv, ax] - a0) / (a1 - a0) * N                         # 0 at the mast, N at the tail
        o.vertex_groups["body"].remove(fv.tolist())
        W = np.zeros((len(fv), N + 1))
        W[:, 0] = np.clip(1 - s / 0.5, 0, 1)                          # the hem at the mast stays on the body
        for i in range(N):
            W[:, i + 1] = np.clip(1 - np.abs(s - (i + 0.5)), 0, 1)
        W[s > N - 0.5, N] = 1
        W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
        for j, nm in enumerate(["body"] + flag_bones):
            g = o.vertex_groups[nm] if nm in o.vertex_groups else o.vertex_groups.new(name=nm)
            for wv in np.unique(np.round(W[:, j], 3)):
                if wv > 1e-3:
                    g.add(fv[np.round(W[:, j], 3) == wv].tolist(), float(wv), "ADD")
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    pb = arm.pose.bones
    # wheels roll with the root's travel (root local Y = forward, toward -Y in the world)
    for nm, c, r, t in wheel_bones:
        p = pb[nm]; p.rotation_mode = "XYZ"
        fc = p.driver_add("rotation_euler", 1)
        dv = fc.driver; dv.type = "SCRIPTED"
        v = dv.variables.new(); v.name = "d"; v.type = "TRANSFORMS"
        v.targets[0].id = arm; v.targets[0].bone_target = "root"; v.targets[0].transform_type = "LOC_Y"
        v.targets[0].transform_space = "LOCAL_SPACE"
        sgn = 1 if c[0] > 0 else -1
        dv.expression = f"{sgn} * d / {r:.4f}"
    act = bpy.data.actions.new("prop_chariot_roll")
    arm.animation_data_create(); arm.animation_data.action = act
    for f in range(1, 49, 4):
        pb["root"].location = (0, 4.0 * (f - 1) / 47, 0); pb["root"].keyframe_insert("location", frame=f)
        for i, nm in enumerate(flag_bones):
            p = pb[nm]; p.rotation_mode = "XYZ"
            p.rotation_euler = (0, 0, 0.22 * (i + 1) / len(flag_bones) * math.sin(2 * math.pi * (f / 16.0 - i * 0.22)))
            p.keyframe_insert("rotation_euler", frame=f)
    pb["root"].location = (0, 4.0, 0); pb["root"].keyframe_insert("location", frame=48)
    if pole_parts.any():
        pb["pole"].rotation_mode = "XYZ"
        for f, a in ((1, 0.0), (24, 0.03), (48, 0.0)):
            pb["pole"].rotation_euler = (a, 0, 0); pb["pole"].keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 48
    counts = {nm: int((vb == nm).sum()) for nm in sorted(set(vb))}
    return arm, dict(bones=[b.name for b in arm.data.bones],
                     wheels=[dict(bone=n, centre=[round(float(x), 3) for x in c], radius=round(float(r), 3)) for n, c, r, t in wheel_bones],
                     flag_part_verts=int((lab == flag).sum()) if flag is not None else 0, verts_per_bone=counts,
                     action="prop_chariot_roll 1-48 (4 m forward, wheels driven by root travel, flag flying)")


def rig_grip(o, ident, H):
    arm = bpy.data.objects.new(f"{ident}_rig", bpy.data.armatures.new(f"{ident}_rig"))
    bpy.context.scene.collection.objects.link(arm)
    select_only(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    g = arm.data.edit_bones.new("grip"); g.head, g.tail = Vector((0, 0, 0)), Vector((0, 0, 0.2 * H))
    bpy.ops.object.mode_set(mode="OBJECT")
    vg = o.vertex_groups.new(name="grip"); vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    act = bpy.data.actions.new("prop_grip_swing")
    arm.animation_data_create(); arm.animation_data.action = act
    pb = arm.pose.bones["grip"]; pb.rotation_mode = "XYZ"
    for f, a in ((1, 0.0), (12, -1.2), (18, 0.9), (30, 0.0)):
        pb.rotation_euler = (a, 0, 0); pb.keyframe_insert("rotation_euler", frame=f)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 30
    return arm, dict(bones=["grip"], action="prop_grip_swing 1-30")


# ---- check renders ----------------------------------------------------------------------------------------------------
def render_views(objs, prefix, angles, size=440, samples=12, elev=0.22, zclip=None):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    if "chk_key" not in bpy.data.objects:
        w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.42, 0.42, 0.45, 1); bg.inputs[1].default_value = 0.7
        for nm, e, col, rot in (("chk_key", 3.5, (1, 0.9, 0.78), (50, 0, -35)), ("chk_rim", 2.5, (0.7, 0.8, 1), (60, 0, 160))):
            d = bpy.data.lights.new(nm, "SUN"); d.energy = e; d.color = col
            L = bpy.data.objects.new(nm, d); sc.collection.objects.link(L); L.rotation_euler = [math.radians(x) for x in rot]
        cam = bpy.data.objects.new("chk_cam", bpy.data.cameras.new("chk_cam")); sc.collection.objects.link(cam)
        cam.data.lens = 60
    cam = bpy.data.objects["chk_cam"]; sc.camera = cam
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        ev = o.evaluated_get(deps)
        m = ev.to_mesh()
        a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
        M = np.array(o.matrix_world)
        pts.append(a @ M[:3, :3].T + M[:3, 3])
        ev.to_mesh_clear()
    pts = np.vstack(pts)
    if zclip:
        pts = pts[(pts[:, 2] > zclip[0]) & (pts[:, 2] < zclip[1])]
    c = Vector(((pts.max(0) + pts.min(0)) / 2).tolist())
    paths = []
    for ang in angles:
        t = math.radians(ang)
        dirv = Vector((math.sin(t), -math.cos(t), elev)).normalized()
        # fit the bounding points in the view: distance from the projected extent
        fwd = -dirv; right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
        rel = pts - np.array(c)
        ext = max(np.abs(rel @ np.array(right)).max(), np.abs(rel @ np.array(up)).max())
        dist = ext / math.tan(cam.data.angle / 2) * 1.12 + np.abs(rel @ np.array(dirv)).max()
        cam.location = c + dirv * dist
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
        cam.data.clip_end = dist * 4
        p = f"{prefix}_{ang:03d}.png"
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths


# ---- main -------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input"); ap.add_argument("name")
    ap.add_argument("--type", required=True, choices=TYPES)
    ap.add_argument("--size", type=float); ap.add_argument("--out")
    ap.add_argument("--mode", default="auto", choices=("auto", "keep", "rebuild"))
    ap.add_argument("--tris", type=int); ap.add_argument("--tex", type=int); ap.add_argument("--voxel", type=float)
    ap.add_argument("--pivot", default="auto")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args(common.argv())
    bpy.context.preferences.filepaths.save_version = 0                # no .blend1 backups next to the outputs
    name, ident, kind = a.name.lower(), a.name.upper(), a.type
    out = pathlib.Path(a.out) if a.out else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    tdir = out / "textures"; tdir.mkdir(exist_ok=True)
    cdir = out / "checks"; cdir.mkdir(exist_ok=True)
    src = pathlib.Path(a.input).resolve()
    rep = dict(stage="prop", name=name, ident=ident, type=kind, input=str(src))

    t = time.time()
    meshes = common.load(src)
    hulls = [o for o in meshes if o.name.startswith("UCX_")]
    meshes = [o for o in meshes if not o.name.startswith("UCX_") and o.visible_get()]
    common.apply_all_transforms(meshes + hulls)
    for o in list(bpy.context.scene.objects):                        # cameras, lights, empties, old rigs: out
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    if len(meshes) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = max(meshes, key=lambda o: len(o.data.vertices))
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active if len(meshes) > 1 else meshes[0]
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o is not obj and o not in hulls:
            bpy.data.objects.remove(o)
    rep["source"] = common.stats(obj)
    lap("load", t)
    log("loaded", src.name, rep["source"])

    has_tex = any(n.type == "TEX_IMAGE" and n.image for m in obj.data.materials if m and m.node_tree for n in m.node_tree.nodes)
    budget = a.tris or DEFAULT_TRIS[kind]
    if a.mode == "auto":
        keep = bool(obj.data.uv_layers) and has_tex and rep["source"]["tris"] <= 2 * budget
        why = (f"input has UVs and textures and {rep['source']['tris']} triangles (budget {budget}): kept" if keep else
               f"input has {rep['source']['tris']} triangles, uv={bool(obj.data.uv_layers)}, textures={has_tex}: rebuilt")
    else:
        keep = a.mode == "keep"; why = f"--mode {a.mode}"
    rep["mode"] = "keep" if keep else "rebuild"; rep["mode_reason"] = why
    log("mode", rep["mode"], "-", why)

    # orientation and size
    t = time.time()
    work = [obj] + hulls
    notes = []
    if kind in ("bow", "mace", "weapon"):
        r = long_axis_to_z(work)
        if r:
            notes.append(r)
    lo, hi = common.bbox([obj]); H0 = (hi - lo).z
    size = a.size or (None if src.suffix == ".blend" else DEFAULT_SIZE[kind])
    if size:
        s = scale_to(work, size, by_height=kind in ("bow",))
        notes.append(f"scaled x{s:.4f} to {size} m")
    lo, hi = common.bbox([obj]); H = (hi - lo).z if kind == "bow" else max(hi - lo)
    string = None
    if kind == "bow":
        mask, _, _, _ = find_string_part(obj, H)
        if mask is not None:
            co = coords(obj.data)
            sc_ = co[mask].mean(0); bc_ = co[~mask].mean(0)
            dd = sc_ - bc_
            ax = 0 if abs(dd[0]) > abs(dd[1]) else 1
            sgn = 1 if dd[ax] > 0 else -1
            string = "part"
        else:
            cov, ax, sgn = string_side_by_coverage(coords(obj.data), H)
            string = "fused"
        ang = turn_string_to_plus_x(work, ax, sgn)
        if ang:
            notes.append(f"turned {math.degrees(ang):.0f} deg about Z: string on +X")
    if kind in ("mace", "weapon"):
        co = coords(obj.data); z0, z1 = co[:, 2].min(), co[:, 2].max(); L = z1 - z0
        def heft(sel):
            p = co[sel]; return len(p) * (np.ptp(p[:, 0]) + np.ptp(p[:, 1])) if len(p) else 0
        if heft(co[:, 2] < z0 + 0.25 * L) > heft(co[:, 2] > z1 - 0.25 * L):
            transform_all(work, Matrix.Rotation(math.pi, 4, "X")); notes.append("flipped: head up")
    rep["orientation"] = notes
    lap("orient", t)

    # high copy for baking (rebuild), before any cut
    high = None
    clean = {}
    if not keep:
        high = obj.copy(); high.data = obj.data.copy(); high.name = f"{ident}_high"
        bpy.context.scene.collection.objects.link(high)
        clean["welded"] = weld(obj, 2e-4 * H)                       # weld TRELLIS seam splits before finding parts
        clean["floater_parts"], clean["floater_verts"] = drop_floaters(obj, H)
        drop_floaters(high, H)

    # pivot
    co = coords(obj.data)
    lo_, hi_ = co.min(0), co.max(0)
    if a.pivot not in ("auto", "keep", "base"):
        piv = np.array([float(x) for x in a.pivot.split(",")])
    elif a.pivot == "keep" or (a.pivot == "auto" and keep and kind in ("mace", "weapon") and lo_[2] < -0.05 * H):
        piv = np.zeros(3)
    elif kind == "bow":
        zc = (lo_[2] + hi_[2]) / 2
        sl = (np.abs(co[:, 2] - zc) < 0.03 * H) & (co[:, 0] < hi_[0] - 0.03 * H)
        piv = np.array([np.median(co[sl, 0]) if sl.any() else 0, np.median(co[sl, 1]) if sl.any() else 0, zc])
    elif kind in ("mace", "weapon"):
        f = 0.2 if kind == "mace" else 0.12
        zg = lo_[2] + f * (hi_[2] - lo_[2])
        sl = np.abs(co[:, 2] - zg) < 0.03 * H
        piv = np.array([np.median(co[sl, 0]), np.median(co[sl, 1]), zg]) if sl.any() else np.array([0, 0, zg])
    elif kind == "chariot":
        wh = find_wheels(obj, hulls)
        yc = float(np.mean([w[0][1] for w in wh])) if wh else (lo_[1] + hi_[1]) / 2
        piv = np.array([(lo_[0] + hi_[0]) / 2, yc, lo_[2]])
    else:
        piv = np.array([(lo_[0] + hi_[0]) / 2, (lo_[1] + hi_[1]) / 2, lo_[2]])
    if np.abs(piv).max() > 1e-5:
        transform_all(work + ([high] if high else []), Matrix.Translation(Vector((-piv).tolist())))
    rep["pivot_moved_m"] = [round(float(x), 4) for x in piv]

    # bow string out
    bowinfo = None
    if kind == "bow":
        co = coords(obj.data)
        mask, lab, plo, phi = find_string_part(obj, H)
        uv_box = None
        if mask is not None:
            sp = co[mask]
            top = sp[sp[:, 2] > sp[:, 2].max() - 0.01 * H].mean(0); bot = sp[sp[:, 2] < sp[:, 2].min() + 0.01 * H].mean(0)
            sx = float(max(top[0], bot[0]))
            # a serving / nocking point: a small part near the middle of the string
            k = lab.max() + 1
            cen = (plo + phi) / 2; ext = (phi - plo).max(1)
            serv = (cen[:, 0] > sx - 0.02 * H) & (ext < 0.1 * H) & (np.abs(cen[:, 2]) < 0.06 * H)
            serv[lab[np.nonzero(mask)[0][0]]] = False
            if obj.data.uv_layers:                                  # the new string takes the old string's texels
                uvs = np.empty(len(obj.data.loops) * 2); obj.data.uv_layers[0].data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
                lv = np.empty(len(obj.data.loops), np.int64); obj.data.loops.foreach_get("vertex_index", lv)
                su = uvs[mask[lv]]
                u0, v0 = su.min(0); u1, v1 = su.max(0)
                if (u1 - u0) > (v1 - v0):
                    uv_box = (u0 + 0.1 * (u1 - u0), v0 + 0.25 * (v1 - v0), u1 - 0.1 * (u1 - u0), v1 - 0.25 * (v1 - v0))
                else:
                    uv_box = (u0 + 0.25 * (u1 - u0), v0 + 0.1 * (v1 - v0), u1 - 0.25 * (u1 - u0), v1 - 0.1 * (v1 - v0))
            sv = serv[lab]
            top = Vector(top.tolist()); bot = Vector(bot.tolist())
            nock = Vector((sx, (top.y + bot.y) / 2, 0.0))
            if sv.any():                                             # keep the serving: centre it on the new nock
                c = co[sv].mean(0)
                me = obj.data
                for i in np.nonzero(sv)[0]:
                    me.vertices[int(i)].co = Vector((co[i] - c).tolist()) + nock
                g = obj.vertex_groups.new(name="nock"); g.add(np.nonzero(sv)[0].tolist(), 1.0, "REPLACE")
            delete_verts(obj, mask)
            extra = 0
            if not keep:                                             # TRELLIS: string crumbs left beside the part
                c2 = coords(obj.data)
                rest = (c2[:, 0] > sx - 0.012 * H) & (c2[:, 2] < top.z - 0.03 * H) & (c2[:, 2] > bot.z + 0.03 * H)
                extra = int(rest.sum())
                if extra:
                    delete_verts(obj, rest)
            bowinfo = dict(string="modelled part replaced", string_verts=int(mask.sum()) + extra, serving_verts=int(sv.sum()))
        else:
            r = cut_trellis_string(obj, H)
            if not r:
                WARN.append("bow string not found: the rig has no string to draw")
                sx, top, bot = float(co[:, 0].max()), Vector((co[:, 0].max(), 0, 0.4 * H)), Vector((co[:, 0].max(), 0, -0.4 * H))
            else:
                sx, sy, zt, zb, ncut = r
                top, bot = Vector((sx, sy, zt)), Vector((sx, sy, zb))
                bowinfo = dict(string="fused rod cut", cut_verts=ncut, attach_z=[round(zt, 3), round(zb, 3)])
            nock = Vector((sx, top.y, 0.0))
        string_info = (sx, top, bot, nock, uv_box)

    # clean-up and retopology
    t = time.time()
    if keep:
        clean["welded"] = weld(obj, 1e-5)
        join_quads(obj)
    else:
        clean["holes_filled_faces"] = fill_holes(obj)
        vox = a.voxel or H / 480.0
        rm = obj.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = vox; rm.adaptivity = 0.0
        apply_modifier(obj, rm)
        clean["voxel_m"] = round(vox, 5); clean["voxel_faces"] = len(obj.data.polygons)
        log("voxel remesh", vox, "->", len(obj.data.polygons), "faces")
        tgt = budget - (800 if kind == "bow" else 0)
        cur = tri_count(obj)
        if cur > tgt:
            dm = obj.modifiers.new("dec", "DECIMATE"); dm.decimate_type = "COLLAPSE"; dm.ratio = tgt / cur
            dm.use_symmetry = False
            apply_modifier(obj, dm)
        bm = bmesh.new(); bm.from_mesh(obj.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
        bm.to_mesh(obj.data); bm.free()
        join_quads(obj, face=50, shape=70)
        obj.data.validate(clean_customdata=False)
        select_only(obj)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35), keep_sharp_edges=True)
        obj.data.materials.clear()
    rep["cleanup"] = clean
    lap("retopo", t)
    log("mesh", common.stats(obj))

    if kind == "bow":
        sx, top, bot, nock, uv_box = string_info
        rr = build_bow_strings(obj, top, bot, nock, H, uv_box if keep else None)
        bowinfo = dict(bowinfo or {}, string_radius_m=round(rr, 4), attach_top=[round(x, 3) for x in top],
                       attach_bottom=[round(x, 3) for x in bot], nock_rest=[round(x, 3) for x in nock])

    # UVs and textures
    t = time.time()
    obj.name = f"{ident}_mesh"; obj.data.name = f"{ident}_mesh"
    if keep:
        tex, tnote = keep_textures(obj, name, tdir)
        if not tex:
            WARN.append("keep mode but " + tnote)
        rep["textures_note"] = tnote
    else:
        select_only(obj)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
        bpy.ops.object.mode_set(mode="OBJECT")
        px = a.tex or DEFAULT_TEX[kind]
        vox = clean["voxel_m"]
        tex = bake_set(obj, high, name, tdir, px, extrusion=3 * vox, ray=10 * vox)
        rep["textures_note"] = f"baked {px} px from {high.name} (cage {3 * vox:.4f} m, ray {10 * vox:.4f} m)"
    lap("textures", t)
    if tex:
        obj.data.materials.clear()
        obj.data.materials.append(build_material(ident, tex))
        rep["textures"] = {k: str(v) for k, v in tex.items()}

    # rig
    t = time.time()
    arm, riginfo = None, {}
    if kind == "bow":
        arm, riginfo = rig_bow(obj, ident, H, string_info[0], string_info[1], string_info[2], string_info[3])
        riginfo.update(bowinfo or {})
    elif kind == "chariot":
        arm, riginfo = rig_chariot(obj, ident, hulls, H)
    elif kind in ("mace", "weapon"):
        arm, riginfo = rig_grip(obj, ident, H)
    rep["rig"] = riginfo
    lap("rig", t)
    for i, h in enumerate(hulls):                                     # keep collision hulls, hidden, for the game build
        h.name = f"UCX_{ident}_mesh_{i:02d}"; h.hide_render = True; h.display_type = "WIRE"
        h.parent = arm if arm else None

    # save, export, checks
    bpy.context.view_layer.update()
    lo, hi = common.bbox([obj])
    rep["mesh"] = common.stats(obj)
    rep["size_m"] = [round(x, 3) for x in (hi - lo)]
    rep["bbox_m"] = [[round(x, 3) for x in lo], [round(x, 3) for x in hi]]
    for k in ("BC", "N", "ORM"):
        if tex and k in tex:
            im = bpy.data.images.load(str(tex[k]), check_existing=True)
            rep.setdefault("texture_px", {})[k] = list(im.size)
    blend = common.save(out / f"{name}_prop.blend")
    for im in bpy.data.images:
        if im.filepath and not im.packed_file:
            try:
                im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
            except ValueError:
                pass
    bpy.ops.wm.save_mainfile(filepath=str(blend), compress=True)
    glb = common.export_glb(out / f"{name}_prop.glb", [obj] + ([arm] if arm else []), anim=bool(arm))
    rep["outputs"] = dict(blend=str(blend), glb=str(glb))

    if not a.no_render:
        t = time.time()
        if high:
            high.hide_render = True
        if arm:
            arm.hide_render = True
        bpy.context.scene.frame_set(1)
        shots = render_views([obj], str(cdir / f"{name}_prop_rest"), (0, 60, 120, 210))
        if kind == "bow":
            shots += render_views([obj], str(cdir / f"{name}_prop_grip"), (20,), zclip=(-0.2 * H, 0.2 * H))
            shots += render_views([obj], str(cdir / f"{name}_prop_tip"), (60,), zclip=(0.3 * H, 0.6 * H))
            bpy.context.scene.frame_set(28)
            shots += render_views([obj], str(cdir / f"{name}_prop_draw"), (90, 30))
        elif kind == "chariot":
            shots += render_views([obj], str(cdir / f"{name}_prop_wheel"), (80,), zclip=(-0.01, 0.45 * H))
            bpy.context.scene.frame_set(13)
            shots += render_views([obj], str(cdir / f"{name}_prop_roll"), (70, 300))
        elif kind in ("mace", "weapon"):
            z1 = common.bbox([obj])[1].z
            shots += render_views([obj], str(cdir / f"{name}_prop_head"), (20,), zclip=(z1 - 0.35 * H, z1 + 0.01))
            bpy.context.scene.frame_set(12)
            shots += render_views([obj], str(cdir / f"{name}_prop_swing"), (90, 30))
        bpy.context.scene.frame_set(1)
        sheet = common.contact_sheet(shots, cdir / f"{name}_prop_sheet.jpg", cols=3)
        rep["checks"] = [str(p) for p in shots] + [str(sheet)]
        lap("renders", t)
    rep["warnings"] = WARN
    rep["timings_s"] = dict(TIMES, total=round(time.time() - T0, 1))
    common.report(common.no_overwrite(out / f"{name}_prop.json"), rep)
    log("done", json.dumps(dict(mesh=rep["mesh"], size=rep["size_m"], rig=rep.get("rig", {}).get("bones"))))


if __name__ == "__main__":
    main()
