#!/usr/bin/env python3
"""Stage 2 of the production pipeline: UVs and a cleaned PBR texture set for a retopologised character.

  python3 -I texture.py IN.blend NAME [--size 4096] [--also 2048] [--out DIR]
  python3 -I texture.py RAW.glb NAME --standin [--faces 40000] [--size 1024] --out /tmp/prod/stage2/dev/

Input: a stage 1 file (retopo.py) holding <NAME>_body (low poly, quads, UVs optional) and <NAME>_high (the TRELLIS
mesh with UVs, base colour and metal/rough textures). With --standin, IN is a raw TRELLIS .glb instead: it is
scaled to --height metres, kept as <NAME>_high, and a welded, decimated copy without UVs becomes <NAME>_body, so the
stage can be developed and tested before stage 1 output exists.

Steps
 1. UV unwrap of <NAME>_body. Charts come from a smart projection of a smoothed twin (calm normals give fewer, larger
    islands); its island borders become seams, and the real mesh is unwrapped with those seams (angle based, less
    stretch than the planar projection). If that unwrap stretches badly, the plain smart projection is used. Islands
    get equal texel density, the head islands are scaled up (--head-scale), and all are packed with a margin.
    Reported: islands, UV coverage, texel density (px per metre), area stretch.
 2. Cycles CPU bakes from <NAME>_high to <NAME>_body with an extruded cage: base colour (emission of the source
    texture, so no lighting), the source metal/rough texture, a tangent-space normal map and ambient occlusion
    (computed on the high mesh). Bakes use margin 0; pixels whose rays missed are counted, then every empty pixel is
    filled by pull-push from its neighbours.
 3. Clean-up of the TRELLIS errors that karna_prepare.py found: blue patches turned to gold (only when blue is a small
    share, so a blue-skinned Krishna keeps his colour) and fake metal everywhere. Material masks come from k-means
    colour clusters (Lab), named by colour rules and height (skin, cloth, gold, bronze, iron, wood, hair) and cleaned by
    a majority filter. Metal and roughness are set per mask, keeping the source roughness detail inside each range.
 4. Mild de-lighting of the base colour: a fit of log luminance against the AO and the surface's up-facing (one
    brightness per mask, shared slopes) gives the shading TRELLIS painted in; part of it (--delight) is divided out.
 5. Principled BSDF material (base colour, ORM through Separate Color, normal map, glTF occlusion group), UVs copied to
    the LODs by nearest-face transfer, textures, blend, glb, report and check renders.

Outputs (OUT, default /mnt/project-files/production_assets/<name>/; nothing is overwritten, new names get _v2 ...):
  OUT/textures/<name>_{BC,N,ORM}.png (--size), <name>_{BC,N,ORM}_<k>k.png for each --also size, <name>_mask.png
  OUT/<name>_textured.blend (images linked relative, <NAME>_high left out unless --keep-high)
  OUT/<name>_textured.glb (textures of --glb-size, default the first --also size)
  OUT/<name>_textured.json (report), OUT/checks/<name>_textured_*.png + <name>_textured_sheet.jpg
  OUT/STAGE2_DONE (marker for the rig stage)
"""
import argparse, math, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector

import common

T0 = time.time()
LOG = []


def log(*a):
    msg = " ".join(str(x) for x in a)
    print(f"[texture {time.time() - T0:6.0f}s] {msg}", flush=True)


def warn(msg):
    LOG.append(msg)
    log("WARNING", msg)


# ---------------------------------------------------------------------------------------------------------------------
# small numpy helpers
# ---------------------------------------------------------------------------------------------------------------------
def img_np(img):
    w, h = img.size
    p = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(p)
    return p.reshape(h, w, 4)


def new_img(name, size, colorspace="sRGB", alpha=True, fill=(0, 0, 0, 0), float_buffer=False):
    img = bpy.data.images.new(name, size, size, alpha=alpha, float_buffer=float_buffer)
    img.colorspace_settings.name = colorspace
    img.generated_color = fill
    return img


def set_np(img, arr):
    img.pixels.foreach_set(np.ascontiguousarray(arr, np.float32).ravel())
    img.update()


def box(a, r):
    """edge-clamped mean filter of a 2-D array, radius r (cumulative sums, any r costs the same)"""
    if r <= 0:
        return a
    k = 2 * r + 1
    p = np.pad(a, ((r + 1, r), (0, 0)), mode="edge")
    c = np.cumsum(p, 0, dtype=np.float32)
    a = (c[k:] - c[:-k]) / k
    p = np.pad(a, ((0, 0), (r + 1, r)), mode="edge")
    c = np.cumsum(p, 1, dtype=np.float32)
    return (c[:, k:] - c[:, :-k]) / k


