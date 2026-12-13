"""Production QA for any stage output (.blend or .glb): numbers, contract checks and a turntable contact sheet.

  python3 -I qa.py FILE.(blend|glb) NAME [--out DIR] [--max-influences 4] [--kind auto|character|prop]
                   [--views 8] [--size 320] [--no-render] [--tag PREFIX]

  FILE   any pipeline output (<name>_retopo/_textured/_rigged/_face/_anim/_prop .blend or .glb) or an older asset
         such as studio/cast/karna/model/rig/karna_hero_v4.blend (read only, never saved).
  NAME   asset id: lower case for the files, upper case for the contract object names (<NAME>_body, <NAME>_rig).

Per mesh (visible meshes; UCX_ hulls, WGT- widgets and the hidden <NAME>_high bake source are left out):
  verts, faces, triangles, quad ratio, n-gons, boundary edges, non-manifold edges (3+ faces), loose verts,
  degenerate faces, loose parts; UV layers, UV overlap (share of covered texels hit by two or more triangles,
  rasterised at 1024 px), UV area distortion (share of the surface whose texel density is more than 2x off the
  mesh average), texel density (px per metre at the largest texture bound to the mesh), UVs outside 0-1;
  textures per material (size, packed or file, missing); shape keys; skinning (armature modifier, vertices with
  no deform weight, influences per vertex, weights that do not add up to 1).
Per armature: bones, deform bones, Rigify contract bones (characters), object scale.
Per file: actions with frame ranges, unit scale, transforms not applied, bounding box, base at z = 0, centred
  in X/Y, a character's left on +X (DEF-upper_arm.L) and facing -Y (DEF-foot.L points to -Y), contract names.

Hard failures (exit code 1): no mesh, NaN coordinates, missing texture images, a textured mesh without UVs,
  skinned vertices without any deform weight, more influences than --max-influences (only when given), unit
  scale not 1, a character facing +Y or mirrored. Everything else is a warning.

Writes OUT/qa/<name>_qa.json and OUT/qa/<name>_qa_sheet.jpg (Cycles CPU turntable, subdivision off, frame 1).
OUT defaults to /mnt/project-files/production_assets/<name>/.
"""
import argparse, math, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import numpy as np
from mathutils import Vector

import common

T0 = time.time()
RIGIFY_DEF = ["DEF-spine", "DEF-spine.001", "DEF-spine.003", "DEF-spine.006", "DEF-upper_arm.L", "DEF-forearm.L",
              "DEF-hand.L", "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-upper_arm.R", "DEF-thigh.R"]
RIGIFY_CTRL = ["torso", "hips", "chest", "head", "neck", "upper_arm_fk.L", "hand_ik.L", "foot_ik.L", "upper_arm_parent.L"]


def log(*a):
    print(f"[qa {time.time() - T0:6.1f}s]", *a, flush=True)


def arr(coll, attr, n, width, dtype=np.float64):
    a = np.empty(n * width, dtype)
    coll.foreach_get(attr, a)
    return a.reshape(n, width) if width > 1 else a


def loose_parts(me):
    n = len(me.vertices)
    if not len(me.edges):
        return np.arange(n)
    e = arr(me.edges, "vertices", len(me.edges), 2, np.int64)
    lab = np.arange(n)
    while True:
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], m); np.minimum.at(new, e[:, 1], m)
        for _ in range(4):
            new = new[new]
        if (new == lab).all():
            break
        lab = new
    return np.unique(lab, return_inverse=True)[1]


