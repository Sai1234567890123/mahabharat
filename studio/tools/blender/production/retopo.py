#!/usr/bin/env python3
"""Stage 1 of the production pipeline: clean a raw TRELLIS mesh and build quad LODs (cloud Blender 5.3, `python3 -I`).

  python3 -I retopo.py IN.glb NAME [--height 1.9] [--kind character|head|prop] [--faces 40000] [--symmetry] [--out DIR]
                       [--min-island 0.012] [--smooth 6] [--qf-timeout 900] [--no-renders]

Input:  a raw TRELLIS .glb (about 1M triangles, UVs, 4K textures) or a .blend with one mesh.
Steps:
  1. Import, join the meshes, normalise (common.normalize: HEIGHT m tall, base centre at the origin; a character is
     1.9 m by default, a head 0.30 m, a prop keeps its size unless --height is given).
  2. Clean-up: drop the imported custom normals, weld the TRELLIS seam splits (merge by distance), remove floating
     islands smaller than MIN_ISLAND x height, fill holes, make the normals consistent.
  3. Optional --symmetry: the half (+X or -X) with less surface noise is kept and mirrored.
  4. Sculpt clean-up: a few Taubin smoothing passes, moved along the vertex normal only (so the TRELLIS UVs do not
     slide over the texture), masked so that forms (nose, lips, ornaments, folds) are kept and only fine noise goes.
     The result is kept as <NAME>_high (hidden, with its TRELLIS UVs and material) for baking in stage 2.
  5. Quad retopology: a watertight voxel remesh of the high mesh, then QuadriFlow (in a child process with a time
     limit) for each LOD: LOD0 FACES quads, LOD1 0.3 x FACES, LOD2 0.1 x FACES. If QuadriFlow fails or runs out of
     time, the fallback is a voxel remesh sized to the target face count (all quads, grid-like flow).
     LOD0 of a character or head gets its face quads split once (about 2x edge density on the face).
  6. Each LOD is relaxed (tangential smoothing) and projected back onto <NAME>_high so the silhouettes match.
Outputs, in DIR (default /mnt/project-files/production_assets/<name>/):
  <name>_retopo.blend   <NAME>_body (LOD0, quads), <NAME>_body_LOD1, <NAME>_body_LOD2, <NAME>_high (hidden).
                        A prop uses <NAME>_mesh instead of <NAME>_body.
  <name>_retopo.json    counts, quad ratio, poles, non-manifold edges, LOD0-to-high distances, timings, warnings
  checks/<name>_retopo_wire.jpg        LOD0 wireframe front and side; for characters also the textured high head
                                       and LOD0 head close-ups (front, side)
  checks/<name>_retopo_high_vs_lod0.jpg  textured high mesh next to LOD0 (front and side)
  checks/<name>_retopo_lods.jpg        LOD0, LOD1, LOD2 wireframes
  STAGE1_DONE           marker with the path of the newest blend, for the texture stage
Files are never overwritten (common.save adds _v2, _v3 ...).
"""
import argparse, json, math, os, pathlib, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import common

T0 = time.time()
LOG = []


def log(*a):
    s = f"[{time.time() - T0:7.1f}s] " + " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


# ----------------------------------------------------------------------------------------------------------- mesh io
def mesh_arrays(me):
    n = len(me.vertices)
    co = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", co)
    tot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", tot)
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops)
    return co.reshape(-1, 3), tot, loops


def mesh_from_arrays(name, co, tot, loops):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(co)); me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", np.asarray(loops, np.int32))
    start = np.zeros(len(tot), np.int32); start[1:] = np.cumsum(tot)[:-1]
    me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", start)
    me.update(calc_edges=True); me.validate(clean_customdata=False)
    return me


def edge_array(me):
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def vertex_normals(me):
    n = np.empty(len(me.vertices) * 3, np.float64); me.vertices.foreach_get("normal", n)
    return n.reshape(-1, 3)


def components(nv, edges):
    """connected-component label per vertex (union-find with hooking and pointer jumping, numpy only)"""
    lab = np.arange(nv)
    while True:
        a, b = lab[edges[:, 0]], lab[edges[:, 1]]
        m = a != b
        if not m.any():
            break
        hi, lo = np.maximum(a[m], b[m]), np.minimum(a[m], b[m])
        np.minimum.at(lab, hi, lo)
        while True:
            nxt = lab[lab]
            if (nxt == lab).all():
                break
            lab = nxt
    return lab