def pushpull(arr, valid):
    """fill arr (H x W x C) where valid is False from the valid pixels around it (pull-push pyramid)"""
    if valid.all():
        return arr
    levels = []
    c = arr * valid[..., None]
    w = valid.astype(np.float32)
    while True:
        levels.append((c, w))
        h_, w_ = w.shape
        if h_ <= 1 or w_ <= 1:
            break
        c = c[: h_ // 2 * 2, : w_ // 2 * 2].reshape(h_ // 2, 2, w_ // 2, 2, -1).sum((1, 3))
        w = w[: h_ // 2 * 2, : w_ // 2 * 2].reshape(h_ // 2, 2, w_ // 2, 2).sum((1, 3))
    c, w = levels[-1]
    cur = np.where(w[..., None] > 0, c / np.maximum(w[..., None], 1e-8), 0)
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(cur, 2, 0), 2, 1)
        up = np.pad(up, ((0, c.shape[0] - up.shape[0]), (0, c.shape[1] - up.shape[1]), (0, 0)), mode="edge")
        cur = np.where(w[..., None] > 0, c / np.maximum(w[..., None], 1e-8), up)
    return np.where(valid[..., None], arr, cur).astype(np.float32)


def upsample(a, size):
    """nearest-neighbour upsample of a square map (H x W [x C]) to size x size (sizes are powers of two)"""
    f = size // a.shape[0]
    return a if f == 1 else np.repeat(np.repeat(a, f, 0), f, 1)


def resize_smooth(a, size):
    """bilinear-ish resize of a square float map through a temporary Blender image (any number of channels <= 4)"""
    if a.shape[0] == size:
        return a
    ch = 1 if a.ndim == 2 else a.shape[2]
    buf = np.ones(a.shape[:2] + (4,), np.float32)
    buf[..., :ch] = a.reshape(a.shape[:2] + (ch,))
    im = bpy.data.images.new("_rs", a.shape[1], a.shape[0], alpha=True, float_buffer=True)
    set_np(im, buf)
    im.scale(size, size)
    out = img_np(im)[..., :ch]
    bpy.data.images.remove(im)
    return out[..., 0] if a.ndim == 2 else out


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def rgb2hsv(c):
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn + 1e-8
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, np.where(mx > 0, (mx - mn) / (mx + 1e-8), 0), mx


def rgb2lab(c):
    """sRGB-encoded colours (... x 3) to CIE Lab (D65)"""
    l = srgb2lin(c)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
    xyz = l @ m.T / np.array([0.9505, 1.0, 1.089], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def kmeans(x, k, iters=25, seed=0):
    rng = np.random.default_rng(seed)
    cent = [x[rng.integers(len(x))]]
    for _ in range(1, k):                                              # k-means++ start
        d = np.min(((x[:, None] - np.array(cent)[None]) ** 2).sum(-1), 1)
        cent.append(x[rng.choice(len(x), p=d / d.sum())])
    cent = np.array(cent)
    for _ in range(iters):
        lab = np.argmin(((x[:, None] - cent[None]) ** 2).sum(-1), 1)
        for j in range(k):
            if (lab == j).any():
                cent[j] = x[lab == j].mean(0)
    return cent, lab


# ---------------------------------------------------------------------------------------------------------------------
# scene helpers
# ---------------------------------------------------------------------------------------------------------------------
def select_only(objs, active):
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o is not None and o.name in bpy.context.view_layer.objects:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def make_visible(o):
    if o.name not in bpy.context.view_layer.objects:
        bpy.context.scene.collection.objects.link(o)
    o.hide_set(False)
    o.hide_viewport = False
    o.hide_render = False
    o.hide_select = False


def build_standin(glb, NAME, height, faces):
    """raw TRELLIS glb -> <NAME>_high (scaled) + <NAME>_body (welded, decimated, no UVs), like a stage 1 file"""
    meshes = common.load(glb)
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    if len(meshes) > 1:
        select_only(meshes, meshes[0])
        bpy.ops.object.join()
    high = meshes[0]
    common.normalize([high], height=height)
    high.name = high.data.name = f"{NAME}_high"
    low = high.copy()
    low.data = high.data.copy()
    low.name = low.data.name = f"{NAME}_body"
    bpy.context.scene.collection.objects.link(low)
    select_only([low], low)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0005 * height / 1.9)
    bpy.ops.object.mode_set(mode="OBJECT")
    dec = low.modifiers.new("decimate", "DECIMATE")
    dec.ratio = min(1.0, faces / max(len(low.data.polygons), 1))
    bpy.ops.object.modifier_apply(modifier=dec.name)
    while low.data.uv_layers:
        low.data.uv_layers.remove(low.data.uv_layers[0])
    if low.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    low.data.materials.clear()
    high.hide_set(True)
    log(f"stand-in: high {len(high.data.polygons)} faces, body {len(low.data.polygons)} faces")
    return low, high


# ---------------------------------------------------------------------------------------------------------------------
# UVs
# ---------------------------------------------------------------------------------------------------------------------
def mesh_arrays(me):
    nl = len(me.loops)
    lv = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", lv)
    le = np.empty(nl, np.int32); me.loops.foreach_get("edge_index", le)
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    lp = np.repeat(np.arange(len(me.polygons)), lt)
    return lv, le, ls, lt, co.reshape(-1, 3), lp


def poly_areas(pts, ls, lt):
    """areas of polygons given per-loop 2-D or 3-D points (fan triangulation)"""
    first = np.repeat(ls, lt)
    a = pts[first]
    nxt = np.arange(len(pts)) + 1
    last = np.repeat(ls + lt - 1, lt)
    nxt = np.where(np.arange(len(pts)) == last, first, nxt)
    b, c = pts, pts[nxt]
    if pts.shape[1] == 2:
        cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        s = np.add.reduceat(cr, ls) * 0.5
        return np.abs(s), s
    cr = np.cross(b - a, c - a)
    s = np.add.reduceat(cr, ls, axis=0) * 0.5
    return np.linalg.norm(s, axis=1), None


def edge_pairs(le, lp):
    """(edge, face a, face b) for every edge shared by two faces"""
    order = np.argsort(le, kind="stable")
    e_s, p_s = le[order], lp[order]
    same = np.nonzero(e_s[1:] == e_s[:-1])[0]
    return e_s[same], p_s[same], p_s[same + 1]


def label_faces(nfaces, E, A, B, seam):
    """face islands split at seam edges (union-find)"""
    parent = np.arange(nfaces)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e, a, b in zip(E.tolist(), A.tolist(), B.tolist()):
        if not seam[e]:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
    roots = np.array([find(i) for i in range(nfaces)])
    return np.unique(roots, return_inverse=True)[1]


def islands(me, lp, le):
    seam = np.empty(len(me.edges), bool); me.edges.foreach_get("use_seam", seam)
    return label_faces(len(me.polygons), *edge_pairs(le, lp), seam)


def merge_small_islands(me, min_faces, min_area_frac, passes=8):
    """clear the seams around islands with fewer than MIN_FACES faces (or a tiny area), joining each to the
    neighbour it shares the longest border with; smart projection of a dense mesh leaves thousands of 1-4 face
    islands that waste the sheet and break the texture at every seam"""
    lv, le, ls, lt, co, lp = mesh_arrays(me)
    a3, _ = poly_areas(co[lv], ls, lt)
    E, A, B = edge_pairs(le, lp)
    seam = np.empty(len(me.edges), bool); me.edges.foreach_get("use_seam", seam)
    nfaces = len(me.polygons)
    for _ in range(passes):
        lab = label_faces(nfaces, E, A, B, seam)
        n = lab.max() + 1
        nf, ar = np.bincount(lab, None, n), np.bincount(lab, a3, n)
        small = (nf < min_faces) | (ar < a3.sum() * min_area_frac)
        la, lb = lab[A], lab[B]
        cut = seam[E] & (la != lb)
        s = np.concatenate([la[cut], lb[cut]]); t = np.concatenate([lb[cut], la[cut]])
        keep = small[s]
        s, t = s[keep], t[keep]
        if not len(s):
            break
        key, cnt = np.unique(s * n + t, return_counts=True)
        ks, kt = key // n, key % n
        score = cnt * 1e6 + nf[kt]                           # longest shared border, then the bigger neighbour
        best = {}
        for a_, b_, sc_ in zip(ks.tolist(), kt.tolist(), score.tolist()):
            if a_ not in best or sc_ > best[a_][1]:
                best[a_] = (b_, sc_)
        target = np.full(n, -1); target[list(best)] = [v[0] for v in best.values()]
        join = cut.copy()
        join[cut] = (target[la[cut]] == lb[cut]) | (target[lb[cut]] == la[cut])
        seam[E[join]] = False
    me.edges.foreach_set("use_seam", seam); me.update()
    lab = label_faces(nfaces, E, A, B, seam)
    return int(lab.max() + 1)


def collapsed_islands(uv, lab, lp, ls, lt, a3):
    """islands a solver squashed to a sliver, a line or a point: tiny UV area against their UV extent"""
    n = lab.max() + 1
    a2, _ = poly_areas(uv, ls, lt)
    s2, s3 = np.bincount(lab, a2, n), np.bincount(lab, a3, n)
    ll = lab[lp]
    lo = np.full((n, 2), np.inf); hi = np.full((n, 2), -np.inf)
    np.minimum.at(lo, ll, uv); np.maximum.at(hi, ll, uv)
    ext = (hi - lo).max(1)
    return (s2 < 0.005 * ext * ext) | ((s2 < 1e-12) & (s3 > 1e-9))


def equalize_density(me, height, head_scale):
    """scale every island about its centre to the same texel density (UV area / 3D area); head islands x HEAD_SCALE"""
    lv, le, ls, lt, co, lp = mesh_arrays(me)
    lab = islands(me, lp, le); n = lab.max() + 1
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    a2, _ = poly_areas(uv, ls, lt); a3, _ = poly_areas(co[lv], ls, lt)
    s2, s3 = np.bincount(lab, a2, n), np.bincount(lab, a3, n)
    f = np.sqrt(np.maximum(s3, 1e-12) / np.maximum(s2, 1e-12))
    f = f / np.median(f)
    fz = np.add.reduceat(co[lv][:, 2], ls) / lt
    zc = np.bincount(lab, fz * a3, n) / np.maximum(s3, 1e-12)
    head = zc > 0.86 * height
    f[head] *= head_scale
    ll = lab[lp]
    bad = collapsed_islands(uv, lab, lp, ls, lt, a3)
    if bad.any():                                                # squashed islands: size them by their bounds
        lo = np.full((n, 2), np.inf); hi = np.full((n, 2), -np.inf)
        np.minimum.at(lo, ll, uv); np.maximum.at(hi, ll, uv)
        diag = np.linalg.norm(hi - lo, axis=1)
        c = np.median((s2 * f * f / np.maximum(s3, 1e-12))[~bad])
        f[bad] = np.sqrt(s3[bad] * c) * 1.4 / np.maximum(diag[bad], 1e-9)
        warn(f"{int(bad.sum())} UV islands ({int(np.isin(lab, np.nonzero(bad)[0]).sum())} faces) could not be "
             "flattened and are squashed (their texture will smear)")
    cnt = np.maximum(np.bincount(ll, None, n), 1)
    cen = np.stack([np.bincount(ll, uv[:, i], n) / cnt for i in (0, 1)], 1)
    uv = cen[ll] + (uv - cen[ll]) * f[ll][:, None]
    me.uv_layers.active.data.foreach_set("uv", uv.ravel()); me.update()
    return int(head.sum()), int(n)


def uv_stats(body, size_list, height):
    me = body.data
    lv, le, ls, lt, co, lp = mesh_arrays(me)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    a2, signed = poly_areas(uv, ls, lt)
    a3, _ = poly_areas(co[lv], ls, lt)
    lab = islands(me, lp, le)
    n = lab.max() + 1
    s2, s3 = np.bincount(lab, a2, n)[lab], np.bincount(lab, a3, n)[lab]
    ratio = (a2 / np.maximum(s2, 1e-12)) / np.maximum(a3 / np.maximum(s3, 1e-12), 1e-12)    # shape stretch per island
    dens = (s2 / np.maximum(s3, 1e-12)) / (a2.sum() / max(a3.sum(), 1e-12))                 # island scale vs mean
    ok = a3 > a3.sum() * 1e-9
    r = ratio[ok]
    flips = int((signed < 0).sum())
    ani = anisotropy(me, uv, co)
    out = dict(
        islands=int(lab.max() + 1), uv_coverage=round(float(a2.sum()), 4),
        outside_0_1=int(((uv < -1e-4) | (uv > 1 + 1e-4)).any(1).sum()),
        stretch_area_p5_p50_p95=[round(float(x), 3) for x in np.percentile(r, [5, 50, 95])],
        faces_stretch_within_2x=round(float(((r > 0.5) & (r < 2)).mean()), 4),
        anisotropy_p50_p95=[round(float(x), 3) for x in np.percentile(ani, [50, 95])],
        tris_anisotropy_below_1_5=round(float((ani < 1.5).mean()), 4),
        island_density_p5_p95=[round(float(x), 3) for x in np.percentile(dens[ok], [5, 95])],
        flipped_faces=flips, zero_area_faces=int((a2[ok] < 1e-12).sum()),
        surface_m2=round(float(a3.sum()), 4))
    for s in size_list:
        out[f"texel_density_px_per_m_{s}"] = round(float(math.sqrt(a2.sum() * s * s / a3.sum())), 1)
    return out, ratio, lab


def anisotropy(me, uv, co, keep_all=False):
    """per triangle ratio of the largest to the smallest singular value of the 3D -> UV map (1 = no shear)"""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tl = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
    tv = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(-1, 3)
    p0, p1, p2 = co[tv[:, 0]], co[tv[:, 1]], co[tv[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    l1 = np.linalg.norm(e1, axis=1) + 1e-12
    x = e1 / l1[:, None]
    nrm = np.cross(e1, e2); a = np.linalg.norm(nrm, axis=1)
    y = np.cross(nrm / (a[:, None] + 1e-12), x)
    q1 = np.stack([l1, np.zeros(n)], 1); q2 = np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], 1)
    u1, u2 = uv[tl[:, 1]] - uv[tl[:, 0]], uv[tl[:, 2]] - uv[tl[:, 0]]
    P = np.stack([q1, q2], 2)                      # columns are 3D edges in the triangle's plane
    U = np.stack([u1, u2], 2)
    ok = (a > 1e-12) & (np.abs(np.linalg.det(P)) > 1e-14)
    J = U[ok] @ np.linalg.inv(P[ok])
    sv = np.linalg.svd(J, compute_uv=False)
    r = sv[:, 0] / np.maximum(sv[:, 1], 1e-12)
    if not keep_all:
        return r
    out = np.full(n, np.nan); out[ok] = r
    return out


def face_quality(me, uv, co, lab, ls, lt, lv):
    """1 for faces with little shear (singular value ratio < 1.6) and an area scale within 2x of their island's"""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tp = np.empty(n, np.int32); me.loop_triangles.foreach_get("polygon_index", tp)
    a = anisotropy(me, uv, co, keep_all=True)
    worst = np.zeros(len(me.polygons)); np.maximum.at(worst, tp, np.nan_to_num(a, nan=99.0))
    a2, _ = poly_areas(uv[np.arange(len(me.loops))], ls, lt)
    a3, _ = poly_areas(co[lv], ls, lt)
    k = lab.max() + 1
    s2, s3 = np.bincount(lab, a2, k)[lab], np.bincount(lab, a3, k)[lab]
    r = (a2 / np.maximum(s2, 1e-12)) / np.maximum(a3 / np.maximum(s3, 1e-12), 1e-12)
    return ((worst < 1.6) & (r > 0.5) & (r < 2.0)).astype(np.float64)


def unwrap(body, angle, margin, head_scale, height, keep_uv, min_faces=8, unwrap_method="MINIMUM_STRETCH"):
    me = body.data
    if keep_uv and me.uv_layers:
        log("keeping existing UVs", me.uv_layers.active.name)
        return "kept"
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap")
    # charts: smart projection of a smoothed twin (same topology, so edge indices match)
    twin = body.copy(); twin.data = me.copy(); bpy.context.scene.collection.objects.link(twin)
    for m in list(twin.modifiers):
        twin.modifiers.remove(m)
    sm = twin.modifiers.new("smooth", "SMOOTH"); sm.factor, sm.iterations = 0.8, 25
    select_only([twin], twin)
    bpy.ops.object.modifier_apply(modifier=sm.name)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.mark_seam(clear=True)
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    seam = np.empty(len(twin.data.edges), bool); twin.data.edges.foreach_get("use_seam", seam)
    sp_uv = np.empty(len(me.loops) * 2, np.float32); twin.data.uv_layers.active.data.foreach_get("uv", sp_uv)
    tm = twin.data
    bpy.data.objects.remove(twin)
    bpy.data.meshes.remove(tm)
    me.edges.foreach_set("use_seam", seam); me.update()
    nmerged = merge_small_islands(me, min_faces, 1.0 / 4000)
    log(f"smart projection charts on smoothed twin: {int(seam.sum())} seam edges; after joining small islands "
        f"{nmerged} islands, {int(np.array([e.use_seam for e in me.edges]).sum())} seam edges")
    # flatten the real mesh with those seams
    select_only([body], body)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    try:
        bpy.ops.uv.unwrap(method=unwrap_method, fill_holes=True, correct_aspect=True, margin=0.0, no_flip=True,
                          iterations=20)
    except TypeError:
        bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=True, margin=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    # per island: keep the re-flattened UVs where they are better than the projection, else go back to the
    # projection's own charts (and seams) for that island; islands the solver could not flatten fall back too
    ms_uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", ms_uv)
    lv, le, ls, lt, co, lp = mesh_arrays(me)
    E, A, B = edge_pairs(le, lp)
    seam_m = np.empty(len(me.edges), bool); me.edges.foreach_get("use_seam", seam_m)
    lab_m = label_faces(len(me.polygons), E, A, B, seam_m)
    lab_s = label_faces(len(me.polygons), E, A, B, seam)
    a3, _ = poly_areas(co[lv], ls, lt)
    good_m = face_quality(me, ms_uv.reshape(-1, 2), co, lab_m, ls, lt, lv)
    good_s = face_quality(me, sp_uv.reshape(-1, 2), co, lab_s, ls, lt, lv)
    n = lab_m.max() + 1
    w = np.maximum(np.bincount(lab_m, a3, n), 1e-12)
    score_m, score_s = np.bincount(lab_m, good_m * a3, n) / w, np.bincount(lab_m, good_s * a3, n) / w
    use_s = (score_s > score_m + 0.02) | collapsed_islands(ms_uv.reshape(-1, 2), lab_m, lp, ls, lt, a3)
    fs = use_s[lab_m]
    uv = np.where(fs[lp][:, None], sp_uv.reshape(-1, 2), ms_uv.reshape(-1, 2))
    both_s = np.zeros(len(me.edges), bool); both_s[E[fs[A] & fs[B]]] = True
    new_seam = np.where(both_s, seam, seam_m)
    me.edges.foreach_set("use_seam", new_seam)
    me.uv_layers.active.data.foreach_set("uv", uv.ravel()); me.update()
    share = float((a3 * fs).sum() / a3.sum())
    log(f"{unwrap_method.lower()} re-flattening kept on {n - int(use_s.sum())} of {n} islands "
        f"({1 - share:.0%} of the surface); quality {float((good_m * a3).sum() / a3.sum()):.3f} "
        f"vs projection {float((good_s * a3).sum() / a3.sum()):.3f}")
    method = f"smart_project_charts+{unwrap_method.lower()}" if share < 0.5 else "smart_project"
    # equal texel density, bigger head, pack
    nh, ni = equalize_density(me, height, head_scale)
    log(f"islands scaled to equal density, {nh} of {ni} head islands x{head_scale}")
    select_only([body], body)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    log("packing", [o.name for o in bpy.context.objects_in_mode])
    try:
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    except TypeError:
        bpy.ops.uv.pack_islands(rotate=True, margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")
    return method


# ---------------------------------------------------------------------------------------------------------------------
# baking
# ---------------------------------------------------------------------------------------------------------------------
def upstream_image(sock, depth=0):
    if not sock.is_linked or depth > 6:
        return None
    n = sock.links[0].from_node
    if n.type == "TEX_IMAGE" and n.image:
        return n
    for s in n.inputs:
        r = upstream_image(s, depth + 1)
        if r:
            return r
    return None


def prepare_high(high):
    """add to every material of the high mesh two emission set-ups (base colour, source metal/rough) switched by a
    Mix Shader, so EMIT bakes read the textures without any lighting"""
    rig = []
    for mat in high.data.materials:
        if mat is None or not mat.use_nodes:
            continue
        nt = mat.node_tree; N, L = nt.nodes, nt.links
        bsdf = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or \
            next(n for n in N if n.type == "OUTPUT_MATERIAL")
        e_bc, e_mr = N.new("ShaderNodeEmission"), N.new("ShaderNodeEmission")
        mix = N.new("ShaderNodeMixShader")
        L.new(e_bc.outputs[0], mix.inputs[1]); L.new(e_mr.outputs[0], mix.inputs[2])
        L.new(mix.outputs[0], out.inputs["Surface"])
        bc = upstream_image(bsdf.inputs["Base Color"]) if bsdf else None
        if bc:
            L.new(bc.outputs["Color"], e_bc.inputs["Color"])
        elif bsdf:
            e_bc.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
        mr = upstream_image(bsdf.inputs["Metallic"]) if bsdf else None
        if mr:
            L.new(mr.outputs["Color"], e_mr.inputs["Color"])
        else:
            comb = N.new("ShaderNodeCombineColor")
            comb.inputs[1].default_value = bsdf.inputs["Roughness"].default_value if bsdf else 0.8
            comb.inputs[2].default_value = bsdf.inputs["Metallic"].default_value if bsdf else 0.0
            L.new(comb.outputs[0], e_mr.inputs["Color"])
        rig.append(mix)
        log(f"high material {mat.name}: base colour {'texture' if bc else 'value'}, metal/rough {'texture' if mr else 'value'}")
    if not rig:
        raise SystemExit("the high mesh has no node material to bake from")
    return rig


class Baker:
    def __init__(self, body, high, ext, ray, threads):
        self.body, self.high, self.ext, self.ray = body, high, ext, ray
        sc = bpy.context.scene
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"; sc.render.threads = threads
        if not sc.world:
            sc.world = bpy.data.worlds.new("bake_world")
        self.mat = bpy.data.materials.new(f"{body.name}_bake")
        self.mat.use_nodes = True
        self.node = self.mat.node_tree.nodes.new("ShaderNodeTexImage")
        body.data.materials.clear(); body.data.materials.append(self.mat)
        self.times = {}

    def run(self, kind, img, selected=True, samples=1, label=None):
        sc = bpy.context.scene
        sc.cycles.samples = samples
        self.node.image = img
        self.mat.node_tree.nodes.active = self.node
        b = self.body
        vis = ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow")
        if selected:                                   # the low mesh must not shadow the high one (AO)
            for v in vis:
                setattr(b, v, False)
            select_only([self.high, b], b)
        else:
            select_only([b], b)
        t = time.time()
        bpy.ops.object.bake(type=kind, use_selected_to_active=selected, cage_extrusion=self.ext,
                            max_ray_distance=self.ray, margin=0, use_clear=False, normal_space="TANGENT",
                            target="IMAGE_TEXTURES")
        for v in vis:
            setattr(b, v, True)
        self.times[label or kind] = round(time.time() - t, 1)
        log(f"baked {label or kind} {img.size[0]} px in {self.times[label or kind]} s")
        return img_np(img)


def aux_bake(baker, body, size):
    """bakes of the low mesh itself: UV coverage (alpha), position (height) and smooth world normal"""
    m = baker.mat; N, L = m.node_tree.nodes, m.node_tree.links
    out = N.new("ShaderNodeOutputMaterial"); out.is_active_output = True
    em = N.new("ShaderNodeEmission"); geo = N.new("ShaderNodeNewGeometry")
    L.new(em.outputs[0], out.inputs["Surface"])
    res = {}
    for key, sock in (("pos", "Position"), ("nrm", "Normal")):
        L.new(geo.outputs[sock], em.inputs["Color"])
        img = new_img(f"_aux_{key}", size, "Non-Color", float_buffer=True)
        res[key] = baker.run("EMIT", img, selected=False, label=f"aux_{key}")
        bpy.data.images.remove(img)
    for n in (out, em, geo):
        N.remove(n)
    return res


# ---------------------------------------------------------------------------------------------------------------------
# masks, metal/rough, de-lighting
# ---------------------------------------------------------------------------------------------------------------------
CLASSES = ["skin", "cloth", "gold", "bronze", "iron", "wood", "hair"]
METAL = dict(skin=0.0, cloth=0.0, gold=1.0, bronze=0.9, iron=0.85, wood=0.0, hair=0.0)
ROUGH = dict(skin=(0.42, 0.6), cloth=(0.68, 0.9), gold=(0.22, 0.42), bronze=(0.3, 0.5), iron=(0.32, 0.55),
             wood=(0.55, 0.78), hair=(0.38, 0.6))
COLOR = dict(skin=(0.9, 0.6, 0.45), cloth=(0.2, 0.45, 0.9), gold=(1.0, 0.85, 0.1), bronze=(0.7, 0.35, 0.1),
             iron=(0.55, 0.6, 0.65), wood=(0.4, 0.25, 0.1), hair=(0.1, 0.1, 0.1))


def name_cluster(h, s, v, zf, metal_src, metal_informative):
    """material class of one colour cluster (sRGB HSV of its mean, its median height as a fraction of the body)"""
    if v < 0.16 and s < 0.75:
        return "hair" if zf > 0.72 else "cloth"
    if metal_informative and metal_src > 0.55 and s >= 0.25 and 20 <= h <= 72 and v >= 0.2:
        return "gold"                                  # pale or orange gold that TRELLIS itself marked as metal
    if 200 <= h <= 285 and 0.12 <= s < 0.45 and v >= 0.4:
        return "skin"                                  # Krishna's blue skin (navy or violet cloth is darker, stronger)
    if s < 0.16:
        if metal_informative and metal_src > 0.5 and v < 0.75:
            return "iron"
        return "cloth"
    if 36 <= h <= 72 and s >= 0.38 and v >= 0.2:
        return "gold"
    if 18 <= h < 36 and s >= 0.4 and v < 0.36:
        if metal_informative and metal_src < 0.3:
            return "wood"
        return "bronze" if s < 0.8 else "cloth"
    if (h < 36 or h > 340) and 0.16 <= s < 0.72 and v >= 0.22:      # Karna's brown skin reaches s 0.65; saffron is 0.9
        return "skin"
    return "cloth"


def material_masks(bc, mr, cov, pos, height, k, radius):
    """class index map (H x W, uint8) from k-means colour clusters named by rules, plus a report"""
    H = bc.shape[0]
    rgb = bc[..., :3]
    idx = np.flatnonzero(cov.ravel())
    rng = np.random.default_rng(1)
    samp = rng.choice(idx, min(len(idx), 60000), replace=False)
    flat = rgb.reshape(-1, 3)
    lab_s = rgb2lab(flat[samp])
    cent, lab = kmeans(lab_s, k)
    metal_flat = mr[..., 2].reshape(-1)
    metal_share = float((metal_flat[samp] > 0.5).mean())
    informative = 0.08 < metal_share < 0.7                     # TRELLIS metal is only trusted when it varies
    zf_flat = upsample(pos[..., 2], H).reshape(-1) / height
    names, info = [], []
    for j in range(k):
        m = lab == j
        if not m.any():
            names.append("cloth"); continue
        mean = flat[samp][m].mean(0)
        hh, ss, vv = [float(x[0]) for x in rgb2hsv(mean[None])]
        zf = float(np.median(zf_flat[samp][m]))
        ms = float(metal_flat[samp][m].mean())
        nm = name_cluster(hh, ss, vv, zf, ms, informative)
        names.append(nm)
        info.append(dict(cluster=j, share=round(float(m.mean()), 3), srgb=[round(float(x), 3) for x in mean],
                         hsv=[round(hh), round(ss, 2), round(vv, 2)], height=round(zf, 2), src_metal=round(ms, 2), cls=nm))
    cls_of = np.array([CLASSES.index(n) for n in names], np.uint8)
    # per-texel nearest centroid, in row chunks
    cmap = np.zeros(H * H, np.uint8)
    step = 1 << 20
    for i in range(0, H * H, step):
        l = rgb2lab(flat[i:i + step])
        cmap[i:i + step] = cls_of[np.argmin(((l[:, None] - cent[None]) ** 2).sum(-1), 1)]
    cmap = cmap.reshape(H, H)
    # hair is only on the head; dark texels on the head away from skin count as hair
    zf_map = zf_flat.reshape(H, H)
    cmap[(cmap == CLASSES.index("hair")) & (zf_map < 0.8)] = CLASSES.index("cloth")
    # majority filter: per class box counts, inside the UV coverage only
    best = np.full((H, H), -1, np.float32); out = cmap.copy()
    covf = cov.astype(np.float32)
    for c in range(len(CLASSES)):
        cnt = box(((cmap == c) & cov).astype(np.float32), radius) / np.maximum(box(covf, radius), 1e-6)
        upd = cnt > best
        best[upd] = cnt[upd]; out[upd] = c
    shares = {c: round(float(((out == i) & cov).sum() / max(cov.sum(), 1)), 4) for i, c in enumerate(CLASSES)}
    return out, dict(clusters=info, class_share=shares, source_metal_share=round(metal_share, 3),
                     source_metal_trusted=informative)


def fix_blue(bc, cov, mode):
    h, s, v = rgb2hsv(bc[..., :3])
    blue = (h > 180) & (h < 265) & (s > 0.22) & (v > 0.08) & cov
    share = float(blue.sum() / max(cov.sum(), 1))
    do = mode == "on" or (mode == "auto" and share < 0.04)
    if do and blue.any():
        lum = v[blue]
        bc[blue, 0], bc[blue, 1], bc[blue, 2] = lum * 1.0, lum * 0.78, lum * 0.30
    return dict(blue_share=round(share, 4), turned_gold=bool(do and blue.any()))


def metal_rough(cmap, mr, ao, radius):
    rough_src = mr[..., 1]
    metal = np.zeros(cmap.shape, np.float32); rough = np.zeros(cmap.shape, np.float32)
    for i, c in enumerate(CLASSES):
        m = cmap == i
        if not m.any():
            continue
        med = float(np.median(rough_src[m]))
        lo, hi = ROUGH[c]
        t = np.clip(0.5 + (rough_src[m] - med) * 2.0 + (1 - ao[m]) * 0.4, 0, 1)
        rough[m] = lo + (hi - lo) * t
        metal[m] = METAL[c]
    r = max(1, radius // 4)
    return box(metal, r), box(rough, r)


def delight(bc, ao, nrm_z, cmap, cov, strength):
    """divide out part of the shading painted into the base colour: log luminance ~ class + b * up + c * AO"""
    lin = srgb2lin(bc[..., :3])
    lum = (lin * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1)
    idx = np.flatnonzero(cov.ravel() & (lum.ravel() > 0.003))
    samp = np.random.default_rng(2).choice(idx, min(len(idx), 200000), replace=False)
    y = np.log(lum.ravel()[samp])
    onehot = np.eye(len(CLASSES), dtype=np.float32)[cmap.ravel()[samp]]
    X = np.concatenate([onehot, nrm_z.ravel()[samp, None], ao.ravel()[samp, None]], 1)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    b_up, c_ao = max(float(beta[-2]), 0.0), max(float(beta[-1]), 0.0)          # only remove darkening
    up_mean, ao_mean = float(nrm_z.ravel()[samp].mean()), float(ao.ravel()[samp].mean())
    f = np.exp(strength * (b_up * (up_mean - nrm_z) + c_ao * (ao_mean - ao)))
    f = np.clip(box(f.astype(np.float32), 1), 0.75, 1.6)
    out = lin2srgb(lin * f[..., None])
    pred = X @ beta
    r2 = 1 - float(((y - pred) ** 2).mean() / max(y.var(), 1e-9))
    return out.astype(np.float32), dict(slope_up=round(b_up, 3), slope_ao=round(c_ao, 3), fit_r2=round(r2, 3),
                                        strength=strength,
                                        factor_p5_p50_p95=[round(float(x), 3) for x in np.percentile(f[cov], [5, 50, 95])])


# ---------------------------------------------------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------------------------------------------------
def save_png(arr, path, colorspace, size=None):
    """write H x W x 3/4 values (already in the file's encoding) as an RGB PNG, optionally downscaled"""
    H = arr.shape[0]
    img = bpy.data.images.new(path.stem, H, H, alpha=False)
    img.colorspace_settings.name = colorspace
    buf = np.ones((H, H, 4), np.float32); buf[..., :3] = arr[..., :3]
    set_np(img, buf)
    if size and size != H:
        img.scale(size, size)
    path = common.no_overwrite(path)
    img.filepath_raw = str(path); img.file_format = "PNG"; img.save()
    bpy.data.images.remove(img)
    log("wrote", path)
    return path


def gltf_group():
    g = bpy.data.node_groups.get("glTF Material Output")
    if g is None:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        g.nodes.new("NodeGroupInput")
    return g


def build_material(NAME, paths):
    mat = bpy.data.materials.new(f"{NAME}_mat")
    mat.use_nodes = True
    nt = mat.node_tree; N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    imgs = {}
    for i, (key, cs) in enumerate((("BC", "sRGB"), ("ORM", "Non-Color"), ("N", "Non-Color"))):
        t = N.new("ShaderNodeTexImage"); t.name = t.label = key
        t.image = bpy.data.images.load(str(paths[key]), check_existing=True)
        t.image.colorspace_settings.name = cs
        t.location = (-700, 300 - i * 300)
        imgs[key] = t
    L.new(imgs["BC"].outputs["Color"], bsdf.inputs["Base Color"])
    sep = N.new("ShaderNodeSeparateColor"); sep.location = (-400, 0)
    L.new(imgs["ORM"].outputs["Color"], sep.inputs[0])
    L.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    L.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    nm = N.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.location = (-400, -300)
    L.new(imgs["N"].outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    g = N.new("ShaderNodeGroup"); g.node_tree = gltf_group(); g.location = (0, -500); g.label = "glTF occlusion"
    L.new(sep.outputs["Red"], g.inputs["Occlusion"])
    return mat, imgs


def render_checks(body, out_prefix, size, samples, height, threads):
    """front, side, back (lit) and a face close-up, Cycles CPU"""
    for o in bpy.context.scene.objects:
        if o.type in ("MESH", "CURVE") and o is not body:
            o.hide_render = True
    sc = common.studio_scene(target_height=height, size=size, samples=samples)
    sc.render.threads_mode = "FIXED"; sc.render.threads = threads
    cam_d = bpy.data.cameras.new("check_cam"); cam_d.lens = 70
    cam = bpy.data.objects.new("check_cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    lo, hi = common.bbox([body])
    shots = [("front", 0, lo, hi), ("side", 90, lo, hi), ("back", 180, lo, hi), ("left_front", -35, lo, hi)]
    hl = Vector((lo.x * 0.35, lo.y, hi.z - 0.17 * height)); hh = Vector((hi.x * 0.35, hi.y, hi.z))
    shots.append(("face", 0, hl, hh))
    paths = []
    for tag, a, l, h in shots:
        c = (l + h) / 2; r = max((h - l).length / 2, 0.05)
        d = r / math.tan(cam_d.angle / 2) * 1.15
        t = math.radians(a)
        cam.location = c + Vector((math.sin(t) * d, -math.cos(t) * d, r * 0.15))
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = f"{out_prefix}_{tag}.png"; sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
        log("check render", p)
    return paths


def map_sheet(arrs, labels, out_jpg, tmp):
    pngs = []
    for a, lab in zip(arrs, labels):
        p = tmp / f"_sheet_{lab}.png"
        H = a.shape[0]
        img = bpy.data.images.new(f"sheet_{lab}", H, H, alpha=False)
        buf = np.ones((H, H, 4), np.float32); buf[..., :3] = a[..., :3]
        set_np(img, buf); img.scale(512, 512)
        img.filepath_raw = str(p); img.file_format = "PNG"; img.save(); bpy.data.images.remove(img)
        pngs.append(str(p))
    common.contact_sheet(pngs, out_jpg, cols=len(pngs))


# ---------------------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inp"); ap.add_argument("name")
    ap.add_argument("--size", type=int, default=4096)
    ap.add_argument("--also", type=int, nargs="*", default=[2048], help="extra, smaller texture sets")
    ap.add_argument("--out", default=None)
    ap.add_argument("--standin", action="store_true", help="IN is a raw TRELLIS glb; build high + decimated body")
    ap.add_argument("--faces", type=int, default=40000, help="stand-in body faces")
    ap.add_argument("--height", type=float, default=1.9, help="stand-in height (m)")
    ap.add_argument("--keep-uv", action="store_true", help="keep the body's UVs instead of unwrapping")
    ap.add_argument("--angle", type=float, default=60.0, help="smart projection angle limit (degrees)")
    ap.add_argument("--head-scale", type=float, default=1.5, help="UV scale of head islands before packing")
    ap.add_argument("--margin-px", type=float, default=6.0, help="island gap in pixels of the smallest texture set")
    ap.add_argument("--extrusion", type=float, default=0.008, help="cage extrusion as a fraction of the height")
    ap.add_argument("--ray", type=float, default=0.02, help="max ray distance as a fraction of the height")
    ap.add_argument("--ao-samples", type=int, default=32)
    ap.add_argument("--ao-size", type=int, default=2048, help="AO is baked at most this size, then scaled up")
    ap.add_argument("--ao-distance", type=float, default=0.12, help="AO distance as a fraction of the height")
    ap.add_argument("--clusters", type=int, default=12)
    ap.add_argument("--fix-blue", choices=("auto", "on", "off"), default="auto")
    ap.add_argument("--delight", type=float, default=0.6, help="share of the fitted painted shading to remove")
    ap.add_argument("--glb-size", type=int, default=None, help="texture size inside the glb (default first --also)")
    ap.add_argument("--keep-high", action="store_true", help="keep <NAME>_high in the textured blend")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--check-size", type=int, default=480)
    ap.add_argument("--check-samples", type=int, default=16)
    ap.add_argument("--no-checks", action="store_true")
    a = ap.parse_args(common.argv())

    name = a.name.lower(); NAME = a.name.upper()
    out = pathlib.Path(a.out) if a.out else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    tex_dir = out / "textures"; tex_dir.mkdir(exist_ok=True)
    chk_dir = out / "checks"; chk_dir.mkdir(exist_ok=True)
    tmp = pathlib.Path("/tmp/prod/stage2") / name; tmp.mkdir(parents=True, exist_ok=True)
    S = a.size
    also = [s for s in a.also if s != S]
    rep = dict(stage="texture", name=name, input=str(pathlib.Path(a.inp).resolve()), standin=a.standin,
               size=S, also=also, args=vars(a))

    # ---- load ----
    if a.standin:
        body, high = build_standin(a.inp, NAME, a.height, a.faces)
    else:
        common.load(a.inp)
        body, high = bpy.data.objects.get(f"{NAME}_body"), bpy.data.objects.get(f"{NAME}_high")
        if body is None or high is None:
            raise SystemExit(f"need {NAME}_body and {NAME}_high in {a.inp}")
    for o in (body, high):
        make_visible(o)
    high.hide_set(True)                      # out of edit mode and the UV operators while the body is unwrapped
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    lo, hi = common.bbox([body])
    height = hi.z - lo.z
    rep["body_before"] = common.stats(body)
    rep["high"] = dict(faces=len(high.data.polygons), verts=len(high.data.vertices))
    rep["height_m"] = round(height, 3)
    log(f"body {rep['body_before']['faces']} faces (quads {rep['body_before']['quad_ratio']}), "
        f"high {rep['high']['faces']} faces, height {height:.3f} m")
    select_only([body], body)
    bpy.ops.object.shade_smooth()

    # ---- UVs ----
    margin = a.margin_px / min([S] + also)
    t = time.time()
    rep["uv_method"] = unwrap(body, a.angle, margin, a.head_scale, height, a.keep_uv)
    rep["uv"], _, _ = uv_stats(body, [S] + also, height)
    rep["uv"]["margin_fraction"] = round(margin, 5)
    rep["uv"]["seconds"] = round(time.time() - t, 1)
    log("uv", rep["uv"])

    # ---- bakes ----
    make_visible(high)
    prepare_high(high)
    mixes = [n for m in high.data.materials if m for n in m.node_tree.nodes if n.type == "MIX_SHADER"]
    baker = Baker(body, high, a.extrusion * height, a.ray * height, a.threads)
    aux = aux_bake(baker, body, S)
    cov = aux["pos"][..., 3] > 0.5
    pos = aux["pos"][..., :3]; nrm = aux["nrm"][..., :3]
    del aux
    pos = pushpull(pos, cov); nrm = pushpull(nrm, cov)
    rep["uv"]["coverage_raster"] = round(float(cov.mean()), 4)

    def bake_sel(kind, label, cs, samples=1, size=S, mix_fac=None):
        if mix_fac is not None:
            for m in mixes:
                m.inputs[0].default_value = mix_fac
        img = new_img(f"{name}_{label}_raw", size, cs)
        arr = baker.run(kind, img, samples=samples, label=label)
        bpy.data.images.remove(img)
        return arr

    miss = {}
    bc = bake_sel("EMIT", "base_colour", "sRGB", mix_fac=0.0)
    mr = bake_sel("EMIT", "src_metal_rough", "Non-Color", mix_fac=1.0)
    nm = bake_sel("NORMAL", "normal", "Non-Color")
    bpy.context.scene.world.light_settings.distance = a.ao_distance * height
    ao_size = min(S, a.ao_size)
    ao = bake_sel("AO", "ao", "Non-Color", samples=a.ao_samples, size=ao_size)
    ao_cov = cov if ao_size == S else (cov.reshape(ao_size, S // ao_size, ao_size, S // ao_size).mean((1, 3)) > 0.5)
    for key, arr, c in (("base_colour", bc, cov), ("metal_rough", mr, cov), ("normal", nm, cov), ("ao", ao, ao_cov)):
        valid = arr[..., 3] > 0.5
        miss[key] = round(float((c & ~valid).sum() / max(c.sum(), 1)), 5)
    rep["bake"] = dict(seconds=baker.times, cage_extrusion_m=round(a.extrusion * height, 4),
                       max_ray_m=round(a.ray * height, 4), ao_size=ao_size, ao_samples=a.ao_samples,
                       missed_ray_share=miss)
    log("missed ray share", miss)
    for k, v in miss.items():
        if v > 0.02:
            warn(f"{k}: {v:.1%} of covered texels got no hit (cage or ray too short, or the body sticks out)")
    bc = pushpull(bc[..., :3], bc[..., 3] > 0.5)
    mr = pushpull(mr[..., :3], mr[..., 3] > 0.5)
    nm = pushpull(nm[..., :3], nm[..., 3] > 0.5)
    ao = pushpull(ao[..., :1], ao[..., 3] > 0.5)[..., 0]
    ao = np.clip(resize_smooth(ao, S), 0, 1)

    # ---- clean-up ----
    t = time.time()
    rep["blue_fix"] = fix_blue(bc, cov, a.fix_blue)
    radius = max(2, S // 512)
    cmap, rep["masks"] = material_masks(bc, mr, cov, pos, height, a.clusters, radius)
    metal, rough = metal_rough(cmap, mr, ao, radius)
    bc_out, rep["delight"] = delight(bc, ao, nrm[..., 2], cmap, cov, a.delight)
    rep["metal_share_after"] = round(float((metal[cov] > 0.5).mean()), 4)
    rep["metal_share_before"] = round(float((mr[..., 2][cov] > 0.5).mean()), 4)
    rep["cleanup_seconds"] = round(time.time() - t, 1)
    log("masks", rep["masks"]["class_share"], "delight", rep["delight"])
    orm = np.stack([ao, rough, metal], -1)
    mask_rgb = np.array([COLOR[c] for c in CLASSES], np.float32)[cmap]
    mask_rgb[~cov] = 0

    # ---- write textures ----
    paths = {}
    for key, arr, cs in (("BC", bc_out, "sRGB"), ("N", nm, "Non-Color"), ("ORM", orm, "Non-Color")):
        paths[key] = save_png(arr, tex_dir / f"{name}_{key}.png", cs)
        for s in also:
            paths[f"{key}_{s}"] = save_png(arr, tex_dir / f"{name}_{key}_{s // 1024}k.png" if s >= 1024 else tex_dir / f"{name}_{key}_{s}.png", cs, size=s)
    paths["mask"] = save_png(mask_rgb, tex_dir / f"{name}_mask.png", "sRGB", size=min(S, 2048))
    rep["textures"] = {k: str(v) for k, v in paths.items()}
    tag = common.no_overwrite(out / f"{name}_textured.blend").stem      # name_textured or name_textured_v2 ...
    maps_jpg = chk_dir / f"{tag}_maps.jpg"
    map_sheet([bc_out, nm, orm, mask_rgb], ["BC", "N", "ORM", "mask"], maps_jpg, tmp)
    del bc, mr, pos

    # ---- material, LODs ----
    mat, nodes = build_material(NAME, paths)
    body.data.materials.clear(); body.data.materials.append(mat)
    bpy.data.materials.remove(baker.mat)
    lods = []
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.startswith(f"{NAME}_body_LOD"):
            make_visible(o)
            while o.data.uv_layers:
                o.data.uv_layers.remove(o.data.uv_layers[0])
            o.data.uv_layers.new(name="UVMap")
            dt = o.modifiers.new("uv_from_LOD0", "DATA_TRANSFER")
            dt.object = body; dt.use_loop_data = True; dt.data_types_loops = {"UV"}
            dt.loop_mapping = "POLYINTERP_NEAREST"
            select_only([o], o)
            bpy.ops.object.modifier_apply(modifier=dt.name)
            o.data.materials.clear(); o.data.materials.append(mat)
            lods.append(o.name)
    rep["lods_uv_transferred"] = lods
    if not a.keep_high:
        hm, hmats = high.data, [m for m in high.data.materials if m]
        bpy.data.objects.remove(high)
        bpy.data.meshes.remove(hm)
        for m in hmats:                                      # the TRELLIS material and its two 4K images go too
            if m.users == 0:
                bpy.data.materials.remove(m)
        for img in list(bpy.data.images):
            if img.users == 0:
                bpy.data.images.remove(img)
    else:
        high.hide_set(True); high.hide_render = True
    rep["body"] = common.stats(body)

    # ---- blend ----
    blend = common.no_overwrite(out / f"{name}_textured.blend")
    for img in bpy.data.images:
        if img.filepath and not img.packed_file:
            img.filepath = bpy.path.relpath(bpy.path.abspath(img.filepath), start=str(blend.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, relative_remap=False)
    log("saved", blend)
    rep["blend"] = str(blend)

    # ---- glb (smaller texture set swapped in) ----
    gs = a.glb_size or (also[0] if also else S)
    if gs != S:
        for key, n in nodes.items():
            n.image = bpy.data.images.load(str(paths[f"{key}_{gs}"]), check_existing=True)
            n.image.colorspace_settings.name = "sRGB" if key == "BC" else "Non-Color"
    glb = common.export_glb(out / f"{name}_textured.glb", [body])
    rep["glb"] = str(glb); rep["glb_texture_size"] = gs
    rep["glb_mb"] = round(glb.stat().st_size / 1e6, 1)
    if gs != S:
        for key, n in nodes.items():
            n.image = bpy.data.images.load(str(paths[key]), check_existing=True)

    # ---- checks ----
    if not a.no_checks:
        pngs = render_checks(body, str(chk_dir / blend.stem), a.check_size, a.check_samples, height, a.threads)
        rep["checks"] = pngs + [str(common.contact_sheet(pngs, chk_dir / f"{blend.stem}_sheet.jpg", cols=len(pngs))),
                                str(maps_jpg)]
    rep["warnings"] = LOG
    rep["seconds_total"] = round(time.time() - T0, 1)
    common.report(common.no_overwrite(out / f"{name}_textured.json"), rep)
    (out / "STAGE2_DONE").write_text(f"{blend}\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    log("done", blend)


if __name__ == "__main__":
    main()