def raster_overlap(tri_uv, res=1024):
    """share of covered texels that two or more UV triangles cover (pixel-centre test, grouped by bbox size)"""
    cnt = np.zeros((res, res), np.int32)
    if not len(tri_uv):
        return 0.0, 0.0
    p = (tri_uv - np.floor(tri_uv.min(1))[:, None, :]) * res         # a triangle outside 0-1 counts in its own tile
    lo = np.floor(p.min(1) - 0.5).astype(int); hi = np.ceil(p.max(1) - 0.5).astype(int)
    span = np.maximum(hi - lo + 1, 1).max(1)
    k = 1
    while True:
        sel = np.nonzero((span <= k) & (span > k // 2 if k > 1 else span <= 1))[0]
        for c0 in range(0, len(sel), max(1, 3_000_000 // (k * k))):
            idx = sel[c0:c0 + max(1, 3_000_000 // (k * k))]
            a, b, c = p[idx, 0], p[idx, 1], p[idx, 2]
            ox, oy = np.meshgrid(np.arange(k), np.arange(k))
            px = lo[idx, 0][:, None, None] + ox[None] + 0.5
            py = lo[idx, 1][:, None, None] + oy[None] + 0.5
            def edge(p0, p1):
                return (p1[:, 0, None, None] - p0[:, 0, None, None]) * (py - p0[:, 1, None, None]) - \
                       (p1[:, 1, None, None] - p0[:, 1, None, None]) * (px - p0[:, 0, None, None])
            e0, e1, e2 = edge(a, b), edge(b, c), edge(c, a)
            inside = ((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) | ((e0 <= 0) & (e1 <= 0) & (e2 <= 0))
            area = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]))
            inside &= (area > 1e-12)[:, None, None]
            xi = px.astype(int); yi = py.astype(int)
            ok = inside & (xi >= 0) & (xi < res) & (yi >= 0) & (yi < res)
            np.add.at(cnt, (yi[ok], xi[ok]), 1)
        if k >= span.max():
            break
        k *= 2
    cov = (cnt > 0).sum()
    return float((cnt > 1).sum() / max(cov, 1)), float(cov / res / res)


def material_textures(mats):
    out, missing = [], []
    for m in mats:
        if not (m and m.node_tree):
            continue
        for n in m.node_tree.nodes:
            if n.type != "TEX_IMAGE":
                continue
            im = n.image
            if im is None:
                missing.append(f"{m.name}:{n.name} (no image)")
                continue
            src = "packed" if im.packed_file else (bpy.path.abspath(im.filepath) if im.filepath else "generated")
            exists = bool(im.packed_file) or (im.source == "GENERATED") or (im.filepath and pathlib.Path(bpy.path.abspath(im.filepath)).exists())
            w, h = im.size[:]
            rec = dict(material=m.name, image=im.name, size=[w, h], source=src, colorspace=im.colorspace_settings.name)
            if not exists or (w == 0 and im.source != "GENERATED"):
                missing.append(f"{m.name}:{im.name} ({src})")
                rec["missing"] = True
            out.append(rec)
    return out, missing


def mesh_report(o, max_inf, hard, warn):
    me = o.data
    nv, nf = len(me.vertices), len(me.polygons)
    co = arr(me.vertices, "co", nv, 3)
    r = dict(object=o.name, verts=nv, faces=nf)
    if np.isnan(co).any():
        hard.append(f"{o.name}: NaN vertex coordinates")
    sizes = arr(me.polygons, "loop_total", nf, 1, np.int64) if nf else np.zeros(0, np.int64)
    r["tris"] = int((sizes - 2).sum()); r["quad_ratio"] = round(float((sizes == 4).mean()) if nf else 0, 3)
    r["ngons"] = int((sizes > 4).sum())
    # topology
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tv = arr(me.loop_triangles, "vertices", nt, 3, np.int64)
    if nf:                                                          # count faces per edge from the polygons' edges
        fe = arr(me.loops, "edge_index", len(me.loops), 1, np.int64)
        use = np.bincount(fe, minlength=len(me.edges))
        r["boundary_edges"] = int((use == 1).sum()); r["non_manifold_edges"] = int((use > 2).sum())
        r["wire_edges"] = int((use == 0).sum())
    used = np.zeros(nv, bool)
    if len(me.edges):
        used[arr(me.edges, "vertices", len(me.edges), 2, np.int64).ravel()] = True
    r["loose_verts"] = int((~used).sum())
    a3 = np.linalg.norm(np.cross(co[tv[:, 1]] - co[tv[:, 0]], co[tv[:, 2]] - co[tv[:, 0]]), axis=1) / 2
    r["degenerate_tris"] = int((a3 < 1e-12).sum())
    r["loose_parts"] = int(loose_parts(me).max() + 1) if nv else 0
    r["surface_m2"] = round(float(a3.sum()), 4)
    # textures
    tex, missing = material_textures(me.materials)
    r["materials"] = [m.name for m in me.materials if m]
    r["textures"] = tex
    for m in missing:
        hard.append(f"{o.name}: missing texture {m}")
    maxpx = max([max(t["size"]) for t in tex if not t.get("missing")] or [0])
    # UVs
    r["uv_layers"] = [u.name for u in me.uv_layers]
    if not me.uv_layers:
        (hard if tex else warn).append(f"{o.name}: no UV layer" + (" on a textured mesh" if tex else ""))
    else:
        uvl = me.uv_layers.active or me.uv_layers[0]
        uv = arr(uvl.data, "uv", len(me.loops), 2)
        tl = arr(me.loop_triangles, "loops", nt, 3, np.int64)
        tuv = uv[tl]
        r["uv_outside_0_1_share"] = round(float(((uv < -1e-4) | (uv > 1 + 1e-4)).any(1).mean()), 4)
        au = np.abs((tuv[:, 1, 0] - tuv[:, 0, 0]) * (tuv[:, 2, 1] - tuv[:, 0, 1]) -
                    (tuv[:, 1, 1] - tuv[:, 0, 1]) * (tuv[:, 2, 0] - tuv[:, 0, 0])) / 2
        ok = (a3 > 1e-12)
        lr = np.log2(np.maximum(au[ok], 1e-15) / a3[ok])            # texel density per triangle (log2 uv/m2)
        w = a3[ok] / a3[ok].sum() if ok.any() else a3[ok]
        if ok.any():                                                # centre on the area-weighted median, so a few
            srt = np.argsort(lr)                                    # slivers do not move the reference
            med = lr[srt][np.searchsorted(np.cumsum(w[srt]), 0.5)]
        else:
            med = 0.0
        R = 2.0 ** med
        d = lr - med
        r["uv_area_used"] = round(float(au.sum()), 4)
        r["uv_distortion_share_2x"] = round(float(w[np.abs(d) > 1].sum()), 4)
        r["uv_zero_area_tris"] = int((au < 1e-12).sum())
        if ok.any():
            r["uv_density_log2_p10_p90"] = [round(float(np.percentile(d, 10)), 2), round(float(np.percentile(d, 90)), 2)]
        t = time.time()
        ov, cov = raster_overlap(tuv)
        r["uv_overlap_share"] = round(ov, 4); r["uv_coverage_1024"] = round(cov, 4)
        log(o.name, "uv overlap", round(ov, 4), f"{time.time() - t:.1f}s")
        if maxpx:
            r["texel_density_px_per_m"] = round(math.sqrt(R) * maxpx, 1)
        if ov > 0.05:
            warn.append(f"{o.name}: {ov:.1%} of the UV texels overlap (mirrored or stacked islands bake wrong)")
        if r["uv_distortion_share_2x"] > 0.15:
            warn.append(f"{o.name}: {r['uv_distortion_share_2x']:.0%} of the surface has texel density 2x off the mean")
    # shape keys
    if me.shape_keys:
        r["shape_keys"] = [k.name for k in me.shape_keys.key_blocks]
    # skinning
    mods = [m for m in o.modifiers if m.type == "ARMATURE" and m.object]
    if mods:
        rig = mods[0].object
        deform = {b.name for b in rig.data.bones if b.use_deform}
        gidx = {g.index: g.name for g in o.vertex_groups if g.name in deform}
        cnt = np.zeros(nv, np.int32); tot = np.zeros(nv)
        for v in me.vertices:
            n = 0; s = 0.0
            for g in v.groups:
                if g.group in gidx and g.weight > 1e-4:
                    n += 1; s += g.weight
            cnt[v.index] = n; tot[v.index] = s
        r["skin"] = dict(armature=rig.name, deform_groups=len(gidx), unweighted_verts=int((cnt == 0).sum()),
                         max_influences=int(cnt.max()) if nv else 0,
                         influence_histogram={int(k): int(v) for k, v in zip(*np.unique(cnt, return_counts=True))},
                         not_normalised_verts=int(((np.abs(tot - 1) > 0.01) & (cnt > 0)).sum()),
                         over_4=int((cnt > 4).sum()))
        if r["skin"]["unweighted_verts"]:
            hard.append(f"{o.name}: {r['skin']['unweighted_verts']} vertices have no deform weight")
        if max_inf and r["skin"]["max_influences"] > max_inf:
            hard.append(f"{o.name}: {int((cnt > max_inf).sum())} vertices have more than {max_inf} influences")
        elif r["skin"]["over_4"]:
            warn.append(f"{o.name}: {r['skin']['over_4']} vertices have more than 4 influences (game engines cap at 4)")
    elif o.parent and o.parent.type == "ARMATURE" and o.parent_type == "BONE":
        r["skin"] = dict(parented_to_bone=f"{o.parent.name}:{o.parent_bone}")
    if o.parent is None and (any(abs(s - 1) > 1e-4 for s in o.scale) or any(abs(x) > 1e-4 for x in o.rotation_euler)):
        warn.append(f"{o.name}: object scale/rotation not applied ({tuple(round(s, 3) for s in o.scale)})")
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file"); ap.add_argument("name")
    ap.add_argument("--out"); ap.add_argument("--max-influences", type=int)
    ap.add_argument("--kind", default="auto", choices=("auto", "character", "prop"))
    ap.add_argument("--views", type=int, default=8); ap.add_argument("--size", type=int, default=320)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--tag", help="object prefix if it differs from NAME (karna_hero_v4 uses KARNA)")
    a = ap.parse_args(common.argv())
    name, ident = a.name.lower(), (a.tag or a.name).upper()
    out = pathlib.Path(a.out) if a.out else common.OUT_ROOT / name
    qdir = out / "qa"; qdir.mkdir(parents=True, exist_ok=True)
    hard, warn = [], []
    src = pathlib.Path(a.file).resolve()
    common.load(src)
    sc = bpy.context.scene
    sc.frame_set(sc.frame_start)
    def skip(o):
        return o.name.startswith(("UCX_", "WGT")) or o.name.endswith("_high") or not o.visible_get() or o.hide_render
    meshes = [o for o in sc.objects if o.type == "MESH" and not skip(o)]
    arms = [o for o in sc.objects if o.type == "ARMATURE"]
    rep = dict(stage="qa", name=name, file=str(src))
    if not meshes:
        hard.append("no visible mesh")
    kind = a.kind
    if kind == "auto":
        kind = "character" if any("DEF-spine" in r.data.bones for r in arms) else "prop"
    rep["kind"] = kind
    us = sc.unit_settings
    rep["units"] = dict(system=us.system, scale_length=us.scale_length)
    if abs(us.scale_length - 1) > 1e-6:
        hard.append(f"unit scale is {us.scale_length}, not 1")
    rep["meshes"] = [mesh_report(o, a.max_influences, hard, warn) for o in meshes]
    rep["totals"] = dict(verts=sum(m["verts"] for m in rep["meshes"]), tris=sum(m["tris"] for m in rep["meshes"]),
                         meshes=len(meshes))
    # armatures
    rep["armatures"] = []
    for r in arms:
        bones = r.data.bones
        d = dict(object=r.name, bones=len(bones), deform=sum(b.use_deform for b in bones),
                 scale=[round(s, 4) for s in r.scale])
        if r.name.lower().startswith("metarig") or ("DEF-spine" not in bones and "metarig" in r.name.lower()):
            d["note"] = "Rigify metarig (template), not checked"
        elif kind == "character":
            d["missing_rigify_def"] = [b for b in RIGIFY_DEF if b not in bones]
            d["missing_rigify_controls"] = [b for b in RIGIFY_CTRL if b not in bones]
            if d["missing_rigify_def"] or d["missing_rigify_controls"]:
                warn.append(f"{r.name}: contract bones missing {d['missing_rigify_def'] + d['missing_rigify_controls']}")
        else:
            d["bone_names"] = [b.name for b in bones][:60]
        if any(abs(s - 1) > 1e-4 for s in r.scale):
            warn.append(f"{r.name}: armature object scale {tuple(round(s, 3) for s in r.scale)}")
        rep["armatures"].append(d)
    # actions
    rep["actions"] = []
    for act in bpy.data.actions:
        fr = act.frame_range
        rep["actions"].append(dict(name=act.name, frames=[int(fr[0]), int(fr[1])], users=act.users))
    # scale and axes
    if meshes:
        bpy.context.view_layer.update()
        lo, hi = common.bbox(meshes)
        ext = hi - lo
        rep["bbox_m"] = [[round(x, 3) for x in lo], [round(x, 3) for x in hi]]
        rep["size_m"] = [round(x, 3) for x in ext]
        cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
        rep["base_z"] = round(lo.z, 4)
        if kind == "character":
            if abs(lo.z) > 0.03:
                warn.append(f"feet not at z = 0 (lowest point {lo.z:.3f} m)")
            if not 0.4 < ext.z < 3.5:
                warn.append(f"character height {ext.z:.2f} m looks wrong for metres")
            if abs(cx) > 0.1 or abs(cy) > 0.15:
                warn.append(f"character not centred on the origin (x {cx:.2f}, y {cy:.2f})")
            rig = next((r for r in arms if "DEF-spine" in r.data.bones), None)
            if rig:
                B = rig.data.bones; M = rig.matrix_world
                ax = {}
                if "DEF-upper_arm.L" in B:
                    ax["left_arm_x"] = round((M @ B["DEF-upper_arm.L"].head_local).x, 3)
                    if ax["left_arm_x"] < 0:
                        hard.append("character's left arm is on -X (contract: left is +X)")
                foot = "DEF-foot.L" if "DEF-foot.L" in B else ("DEF-toe.L" if "DEF-toe.L" in B else None)
                if foot:
                    dy = (M @ B[foot].tail_local - M @ B[foot].head_local).y
                    ax["foot_dir_y"] = round(dy, 3)
                    if dy > 0:
                        hard.append("character faces +Y (contract: faces -Y)")
                rep["axes"] = ax
        else:
            if lo.z < -0.02 and not any(b.name in ("grip",) for r in arms for b in r.data.bones):
                warn.append(f"base below z = 0 ({lo.z:.3f} m)")
        names = {o.name for o in sc.objects}
        part = "_body" if kind == "character" else "_mesh"
        if not a.tag and f"{ident}{part}" not in names:              # older files: find the prefix they use
            found = sorted(n[:-len(part)] for n in names if n.endswith(part))
            if len(found) == 1:
                ident = found[0]; rep["tag_detected"] = ident
        want = [f"{ident}_body" if kind == "character" else f"{ident}_mesh"] + ([f"{ident}_rig"] if arms else [])
        rep["contract_names_missing"] = [n for n in want if n not in names]
        if rep["contract_names_missing"]:
            warn.append(f"contract object names missing: {rep['contract_names_missing']}")
    # turntable sheet
    if not a.no_render and meshes:
        t = time.time()
        from props import render_views
        for o in sc.objects:
            for m in getattr(o, "modifiers", []):
                if m.type in ("SUBSURF", "MULTIRES"):
                    m.show_render = False
            if o.type == "MESH" and skip(o):
                o.hide_render = True
            if o.type not in ("MESH",):
                o.hide_render = True
        angs = [int(360 * i / a.views) for i in range(a.views)]
        shots = render_views(meshes, str(qdir / f"{name}_qa_turn"), angs, size=a.size, samples=8, elev=0.12)
        sheet = common.contact_sheet(shots, common.no_overwrite(qdir / f"{name}_qa_sheet.jpg"), cols=min(4, a.views))
        for p in shots:
            pathlib.Path(p).unlink(missing_ok=True)
        rep["sheet"] = str(sheet)
        rep["render_s"] = round(time.time() - t, 1)
    rep["hard_failures"] = hard
    rep["warnings"] = warn
    rep["pass"] = not hard
    rep["seconds"] = round(time.time() - T0, 1)
    path = common.no_overwrite(qdir / f"{name}_qa.json")
    common.report(path, rep)
    log("PASS" if not hard else "FAIL", f"{len(hard)} hard failures, {len(warn)} warnings ->", path)
    for h in hard:
        log("  HARD", h)
    for w in warn:
        log("  warn", w)
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