def neighbour_mean(co, edges, w=None):
    """mean of the neighbours of each vertex (uniform weights)"""
    n = len(co)
    s = np.zeros_like(co); c = np.zeros(n)
    for k in range(3):
        s[:, k] = np.bincount(edges[:, 0], co[edges[:, 1], k], n) + np.bincount(edges[:, 1], co[edges[:, 0], k], n)
    c = np.bincount(edges[:, 0], minlength=n) + np.bincount(edges[:, 1], minlength=n)
    return s / np.maximum(c, 1)[:, None], c


def boundary_vertex_mask(me):
    """vertices on open edges (edges used by one face)"""
    ek = np.empty(len(me.loops), np.int32); me.loops.foreach_get("edge_index", ek)
    use = np.bincount(ek, minlength=len(me.edges))
    e = edge_array(me)
    m = np.zeros(len(me.vertices), bool); m[e[use == 1].ravel()] = True
    return m


# ------------------------------------------------------------------------------------------------------- clean-up
def cleanup(obj, H, min_island, rep):
    me = obj.data
    if me.has_custom_normals:
        for a in [a for a in me.attributes if a.name == "custom_normal"]:
            me.attributes.remove(a)
    v0, f0 = len(me.vertices), len(me.polygons)
    bm = bmesh.new(); bm.from_mesh(me)
    nb0 = sum(1 for e in bm.edges if e.is_boundary)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5 * H)
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    nb1 = sum(1 for e in bm.edges if e.is_boundary)
    log(f"weld: {v0} -> {len(bm.verts)} verts, open edges {nb0} -> {nb1}")
    bm.to_mesh(me); bm.free(); me.update()

    # floating islands
    co, _, _ = mesh_arrays(me); e = edge_array(me)
    lab = components(len(co), e)
    roots, inv = np.unique(lab, return_inverse=True)
    lo = np.full((len(roots), 3), np.inf); hi = np.full((len(roots), 3), -np.inf)
    for k in range(3):
        np.minimum.at(lo[:, k], inv, co[:, k]); np.maximum.at(hi[:, k], inv, co[:, k])
    diag = np.linalg.norm(hi - lo, axis=1)
    cnt = np.bincount(inv)
    drop = diag < min_island * H
    kill = drop[inv]
    log(f"islands: {len(roots)}, dropping {int(drop.sum())} ({int(cnt[drop].sum())} verts), "
        f"kept sizes (m): {sorted(np.round(diag[~drop], 3).tolist(), reverse=True)[:8]}")
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(kill)[0]], context="VERTS")
    # loose edges / verts and degenerate faces
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6 * H, edges=bm.edges[:])
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    # holes
    bnd = [e for e in bm.edges if e.is_boundary]
    res = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    newf = res["faces"]
    if newf:
        bmesh.ops.triangulate(bm, faces=newf)
    nb2 = sum(1 for e in bm.edges if e.is_boundary)
    nm = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.update()
    log(f"holes filled: {len(newf)}, open edges left {nb2}, non-manifold edges {nm}")
    rep.update(cleanup=dict(verts_in=v0, faces_in=f0, open_edges_in=nb0, open_edges_after_weld=nb1,
                            islands=int(len(roots)), islands_dropped=int(drop.sum()),
                            verts_dropped=int(cnt[drop].sum()), holes_filled=len(newf), open_edges_left=nb2,
                            nonmanifold_edges=nm, verts_out=len(me.vertices), faces_out=len(me.polygons)))


def noise_per_half(obj):
    """mean |normal Laplacian| / mean edge length for x<0 and x>0: the half with less TRELLIS noise is mirrored"""
    me = obj.data
    co, _, _ = mesh_arrays(me); e = edge_array(me); n = vertex_normals(me)
    m, _ = neighbour_mean(co, e)
    el = np.linalg.norm(co[e[:, 0]] - co[e[:, 1]], axis=1).mean()
    d = np.abs(((m - co) * n).sum(1)) / el
    return float(d[co[:, 0] < -0.01].mean()), float(d[co[:, 0] > 0.01].mean())


def symmetrize(obj, H, rep):
    neg, pos = noise_per_half(obj)
    keep = "-X" if neg <= pos else "+X"
    log(f"symmetry: noise -X {neg:.4f}  +X {pos:.4f}, keeping {keep}")
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1, 0, 0),
                           clear_inner=(keep == "+X"), clear_outer=(keep == "-X"))
    bm.to_mesh(me); bm.free(); me.update()
    mod = obj.modifiers.new("mirror", "MIRROR"); mod.use_axis[0] = True; mod.use_mirror_merge = True
    mod.merge_threshold = 2e-4 * H; mod.use_clip = True
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    rep["symmetry"] = dict(noise_neg_x=round(neg, 5), noise_pos_x=round(pos, 5), kept=keep)


def sculpt_cleanup(obj, H, iters, rep):
    """Taubin smoothing along the normal, masked so forms stay and only fine noise is removed"""
    if iters <= 0:
        return
    me = obj.data
    co, _, _ = mesh_arrays(me); e = edge_array(me)
    fixed = boundary_vertex_mask(me)
    el = float(np.linalg.norm(co[e[:, 0]] - co[e[:, 1]], axis=1).mean())
    # form detector: how far each vertex sits from a strongly smoothed copy (big = nose, lips, ornament, fold)
    sm = co.copy()
    for _ in range(12):
        m, _ = neighbour_mean(sm, e); sm += 0.6 * (m - sm)
    me.update(); n = vertex_normals(me)
    form = np.abs(((co - sm) * n).sum(1))
    # noise scale: the per-vertex normal Laplacian of the raw mesh
    m, _ = neighbour_mean(co, e)
    noise = np.abs(((m - co) * n).sum(1))
    t_lo, t_hi = np.percentile(form, 60), np.percentile(form, 92)
    w = np.clip(1.0 - (form - t_lo) / max(t_hi - t_lo, 1e-9), 0.15, 1.0)    # forms keep 85 %, flat noise is smoothed
    w[fixed] = 0.0
    p = co.copy()
    for it in range(iters):
        for lam in (0.55, -0.58):
            m, _ = neighbour_mean(p, e)
            d = m - p
            nrm = (d * n).sum(1, keepdims=True) * n                      # along the normal only: UVs keep their place
            p += lam * w[:, None] * nrm
    moved = np.linalg.norm(p - co, axis=1)
    me.vertices.foreach_set("co", p.astype(np.float32).ravel()); me.update()
    log(f"sculpt clean-up: {iters} Taubin passes, mean edge {el * 1000:.2f} mm, noise before {noise.mean() * 1000:.3f} mm,"
        f" moved mean {moved.mean() * 1000:.3f} mm, max {moved.max() * 1000:.2f} mm")
    m, _ = neighbour_mean(p, e)
    after = np.abs(((m - p) * n).sum(1))
    rep["sculpt"] = dict(passes=iters, mean_edge_mm=round(el * 1000, 3), noise_before_mm=round(float(noise.mean()) * 1000, 4),
                         noise_after_mm=round(float(after.mean()) * 1000, 4),
                         moved_mean_mm=round(float(moved.mean()) * 1000, 4), moved_max_mm=round(float(moved.max()) * 1000, 3))


# ---------------------------------------------------------------------------------------------------------- remesh
def voxel_copy(src, voxel, name):
    me = bpy.data.meshes.new(name)
    co, tot, loops = mesh_arrays(src.data)
    me = mesh_from_arrays(name, co, tot, loops)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.remesh_voxel_size = voxel; me.remesh_voxel_adaptivity = 0.0
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.voxel_remesh()
    return o


def keep_main_shells(o, frac=0.01):
    """drop voxel shells with less than FRAC of the faces (inner cavities, specks)"""
    me = o.data
    co, tot, loops = mesh_arrays(me)
    lab = components(len(co), edge_array(me))
    roots, inv = np.unique(lab, return_inverse=True)
    cnt = np.bincount(inv)
    drop = cnt < frac * len(co)
    if drop.any():
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(drop[inv])[0]], context="VERTS")
        bm.to_mesh(me); bm.free(); me.update()
    return int(len(roots)), int(drop.sum())


def voxel_for_faces(src, target, H, name):
    """voxel remesh whose quad count is close to TARGET (the size scales with sqrt of the area)"""
    area = sum(p.area for p in src.data.polygons)
    voxel = math.sqrt(area / target) * 0.9
    o = None
    for _ in range(4):
        if o:
            bpy.data.objects.remove(o)
        o = voxel_copy(src, voxel, name)
        keep_main_shells(o)
        f = len(o.data.polygons)
        if abs(f - target) < 0.12 * target:
            break
        voxel *= math.sqrt(f / target)
    return o, voxel


def quadriflow(base, target, sym, timeout, seed=0):
    """run QuadriFlow in a child process (it cannot be stopped in-process); returns arrays or None"""
    co, tot, loops = mesh_arrays(base.data)
    d = pathlib.Path(tempfile.mkdtemp(prefix="qf_", dir="/tmp/prod/stage1" if os.path.isdir("/tmp/prod/stage1") else None))
    fi, fo = d / "in.npz", d / "out.npz"
    np.savez(fi, co=co, tot=tot, loops=loops)
    cmd = ["nice", "-n", "10", sys.executable, "-I", str(pathlib.Path(__file__).resolve()), "--qf-worker",
           str(fi), str(fo), str(target), str(int(sym)), str(seed)]
    t = time.time()
    try:
        r = subprocess.run(cmd, timeout=timeout, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
        ok = r.returncode == 0 and fo.exists()
    except subprocess.TimeoutExpired:
        ok, tail = False, [f"timeout after {timeout}s"]
    dt = time.time() - t
    if not ok:
        log(f"QuadriFlow {target} failed ({dt:.0f}s): {tail}")
        return None, dt
    z = np.load(fo)
    out = (z["co"], z["tot"], z["loops"])
    for f in (fi, fo):
        f.unlink(missing_ok=True)
    try:
        d.rmdir()
    except OSError:
        pass
    return out, dt


def qf_worker(fi, fo, target, sym, seed):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    z = np.load(fi)
    # Blender's QuadriFlow check refuses edges shorter than 1e-4 in every axis; voxel remeshes in metres have
    # some, so work at a scale where the asset is about 100 units big and weld what is still shorter.
    co = z["co"]; c0 = (co.max(0) + co.min(0)) / 2; k = 100.0 / max(float((co.max(0) - co.min(0)).max()), 1e-9)
    me = mesh_from_arrays("qf", (co - c0) * k, z["tot"], z["loops"])
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
    bm.to_mesh(me); bm.free(); me.update()
    o = bpy.data.objects.new("qf", me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    me.use_mirror_x = bool(sym)
    r = bpy.ops.object.quadriflow_remesh(target_faces=int(target), mode="FACES", use_mesh_symmetry=bool(sym),
                                         use_preserve_sharp=False, use_preserve_boundary=False,
                                         preserve_attributes=False, smooth_normals=False, seed=int(seed))
    me = o.data
    print("quadriflow", r, len(me.vertices), len(me.polygons))
    if "FINISHED" not in r or len(me.polygons) < 0.3 * target:
        sys.exit(2)
    co, tot, loops = mesh_arrays(me)
    np.savez(fo, co=co / k + c0, tot=tot, loops=loops)


# --------------------------------------------------------------------------------------------------- fit and check
def relax_and_project(o, bvh, H, iters=3):
    """even out the quads (tangential smoothing), then project every vertex onto the high mesh along its normal"""
    me = o.data
    e = edge_array(me)
    fixed = boundary_vertex_mask(me)
    limit = 0.012 * H
    for it in range(iters + 1):
        co, _, _ = mesh_arrays(me)
        n = vertex_normals(me)
        if it < iters:
            m, _ = neighbour_mean(co, e)
            d = m - co
            d -= (d * n).sum(1, keepdims=True) * n
            d[fixed] = 0
            co = co + 0.5 * d
        out = co.copy()
        for i in range(len(co)):
            p = Vector(co[i]); nv = Vector(n[i])
            best = None
            for s in (1.0, -1.0):
                hit = bvh.ray_cast(p, nv * s, limit)
                if hit[0] is not None and (best is None or hit[3] < best[1]):
                    best = (hit[0], hit[3])
            if best is None:
                q = bvh.find_nearest(p, limit)
                if q[0] is not None:
                    best = (q[0], q[3])
            if best is not None:
                out[i] = best[0]
        me.vertices.foreach_set("co", out.astype(np.float32).ravel()); me.update()


def head_band(co, H):
    """(z_low, z_high) of a character's head without its crown: going up from the chest, the neck is the first slice
    near the centre line that is narrower than the slices around it and under 0.13 x height wide (hair and crowns make later minima); a head is
    about 0.15 x height from there"""
    c = co[np.abs(co[:, 0]) < 0.12 * H]
    zs = np.arange(0.74, 0.93, 0.005) * H
    w = []
    for z in zs:
        sl = c[np.abs(c[:, 2] - z) < 0.004 * H][:, 0]
        w.append(float(sl.max() - sl.min()) if len(sl) >= 8 else np.inf)
    w = np.array(w); zn = None
    for k in range(1, len(w) - 4):
        if np.isfinite(w[k]) and w[k] <= w[k - 1] and w[k] < w[k + 4] and w[k] < 0.13 * H:
            zn = zs[k]; break
    if zn is None:
        zn = zs[int(np.argmin(w))] if np.isfinite(w).any() else 0.83 * H
    return zn - 0.01 * H, zn + 0.15 * H


def densify_face(o, H, kind):
    """split the quads of the face once (4 quads each), so the face has about twice the edge density of the body.
    Character: the head band above the neck (see head_band), front half. Head asset: the front half of the face."""
    me = o.data
    co, tot, loops = mesh_arrays(me)
    if kind == "character":
        z0, z1 = head_band(co, H)
        hm = (co[:, 2] > z0) & (co[:, 2] < z1) & (np.abs(co[:, 0]) < 0.09 * H)
    else:
        hm = co[:, 2] > 0.25 * H
    if hm.sum() < 50:
        return 0
    yc = (co[hm, 1].min() + co[hm, 1].max()) / 2
    hm &= co[:, 1] < yc + 0.01 * H
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    faces = [f for f in bm.faces if all(hm[v.index] for v in f.verts)]
    if not faces:
        bm.free(); return 0
    edges = list({e for f in faces for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, quad_corner_type="INNER_VERT")
    ng = [f for f in bm.faces if len(f.verts) > 4]                        # the ring around the region
    if ng:
        tri = bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")["faces"]
        bmesh.ops.join_triangles(bm, faces=tri, angle_face_threshold=math.pi, angle_shape_threshold=math.pi)
    bm.to_mesh(me); bm.free(); me.update()
    return len(faces)


def tidy_lod(o):
    """QuadriFlow sometimes leaves a few small holes and specks: drop the specks, close the holes with quads"""
    shells, dropped = keep_main_shells(o, frac=0.02)
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    bnd = [e for e in bm.edges if e.is_boundary]
    filled = 0
    if bnd:
        res = bmesh.ops.holes_fill(bm, edges=bnd, sides=64)
        nf = res["faces"]; filled = len(nf)
        if nf:
            tri = bmesh.ops.triangulate(bm, faces=nf)["faces"]
            bmesh.ops.join_triangles(bm, faces=tri, angle_face_threshold=math.pi, angle_shape_threshold=math.pi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.update()
    return dict(shells_dropped=dropped, holes_filled=filled)


def topology(o):
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    nq = sum(1 for f in bm.faces if len(f.verts) == 4)
    ntri = sum(1 for f in bm.faces if len(f.verts) == 3)
    ngon = sum(1 for f in bm.faces if len(f.verts) > 4)
    val = np.array([len(v.link_edges) for v in bm.verts if not v.is_boundary])
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    bnd = sum(1 for e in bm.edges if e.is_boundary)
    shells = len(np.unique(components(len(bm.verts), edge_array(me))))
    bm.free()
    return dict(verts=len(me.vertices), faces=len(me.polygons), quads=nq, tris=ntri, ngons=ngon,
                quad_ratio=round(nq / max(len(me.polygons), 1), 4),
                poles_3=int((val == 3).sum()), poles_5=int((val == 5).sum()), poles_6plus=int((val >= 6).sum()),
                pole_ratio=round(float((val != 4).sum()) / max(len(val), 1), 4),
                nonmanifold_edges=nonman, open_edges=bnd, shells=shells)


def distances(o, bvh_high, high, H, samples=60000):
    """one-sided distances both ways: LOD vertices to the high surface, and high vertices to the LOD surface (mm)"""
    cen = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get("center", cen)
    a = np.array([(bvh_high.find_nearest(Vector(p))[3] or 0.0) for p in cen.reshape(-1, 3)])  # face centres to high
    bvh_lod = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    hc, _, _ = mesh_arrays(high.data)
    idx = np.random.default_rng(1).choice(len(hc), min(samples, len(hc)), replace=False)
    b = np.array([(bvh_lod.find_nearest(Vector(hc[i]))[3] or 0.0) for i in idx])
    mm = lambda x: round(float(x) * 1000, 2)
    return dict(lod_to_high_mean_mm=mm(a.mean()), lod_to_high_p95_mm=mm(np.percentile(a, 95)), lod_to_high_max_mm=mm(a.max()),
                high_to_lod_mean_mm=mm(b.mean()), high_to_lod_p95_mm=mm(np.percentile(b, 95)),
                high_to_lod_p99_mm=mm(np.percentile(b, 99)), hausdorff_mm=mm(max(a.max(), b.max())),
                hausdorff_rel_height=round(float(max(a.max(), b.max())) / H, 4))


# --------------------------------------------------------------------------------------------------------- renders
def flat_material(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m


def wire_overlay(o, thickness, mat):
    """a copy of O made of thin tubes along its real edges (Cycles' wireframe node would show triangles)"""
    w = bpy.data.objects.new(o.name + "_wire", o.data.copy()); bpy.context.scene.collection.objects.link(w)
    push = w.modifiers.new("push", "DISPLACE"); push.strength = thickness * 1.2; push.mid_level = 0.0
    mod = w.modifiers.new("wire", "WIREFRAME"); mod.thickness = thickness; mod.offset = 1.0
    mod.use_replace = True; mod.use_even_offset = False
    w.data.materials.clear(); w.data.materials.append(mat)
    return w


def render(show, prefix, angles, size, samples, focus=None, lens=70):
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o)
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o not in show
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    return common.camera_views(show, prefix, angles=angles, size=size, samples=samples, focus=focus, lens=lens)


def set_mat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)


def head_box(o, H):
    co, _, _ = mesh_arrays(o.data)
    z0, z1 = head_band(co, H)
    hd = co[(co[:, 2] > z0 + 0.02 * H) & (co[:, 2] < z1) & (np.abs(co[:, 0]) < 0.1 * H)]
    return (Vector(hd.min(0)), Vector(hd.max(0))) if len(hd) else None


def check_renders(name, kind, high, lods, H, chk, size, samples):
    clay = flat_material("check_clay", (0.42, 0.4, 0.37))
    ink = flat_material("check_wire", (0.01, 0.02, 0.06), 0.9)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"{name}_chk_", dir="/tmp/prod/stage1" if os.path.isdir("/tmp/prod/stage1") else None))
    lod0 = lods[0]
    sheets = {}
    for o in lods:
        set_mat(o, clay)
    w0 = wire_overlay(lod0, 0.0011 * H, ink)
    pngs = render([lod0, w0], str(tmp / "wire"), (0, 90), size, samples)
    box = head_box(lod0, H) if kind == "character" else None
    if box:
        bpy.data.objects.remove(w0); w0 = wire_overlay(lod0, 0.00035 * H, ink)
        pngs += render([lod0, w0], str(tmp / "wire_head"), (0, 90), size, samples, focus=box)
        hp = render([high], str(tmp / "high_head"), (0,), size, samples, focus=box)
        pngs.insert(2, hp[0])
    bpy.data.objects.remove(w0)
    sheets["wire"] = common.contact_sheet(pngs, chk / f"{name}_retopo_wire.jpg", cols=len(pngs))
    a = render([high], str(tmp / "high"), (0, 90), size, samples)
    b = render([lod0], str(tmp / "lod0"), (0, 90), size, samples)
    sheets["high_vs_lod0"] = common.contact_sheet([a[0], b[0], a[1], b[1]], chk / f"{name}_retopo_high_vs_lod0.jpg", cols=4)
    pngs = []
    for i, o in enumerate(lods):
        w = wire_overlay(o, 0.0011 * H, ink)
        pngs += render([o, w], str(tmp / f"lod{i}"), (0,), size, samples)
        bpy.data.objects.remove(w)
    sheets["lods"] = common.contact_sheet(pngs, chk / f"{name}_retopo_lods.jpg", cols=len(pngs))
    return {k: str(v) for k, v in sheets.items()}


# ------------------------------------------------------------------------------------------------------------ main
def main():
    args = common.argv()
    if args and args[0] == "--qf-worker":
        qf_worker(args[1], args[2], int(args[3]), int(args[4]), int(args[5]))
        return
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("glb"); ap.add_argument("name")
    ap.add_argument("--kind", choices=("character", "head", "prop"), default="character")
    ap.add_argument("--height", type=float, default=None, help="metres; default 1.9 character, 0.30 head, prop unchanged")
    ap.add_argument("--faces", type=int, default=None, help="LOD0 quads; default 40000 character, 16000 head, 8000 prop")
    ap.add_argument("--symmetry", action="store_true", help="mirror the less noisy half in X")
    ap.add_argument("--out", default=None)
    ap.add_argument("--min-island", type=float, default=0.012, help="drop islands smaller than this x height")
    ap.add_argument("--smooth", type=int, default=6, help="Taubin passes of the sculpt clean-up (0 = off)")
    ap.add_argument("--voxel-div", type=float, default=420, help="voxel size of the watertight base = height / this")
    ap.add_argument("--qf-timeout", type=int, default=900)
    ap.add_argument("--render-size", type=int, default=450); ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--no-renders", action="store_true")
    ap.add_argument("--no-face-density", action="store_true", help="do not split the face quads of LOD0")
    a = ap.parse_args(args)

    NAME = a.name.upper(); name = a.name.lower()
    H = a.height or {"character": 1.9, "head": 0.30, "prop": None}[a.kind]
    F0 = a.faces or {"character": 40000, "head": 16000, "prop": 8000}[a.kind]
    targets = [F0, int(F0 * 0.3), int(F0 * 0.1)]
    out = pathlib.Path(a.out) if a.out else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True); chk = out / "checks"; chk.mkdir(exist_ok=True)
    rep = dict(stage="retopo", input=str(pathlib.Path(a.glb).resolve()), name=NAME, kind=a.kind, targets=targets,
               symmetry=a.symmetry, warnings=[])
    timing = {}

    # 1. import + normalise
    t = time.time()
    objs = common.load(pathlib.Path(a.glb).resolve())
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            for c in o.children:
                c.matrix_parent_inverse.identity()
    common.apply_all_transforms(objs)
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    high = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    lo, hi = common.bbox([high])
    if H is None:
        H = hi.z - lo.z
    scale = common.normalize([high], height=H)
    high.name = high.data.name = f"{NAME}_high"
    rep["normalize"] = dict(height_m=H, scale=round(scale, 5), dims_m=[round(x, 4) for x in high.dimensions])
    log(f"import {a.glb}: {len(high.data.vertices)} verts, {len(high.data.polygons)} faces, scale {scale:.4f}, dims {tuple(round(x, 3) for x in high.dimensions)}")
    timing["import"] = time.time() - t

    # 2-4. clean-up, symmetry, sculpt
    t = time.time()
    cleanup(high, H, a.min_island, rep)
    if a.symmetry:
        symmetrize(high, H, rep)
    sculpt_cleanup(high, H, a.smooth, rep)
    for p in high.data.polygons:
        p.use_smooth = True
    timing["cleanup"] = time.time() - t

    # 5. watertight base and quad LODs
    t = time.time()
    voxel = H / a.voxel_div
    base = voxel_copy(high, voxel, f"{NAME}_voxel")
    shells, dropped = keep_main_shells(base)
    log(f"voxel base: {voxel * 1000:.2f} mm, {len(base.data.polygons)} faces, shells {shells}, dropped {dropped}")
    rep["voxel_base"] = dict(voxel_mm=round(voxel * 1000, 3), faces=len(base.data.polygons), shells=shells, shells_dropped=dropped)
    timing["voxel"] = time.time() - t
    bvh = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
    base_name = f"{NAME}_mesh" if a.kind == "prop" else f"{NAME}_body"
    lods, lodrep = [], []
    for i, tgt in enumerate(targets):
        t = time.time()
        nm = base_name if i == 0 else f"{base_name}_LOD{i}"
        res, dt = quadriflow(base, tgt, a.symmetry, a.qf_timeout)
        if res is None:
            res, dt = quadriflow(base, tgt, a.symmetry, a.qf_timeout // 2, seed=7)
        if res is not None and len(res[1]) < 0.9 * tgt:            # QuadriFlow tends to undershoot: ask again
            ask = int(tgt * tgt / len(res[1]) * 0.93)
            log(f"{nm}: QuadriFlow gave {len(res[1])} for {tgt}, asking {ask}")
            res2, dt2 = quadriflow(base, ask, a.symmetry, a.qf_timeout)
            if res2 is not None and abs(len(res2[1]) - tgt) < abs(len(res[1]) - tgt):
                res = res2
        if res is not None:
            me = mesh_from_arrays(nm, *res)
            o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o)
            method = "quadriflow"
        else:
            o, vs = voxel_for_faces(high, tgt, H, nm)
            o.data.name = nm
            method = f"voxel_fallback ({vs * 1000:.1f} mm)"
            rep["warnings"].append(f"{nm}: QuadriFlow failed, used voxel remesh")
        log(f"{nm}: {method}, {len(o.data.polygons)} faces in {time.time() - t:.0f}s")
        rep_fix = tidy_lod(o)
        if any(rep_fix.values()):
            log(f"{nm}: tidy {rep_fix}")
        if i == 0 and a.kind in ("character", "head") and not a.no_face_density:
            n = densify_face(o, H, a.kind)
            log(f"{nm}: face density x4 on {n} quads -> {len(o.data.polygons)} faces")
        relax_and_project(o, bvh, H, iters=3)
        for p in o.data.polygons:
            p.use_smooth = True
        topo = topology(o)
        dist = distances(o, bvh, high, H, samples=60000 if i == 0 else 20000)
        log(f"{nm}: {topo}")
        log(f"{nm}: {dist}")
        lods.append(o)
        lodrep.append(dict(object=nm, target=tgt, method=method, seconds=round(time.time() - t, 1), **topo, **dist))
    rep["lods"] = lodrep
    bpy.data.objects.remove(base)
    for o in lods[1:]:
        o.hide_set(True)
    high.hide_set(True); high.hide_render = True
    for i, o in enumerate(lods):
        o.hide_render = i > 0

    # 6. save, renders, report
    blend = common.save(out / f"{name}_retopo.blend")
    rep["blend"] = str(blend)
    rep["high"] = dict(object=high.name, verts=len(high.data.vertices), faces=len(high.data.polygons),
                       uv_layers=[u.name for u in high.data.uv_layers],
                       materials=[m.name for m in high.data.materials if m])
    (out / "STAGE1_DONE").write_text(json.dumps(dict(blend=str(blend), written=time.strftime("%Y-%m-%d %H:%M:%S"),
                                                     objects=[o.name for o in lods] + [high.name]), indent=2))
    if not a.no_renders:
        t = time.time()
        try:
            rep["checks"] = check_renders(name, a.kind, high, lods, H, chk, a.render_size, a.samples)
        except Exception as ex:                                   # renders are checks, the blend is already saved
            rep["warnings"].append(f"check renders failed: {ex!r}")
            log("render failed", repr(ex))
        timing["renders"] = time.time() - t
    rep["timing_s"] = {k: round(v, 1) for k, v in timing.items()}
    rep["total_s"] = round(time.time() - T0, 1)
    rep["log"] = LOG
    common.report(common.no_overwrite(out / f"{name}_retopo.json"), rep)


if __name__ == "__main__":
    main()
