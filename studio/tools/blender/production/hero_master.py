"""Production master for a hero: refine an existing face-rigged hero into one final file. Free, cloud Blender 5.3.

Varsha (12 Dec 2026) asked for the EXISTING models to be refined to production quality, not for new ones. This takes a
hero that already has the body rig and the stage-4 face rig (`<name>_face.blend` = cast/<hero>/model/rig/*_hero_v*.blend
plus face_rig.py's 77 face keys) and turns it into one master file:

1. Hands. TRELLIS made each hand one lump with fused fingers, so a fist only bent the lump. The finger bones are re-fitted
   (knuckles kept, fingers fanned a little and given a relaxed curl, anatomical lengths, Z toward the palm so +X curls)
   and the rig is regenerated from its metarig into the same object. The lump is cut off inside the bracer; the TRELLIS
   palm and thumb are kept, new fingers (elliptic sections, knuckle and pad bulges, tapered tips, webs between the
   finger roots) are lofted along the new bones, and the union is voxel remeshed and smoothed into one watertight hand.
   Weights: each finger segment rides its own bone with soft blends across the joints, the palm rides the hand and palm
   bones, the wrist blends into the forearm under the bracer (at most 4 influences). The colour and metal/rough maps
   are baked from the old lump (so the hand keeps its painted texture), the skin tone is matched to the forearm, nails
   are painted in, and the hands join the body mesh with the body's own skin material (a copy using the hand maps).
2. Dhoti. In a deep lunge the cloth between the legs was pulled by near-binary left/right weights and tore into a
   few edges stretched 10-100x. Now the leg share of every vertex between the legs is split left/right by a harmonic
   field over the mesh (fixed on the outer half of each leg, smooth across whatever cloth bridges the legs, so separate
   trouser legs stay separate and fused cloth spreads its stretch evenly), plus a skirt helper chain (DEF-dhoti,
   DEF-dhoti.001) that stretches from the hip centre to the knee midpoint and on to the ankle midpoint. A Corrective
   Smooth modifier on the cloth relaxes what remains (Blender only; the helper bones and weights export to glTF).
3. Detail. A tangent-space normal map is baked onto the body from the full-detail TRELLIS mesh that lines up with it
   (the body was decimated from it about 8:1). Candidates are checked by surface distance; one that does not line up
   (median above 1 mm) is skipped and reported. The head keeps its geometry and all face shape keys untouched.
4. Animation. anim_library.py's main() is called on the refined file (not copied), so the master carries the body rig,
   the face emotions and all 38 clips (one Action each, NLA reel).
5. Checks. A before/after sheet (the original hero vs the master: fist, bow grip, a lunge, a face close-up, surface
   detail), an MP4 of bow_draw plus emote_rage at 480 px, numbers in the report, and qa.py on the master.

  python3 -I hero_master.py FACE.blend NAME [--before HERO.blend] [--high GLB ...] [--out DIR]
                            [--stage all|geo|anim|checks] [--geo GEO.blend] [--master MASTER.blend]

  FACE.blend  the stage-4 face rig output, e.g. /mnt/project-files/production_assets/karna/karna_face.blend
  NAME        asset id (KARNA): objects <NAME>_body, <NAME>_head, <NAME>_rig; files in lower case
  --before    the hero file for the "before" row (default: cast/<name>/model/rig/<name>_hero_v4.blend, else FACE.blend)
  --high      TRELLIS mesh(es) to bake detail from (default: <name>_front_v3_1536_s2.glb then <name>_web_front_1536.glb
              from cast/<name>/model/trellis_out/; the first that lines up is used)
  --stage     run one part only (geo writes the scratch geo file, anim needs --geo, checks needs --master)

Outputs (OUT = /mnt/project-files/production_assets/<name>/, never over an existing file, never into git):
  OUT/<name>_master.blend   body + hands + dhoti helpers + normal map, Rigify rig, 77 face keys, every clip
  OUT/<name>_master.glb     DEF skeleton, body and head with PBR maps (base colour, metal/rough, normal), morph targets,
                            every clip as a glTF animation
  OUT/<name>_master.json    report: what changed, measured numbers, clip list, timings
  OUT/textures/<name>_master_{body_N,hands_BC,hands_MR}.png
  OUT/checks/<name>_master_before_after.jpg, OUT/checks/<name>_master_bow_rage.mp4, OUT/qa/<name>_master_qa.*
Scratch: /tmp/prod/master/<name>/ (geo file, anim_library's own outputs, render frames).
"""
import json, math, os, pathlib, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import bpy
import addon_utils
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import common

REPO = HERE.parents[3]
T0 = time.time()
FINGERS = ["f_index", "f_middle", "f_ring", "f_pinky"]
FAN = {"f_index": -5.0, "f_middle": -1.0, "f_ring": 2.5, "f_pinky": 7.0}          # degrees toward the pinky side
REST_CURL = (6.0, 9.0, 7.0)                                                          # relaxed bend per joint, degrees
KNUCKLE_SPAN = 0.84                                                                  # share of the knuckle row width kept
LEN_K = {"f_index": 0.93, "f_middle": 1.0, "f_ring": 0.96, "f_pinky": 0.76}        # finger length / middle finger
SEG_FR = (0.45, 0.30, 0.25)                                                          # proximal, middle, distal phalanx
HALF_W = {"f_index": 0.0098, "f_middle": 0.0101, "f_ring": 0.0094, "f_pinky": 0.0081}   # at the knuckle, 0.104 m palm
VOXEL = 0.0013
DHOTI_FIX = 0.01                                                                     # leg owns the cloth past its centre + this (m)
DHOTI_HELPER = 0.55                                                                  # skirt helper share at the middle of a bridge
THUMB_TUCK = -0.25                                                                   # thumb curl plane: share toward the back of the hand
HAND_DECIMATE = 0.4                                                                  # remeshed hand faces kept
THREADS = int(os.environ.get("MASTER_THREADS", "3"))


def log(*a):
    print(f"[master {time.time() - T0:7.1f}s]", *a, flush=True)


def select_only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def vco(o, world=True):
    n = len(o.data.vertices); a = np.empty(n * 3, np.float64); o.data.vertices.foreach_get("co", a); a = a.reshape(n, 3)
    if world:
        M = np.array(o.matrix_world); a = a @ M[:3, :3].T + M[:3, 3]
    return a


def edges_of(me):
    e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); return e.reshape(-1, 2)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


def poly_dist(p, pts):
    return np.min([seg_dist(p, pts[i], pts[i + 1])[0] for i in range(len(pts) - 1)], axis=0)


def point_attr(o, name):
    a = o.data.attributes.get(name)
    if a is None:
        return np.zeros(len(o.data.vertices))
    if a.domain == "POINT":
        v = np.empty(len(o.data.vertices)); a.data.foreach_get("value", v); return v
    return np.zeros(len(o.data.vertices))


def get_weights(o, names):
    """dense (verts x names) weight matrix for the named groups"""
    idx = {o.vertex_groups[n].index: i for i, n in enumerate(names) if n in o.vertex_groups}
    W = np.zeros((len(o.data.vertices), len(names)), np.float32)
    for v in o.data.vertices:
        for g in v.groups:
            j = idx.get(g.group)
            if j is not None:
                W[v.index, j] = g.weight
    return W


def set_weights(o, verts, names, W, clear=()):
    """write rows of W (len(verts) x names) into groups; groups in `clear` lose these verts first"""
    vl = [int(v) for v in verts]
    for n in set(clear) | set(names):
        g = o.vertex_groups.get(n)
        if g is not None:
            g.remove(vl)
    for j, n in enumerate(names):
        g = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        col = W[:, j]
        for k in np.nonzero(col > 0.002)[0]:
            g.add([vl[k]], float(col[k]), "REPLACE")


def prune(W, k=4):
    """keep the k largest weights per row, renormalised"""
    if W.shape[1] > k:
        cut = np.sort(W, axis=1)[:, -k][:, None]
        W = np.where(W >= cut, W, 0)
    s = W.sum(1, keepdims=True)
    return np.where(s > 1e-8, W / np.maximum(s, 1e-8), 0)


def all_deform_names(o):
    return [g.name for g in o.vertex_groups]


# ==== 1a. finger bones: re-fit and regenerate =================================================================================
def refit_fingers(rig, meta):
    """returns per side: old chains (fitted to the lump), new chains, hand frame"""
    addon_utils.enable("rigify", default_set=True)
    B = rig.data.bones
    info = {}
    for side, sx in (("L", 1), ("R", -1)):
        org = lambda n, end=0: np.array((B[f"ORG-{n}.{side}"].head_local, B[f"ORG-{n}.{side}"].tail_local)[end])
        old = {f: np.array([org(f"{f}.01"), org(f"{f}.02"), org(f"{f}.03"), org(f"{f}.03", 1)]) for f in FINGERS + ["thumb"]}
        w = np.array(B[f"DEF-hand.{side}"].head_local)
        K = {f: old[f][0] for f in FINGERS}
        kc = sum(K.values()) / 4
        hy = kc - w; plen = float(np.linalg.norm(hy)); hy /= plen
        palm = np.array([-sx, 0.0, 0.0]); palm -= hy * (palm @ hy); palm /= np.linalg.norm(palm)
        hx = K["f_pinky"] - K["f_index"]; hx -= hy * (hx @ hy) + palm * (hx @ palm); hx /= np.linalg.norm(hx)
        totals = {f: float(np.linalg.norm(np.diff(old[f], axis=0), axis=1).sum()) for f in FINGERS}
        mid = min(max(totals["f_index"], totals["f_middle"], totals["f_ring"]) * 0.98, 0.9 * plen)
        kcen = (K["f_middle"] + K["f_ring"]) / 2                       # TRELLIS spread the knuckles wide: bring them in
        K = {f: K[f] - hx * (((K[f] - kcen) @ hx) * (1 - KNUCKLE_SPAN)) for f in FINGERS}
        new = {}
        for f in FINGERS:
            a = math.radians(FAN[f])
            d = hy * math.cos(a) + hx * math.sin(a)
            pts = [K[f]]; ang = 0.0
            for k in range(3):
                ang += math.radians(REST_CURL[k])
                dk = d * math.cos(ang) + palm * math.sin(ang)
                pts.append(pts[-1] + dk * mid * LEN_K[f] * SEG_FR[k])
            new[f] = np.array(pts)
        new["thumb"] = old["thumb"]
        gaps = [float(min(np.linalg.norm(new[FINGERS[i]][j] - new[FINGERS[i + 1]][j]) for j in range(4))) for i in range(3)]
        old_gaps = [float(min(np.linalg.norm(old[FINGERS[i]][j] - old[FINGERS[i + 1]][j]) for j in range(4))) for i in range(3)]
        info[side] = dict(old=old, new=new, w=w, hy=hy, hx=hx, palm=palm, plen=plen, mid=mid,
                          min_axis_gap_mm=[round(g * 1000, 1) for g in gaps], old_min_axis_gap_mm=[round(g * 1000, 1) for g in old_gaps])
        log(f"fingers {side}: middle length {mid:.3f} m, palm {plen:.3f} m, axis gaps old {info[side]['old_min_axis_gap_mm']} "
            f"new {info[side]['min_axis_gap_mm']} mm")
    saved = {k: rig[k] for k in rig.keys() if k.startswith("emotion_")}
    select_only(meta)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = meta.data.edit_bones
    for side, F in info.items():
        for f in FINGERS:
            c = F["new"][f]
            for k in range(3):
                bn = eb[f"{f}.0{k + 1}.{side}"]
                bn.head, bn.tail = Vector(c[k]), Vector(c[k + 1])
                yv = (c[k + 1] - c[k]) / np.linalg.norm(c[k + 1] - c[k])
                zt = F["palm"] - yv * (F["palm"] @ yv)
                bn.align_roll(Vector(zt / np.linalg.norm(zt)))
        # thumb: same joints, new roll, so its +X curl swings it across the front of the curled fingers (tested on Karna:
        # a roll toward the palm buried it in the palm; tilting the curl plane a little toward the back of the hand lays
        # the tip against the middle phalanges of the index and middle fingers instead of in the palm)
        tdir = THUMB_TUCK * F["palm"] + F["hx"]; tdir /= np.linalg.norm(tdir)
        for k in range(3):
            bn = eb[f"thumb.0{k + 1}.{side}"]
            yv = np.array(bn.tail - bn.head); yv /= np.linalg.norm(yv)
            zt = tdir - yv * (tdir @ yv)
            if np.linalg.norm(zt) > 1e-4:
                bn.align_roll(Vector(zt / np.linalg.norm(zt)))
        for k, f in enumerate(FINGERS):                                 # palm bones end at the new knuckles
            eb[f"palm.0{k + 1}.{side}"].tail = Vector(F["new"][f][0])
    bpy.ops.object.mode_set(mode="OBJECT")
    meta.data.rigify_target_rig = rig
    bpy.ops.pose.rigify_generate()
    meta.hide_set(True); meta.hide_render = True; meta.hide_viewport = True
    restored = []
    for k, v in saved.items():
        if k not in rig.keys():
            rig[k] = v
            rig.id_properties_ui(k).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)
            restored.append(k)
    log(f"rig regenerated: {len(rig.data.bones)} bones; emotion props kept {len(saved) - len(restored)}, restored {len(restored)}")
    return info


# ==== 1b. the new hands =======================================================================================================
def loft(name, path, rad_a, rad_b, zdirs, ring=16, cap_start=True, cap_end="point", zoff=None):
    """tube along path points (n,3) with elliptic sections: half width rad_a along X, half height rad_b along Z (zdirs,
    toward the palm); zoff shifts the centre along Z. Returns a mesh object."""
    bm = bmesh.new()
    n = len(path)
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    rings = []
    for i in range(n):
        z = zdirs[i] - T[i] * (zdirs[i] @ T[i]); z /= np.linalg.norm(z)
        x = np.cross(T[i], z)
        c = path[i] + (z * zoff[i] if zoff is not None else 0)
        r = []
        for j in range(ring):
            t = 2 * math.pi * j / ring
            r.append(bm.verts.new(c + x * math.cos(t) * rad_a[i] + z * math.sin(t) * rad_b[i]))
        rings.append(r)
    for i in range(n - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end == "point":
        tip = bm.verts.new(path[-1] + T[-1] * 0.0005)
        for j in range(ring):
            bm.faces.new((rings[-1][j], rings[-1][(j + 1) % ring], tip))
    elif cap_end:
        bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def resample(pts, step):
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = np.linspace(0, seg[-1], max(int(seg[-1] / step), 4) + 1)
    out = np.stack([np.interp(s, seg, pts[:, k]) for k in range(3)], 1)
    return out, s / seg[-1], seg


def finger_geometry(name, chain, zdir, a0, back=0.016, root_fat=0.18, root_thick=0.35, taper=0.24):
    """one finger (or thumb): from `back` m inside the palm to a rounded tip, with joint bulges, knuckles and pads"""
    d0 = (chain[1] - chain[0]) / np.linalg.norm(chain[1] - chain[0])
    start = chain[0] - d0 * back
    pts = np.vstack([start, chain])
    path, u, seg = resample(pts, 0.0016)
    L = seg[-1]
    sj = seg[1:4] / L                                         # knuckle, PIP, DIP as fractions of the path
    a = a0 * (1.0 - taper * smoothstep(sj[0], 1.0, u))        # taper to the tip
    a *= 1 + 0.06 * np.exp(-((u - sj[1]) / 0.035) ** 2) + 0.05 * np.exp(-((u - sj[2]) / 0.03) ** 2)
    a *= 1 + root_fat * (1 - smoothstep(0.0, sj[0], u))       # metacarpal heads, wider under the palm
    b = a * 0.84
    b *= 1 + root_thick * (1 - smoothstep(0.0, sj[0] + 0.02, u))
    tip_len = 0.75 * a0 * (1 - taper)                         # rounded tip on a quarter circle
    rem = (1 - u) * L
    close = np.sqrt(np.clip(1 - ((tip_len - np.minimum(rem, tip_len)) / tip_len) ** 2, 0.02, 1))
    a *= close; b *= close
    zoff = np.zeros_like(u)
    zoff -= a0 * 0.10 * (np.exp(-((u - sj[0]) / 0.05) ** 2) + np.exp(-((u - sj[1]) / 0.03) ** 2))   # knuckles toward the back
    zoff += a0 * 0.08 * (np.exp(-((u - (sj[0] + sj[1]) / 2) / 0.05) ** 2) + np.exp(-((u - (sj[2] + 1) / 2) / 0.04) ** 2))  # pads
    zd = np.repeat(zdir[None], len(u), 0)
    return loft(name, path, a, b, zd, zoff=zoff, cap_end="point")


def palm_geometry(name, w, hy, hx, pz, s, uc, vc, hu, hv, n_exp=2.5, ring=28):
    """the palm: superellipse sections along hy at heights s (centre uc, vc and half extents hu, hv in the hx/pz plane)"""
    bm = bmesh.new()
    rings = []
    for i in range(len(s)):
        c = w + hy * s[i] + hx * uc[i] + pz * vc[i]
        r = []
        for j in range(ring):
            t = 2 * math.pi * j / ring
            ct, st = math.cos(t), math.sin(t)
            x = hu[i] * math.copysign(abs(ct) ** (2 / n_exp), ct)
            z = hv[i] * math.copysign(abs(st) ** (2 / n_exp), st)
            r.append(bm.verts.new(c + hx * x + pz * z))
        rings.append(r)
    for i in range(len(s) - 1):
        for j in range(ring):
            j2 = (j + 1) % ring
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def web_geometry(i, ci, cj, palm, scale, side, a_i, a_j):
    d = ((ci[1] - ci[0]) + (cj[1] - cj[0])); d /= np.linalg.norm(d)
    s = (ci[0] + cj[0]) / 2 - d * 0.012 * scale
    e = (ci[0] + (ci[1] - ci[0]) * 0.36 + cj[0] + (cj[1] - cj[0]) * 0.36) / 2
    path, u, _ = resample(np.array([s, e]), 0.0016 * scale)
    gap = float(np.linalg.norm(ci[0] - cj[0]))
    a = np.full(len(u), gap / 2 + 0.2 * (a_i + a_j) / 2) * (1 - 0.35 * u)
    b = (a_i + a_j) / 2 * 0.84 * (0.62 - 0.38 * u ** 1.5)
    zoff = np.full(len(u), (a_i + a_j) / 2 * 0.22)
    zd = np.repeat(palm[None], len(u), 0)
    return loft(f"MASTER_web{i}_{side}", path, a, b, zd, zoff=zoff, cap_end="flat")


def flood(mask_region, seeds, e):
    keep = seeds & mask_region
    a, b = e[:, 0], e[:, 1]; inner = mask_region[a] & mask_region[b]
    for _ in range(800):
        grow = np.zeros_like(keep); grow[a[inner & keep[b]]] = True; grow[b[inner & keep[a]]] = True
        if not (grow & ~keep).any():
            break
        keep |= grow
    return keep


def subset_object(src, keep, name):
    """copy of src with only the kept vertices (all data layers kept), no modifiers"""
    o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = name
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.clear(); o.parent = None; o.matrix_world = src.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    return o


def build_hands(body, rig, fit, hand_mat_template, NAME, tex_dir, R):
    co = vco(body)
    me = body.data
    E = edges_of(me)
    skin = point_attr(body, "skin")
    B = rig.data.bones
    lump = np.zeros(len(co), bool)
    body_cut = np.zeros(len(co), bool)
    sides = {}
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]
        w = F["w"]
        fa = np.array(B[f"DEF-forearm.{side}"].head_local)
        ax = (w - fa) / np.linalg.norm(w - fa)
        rel = co - w; t = rel @ ax
        radial = np.linalg.norm(rel - t[:, None] * ax, axis=1)
        region = (t > -0.06) & (radial < 0.14) & (co[:, 0] * sx > 0.2)
        brace = (skin < 0.5) & (radial < 0.075) & (t > -0.2) & (t < 0.06) & (co[:, 0] * sx > 0.25)
        t_brace = float(np.percentile(t[brace], 99.5)) if brace.sum() > 20 else 0.0
        tips = np.mean([F["old"][f][-1] for f in FINGERS], axis=0)
        seeds = np.linalg.norm(co - tips, axis=1) < 0.05
        hand = flood(region & (skin > 0.5) & (t > t_brace - 0.02), seeds, E)
        idx = np.nonzero(hand)[0]
        lump[idx] = True
        body_cut[idx[t[idx] > t_brace + 0.004]] = True
        sides[side] = dict(t_brace=t_brace, ax=ax, lump_verts=int(hand.sum()), body_verts_cut=int((t[idx] > t_brace + 0.004).sum()))
        log(f"hand {side}: bracer ends at t={t_brace * 1000:.1f} mm, old lump {hand.sum()} verts")
    # bake source: the old lumps, with their UVs and texture
    lump_obj = subset_object(body, lump, f"{NAME}_hand_lump_bake_src")
    hands = []
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]
        scale = F["plen"] / 0.104
        w, hy, hx, pz = F["w"], F["hy"], F["hx"], F["palm"]
        parts = []
        # palm: cross-sections measured on the old lump (thumb and fingers left out), easing into the knuckle row
        hand = lump & (co[:, 0] * sx > 0)
        P = co[hand]
        dth = poly_dist(P, F["new"]["thumb"])
        sP = (P - w) @ hy; uP = (P - w) @ hx; vP = (P - w) @ pz
        kn = np.stack([F["new"][f][0] for f in FINGERS])
        sk = float(((kn - w) @ hy).mean())
        a0s = {f: HALF_W[f] * scale for f in FINGERS}
        ui = float((kn[0] - w) @ hx) - a0s["f_index"] * 1.08
        up_ = float((kn[3] - w) @ hx) + a0s["f_pinky"] * 1.08
        vk = float(((kn - w) @ pz).mean())
        s_start = sides[side]["t_brace"] - 0.014
        s = np.arange(s_start, sk + 0.0061, 0.002)
        stats = []
        for s0 in s:
            m = (np.abs(sP - s0) < 0.005) & (dth > 0.024 * scale) & (sP < sk - 0.006)
            if m.sum() >= 12:
                stats.append((np.percentile(uP[m], 4), np.percentile(uP[m], 96), np.percentile(vP[m], 4), np.percentile(vP[m], 96)))
            else:
                stats.append((np.nan,) * 4)
        st = np.array(stats)
        for k in range(4):
            ok = ~np.isnan(st[:, k])
            st[:, k] = np.interp(s, s[ok], st[ok, k]) if ok.any() else 0.0
            st[:, k] = np.convolve(np.pad(st[:, k], 3, mode="edge"), np.ones(7) / 7, mode="valid")
        blend = smoothstep(s_start + 0.65 * (sk - s_start), sk, s)
        u0 = st[:, 0] * (1 - blend) + ui * blend; u1 = st[:, 1] * (1 - blend) + up_ * blend
        thick_k = 1.28 * 0.84 * float(np.mean(list(a0s.values())))
        v0 = st[:, 2] * (1 - blend) + (vk - thick_k) * blend; v1 = st[:, 3] * (1 - blend) + (vk + thick_k * 1.1) * blend
        hv_max = 0.16 * F["plen"]
        vc = (v0 + v1) / 2; hv = np.minimum((v1 - v0) / 2, hv_max)
        uc = (u0 + u1) / 2; hu = (u1 - u0) / 2
        dome = np.clip((s - (sk - 0.014)) / 0.020, 0, 1)                   # the palm ends in a dome under the knuckles
        hv = hv * np.sqrt(np.clip(1 - dome ** 2, 0.12, 1)); hu = hu * (1 - 0.15 * dome ** 2)
        po = palm_geometry(f"MASTER_palm_{side}", w, hy, hx, pz, s, uc, vc, hu, hv)
        parts.append(po)
        sides[side].update(palm_width_mm=round(float(hu[-1] * 2000), 1), palm_thick_mm=round(float(hv.max() * 2000), 1))
        for f in FINGERS:
            parts.append(finger_geometry(f"MASTER_{f}_{side}", F["new"][f], pz, a0s[f], back=0.016 * scale))
        th = F["new"]["thumb"]
        tz = 0.5 * pz + hx; tz /= np.linalg.norm(tz)
        parts.append(finger_geometry(f"MASTER_thumb_{side}", th, tz, 0.0118 * scale, back=0.012 * scale,
                                     root_fat=0.35, root_thick=0.4, taper=0.2))
        for i in range(3):
            parts.append(web_geometry(i, F["new"][FINGERS[i]], F["new"][FINGERS[i + 1]], pz, scale, side,
                                      a0s[FINGERS[i]], a0s[FINGERS[i + 1]]))
        select_only(*parts)
        bpy.context.view_layer.objects.active = po
        bpy.ops.object.join()
        bm = bmesh.new(); bm.from_mesh(po.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(po.data); bm.free()
        ho = bpy.context.object; ho.name = ho.data.name = f"{NAME}_hand_{side}"
        ho.vertex_groups.clear()
        m = ho.modifiers.new("remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = VOXEL; m.adaptivity = 0.0
        bpy.ops.object.modifier_apply(modifier=m.name)
        # keep the biggest piece only (voxel remesh can leave tiny shells inside)
        bm = bmesh.new(); bm.from_mesh(ho.data); bm.verts.ensure_lookup_table()
        comp = -np.ones(len(bm.verts), np.int64); cid = 0
        for v0 in bm.verts:
            if comp[v0.index] >= 0:
                continue
            stack = [v0]; comp[v0.index] = cid
            while stack:
                v = stack.pop()
                for e in v.link_edges:
                    o2 = e.other_vert(v)
                    if comp[o2.index] < 0:
                        comp[o2.index] = cid; stack.append(o2)
            cid += 1
        big = np.argmax(np.bincount(comp))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if comp[v.index] != big], context="VERTS")
        # smoothing: light everywhere, stronger across the knuckle band where palm and fingers meet
        bm.verts.ensure_lookup_table()
        pc = np.array([v.co[:] for v in bm.verts])
        kpos = np.stack([F["new"][f][0] for f in FINGERS])
        dk = np.min(np.linalg.norm(pc[:, None] - kpos[None], axis=2), 1)
        band = [bm.verts[i] for i in np.nonzero(dk < 0.024 * scale)[0]]
        for _ in range(3):
            bmesh.ops.smooth_laplacian_vert(bm, verts=bm.verts, lambda_factor=0.4, lambda_border=0.0,
                                            use_x=True, use_y=True, use_z=True, preserve_volume=True)
        for _ in range(8):
            bmesh.ops.smooth_laplacian_vert(bm, verts=band, lambda_factor=0.5, lambda_border=0.0,
                                            use_x=True, use_y=True, use_z=True, preserve_volume=True)
        bm.to_mesh(ho.data); bm.free()
        dm = ho.modifiers.new("lighter", "DECIMATE"); dm.decimate_type = "COLLAPSE"; dm.ratio = HAND_DECIMATE
        bpy.ops.object.modifier_apply(modifier=dm.name)
        # tuck the wrist end just under the kept ring of forearm skin, so the bracer seam stays clean
        hc = vco(ho, world=False)
        ho.data.update()
        nrm = np.empty(len(hc) * 3); ho.data.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
        t = (hc - F["w"]) @ sides[side]["ax"]
        tb = sides[side]["t_brace"]
        sink = 0.0007 * (1 - smoothstep(tb + 0.004, tb + 0.012, t))
        hc = hc - nrm * sink[:, None]
        ho.data.vertices.foreach_set("co", hc.ravel()); ho.data.update()
        hands.append(ho)
        log(f"hand {side}: {len(ho.data.polygons)} faces after remesh ({VOXEL * 1000:.1f} mm voxels)")
    # ---- weights --------------------------------------------------------------------------------------------------------
    wstats = {}
    for ho, (side, sx) in zip(hands, (("L", 1), ("R", -1))):
        F = fit[side]
        P = vco(ho, world=False)
        fore = f"DEF-forearm.{side}.001" if f"DEF-forearm.{side}.001" in B else f"DEF-forearm.{side}"
        names = [fore, f"DEF-hand.{side}"] + [f"DEF-palm.0{k}.{side}" for k in range(1, 5)] + \
                [f"DEF-{f}.0{k}.{side}" for f in FINGERS + ["thumb"] for k in (1, 2, 3)]
        col = {n: i for i, n in enumerate(names)}
        W = np.zeros((len(P), len(names)), np.float32)
        chains = {f: F["new"][f] for f in FINGERS + ["thumb"]}
        D = np.stack([poly_dist(P, chains[f]) for f in FINGERS + ["thumb"]], 1)
        lab = np.argmin(D, 1)
        own = np.zeros(len(P))
        for i, f in enumerate(FINGERS + ["thumb"]):
            m = lab == i
            if not m.any():
                continue
            c = chains[f]; q = P[m]
            dirs = [(c[k + 1] - c[k]) / np.linalg.norm(c[k + 1] - c[k]) for k in range(3)]
            n0 = dirs[0]; n1 = dirs[0] + dirs[1]; n1 /= np.linalg.norm(n1); n2 = dirs[1] + dirs[2]; n2 /= np.linalg.norm(n2)
            x0 = (q - c[0]) @ n0; x1 = (q - c[1]) @ n1; x2 = (q - c[2]) @ n2
            if f == "thumb":
                a0 = smoothstep(-0.012, 0.010, x0) * (1 - smoothstep(0.016, 0.03, D[m, i]))
            else:
                a0 = smoothstep(-0.007, 0.004, x0)
            bw = 0.0035
            a1 = smoothstep(-bw, bw, x1); a2 = smoothstep(-bw, bw, x2)
            rows = np.nonzero(m)[0]
            W[rows, col[f"DEF-{f}.01.{side}"]] = a0 * (1 - a1)
            W[rows, col[f"DEF-{f}.02.{side}"]] = a0 * a1 * (1 - a2)
            W[rows, col[f"DEF-{f}.03.{side}"]] = a0 * a1 * a2
            own[rows] = a0
            # the rest of the palm: hand bone near the wrist, this finger's palm bone toward the knuckles
            fr = np.clip(((q - F["w"]) @ F["hy"]) / F["plen"], 0, 1)
            pk = smoothstep(0.35, 0.9, fr) * 0.6
            pb = f"DEF-palm.0{min(i, 3) + 1}.{side}" if f != "thumb" else f"DEF-palm.01.{side}"
            if f == "thumb":
                pk = pk * 0.3
            W[rows, col[pb]] += (1 - a0) * pk
            W[rows, col[f"DEF-hand.{side}"]] += (1 - a0) * (1 - pk)
        # the wrist under the bracer rides the forearm
        t = (P - F["w"]) @ (F["w"] - np.array(B[f"DEF-forearm.{side}"].head_local)) / np.linalg.norm(F["w"] - np.array(B[f"DEF-forearm.{side}"].head_local))
        hs = smoothstep(-0.014, 0.010, t)
        W *= hs[:, None]; W[:, col[fore]] += 1 - hs
        # smooth along the hand's own edges (joint blends), then at most 4 influences
        e = edges_of(ho.data)
        deg = np.maximum(np.bincount(e.ravel(), minlength=len(P)), 1).astype(np.float32)[:, None]
        for _ in range(2):
            acc = np.zeros_like(W); np.add.at(acc, e[:, 0], W[e[:, 1]]); np.add.at(acc, e[:, 1], W[e[:, 0]])
            W = 0.5 * W + 0.5 * acc / deg
        W = prune(W, 4).astype(np.float32)
        set_weights(ho, np.arange(len(P)), names, W)
        wstats[side] = dict(verts=len(P), finger_owned=int((own > 0.5).sum()), max_influences=int((W > 0.002).sum(1).max()))
    # ---- UVs, bakes ------------------------------------------------------------------------------------------------------
    select_only(*hands)
    bpy.ops.object.join()
    hj = bpy.context.object; hj.name = hj.data.name = f"{NAME}_hands_tmp"
    while hj.data.uv_layers:
        hj.data.uv_layers.remove(hj.data.uv_layers[0])
    hj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()
    tn = {n.name: n for n in hand_mat_template.node_tree.nodes if n.type == "TEX_IMAGE"}
    img_bc, img_mr = tn["Image Texture"].image, tn["Image Texture.001"].image
    # skin tone of the forearm and of the old hands (sRGB texels), for the colour match
    lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
    luv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", luv); luv = luv.reshape(-1, 2)
    TW, TH = img_bc.size
    px = np.empty(TW * TH * 4, np.float32); img_bc.pixels.foreach_get(px); px = px.reshape(TH, TW, 4)
    arm = np.zeros(len(co), bool)
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]; ax = sides[side]["ax"]; t = (co - F["w"]) @ ax
        radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
        arm |= (t > -0.30) & (t < sides[side]["t_brace"] - 0.03) & (radial < 0.07) & (co[:, 0] * sx > 0.2) & (skin > 0.5)

    def texels(mask):
        on = mask[lv]
        return px[np.clip((luv[on, 1] * TH).astype(int), 0, TH - 1), np.clip((luv[on, 0] * TW).astype(int), 0, TW - 1), :3]
    ta, th = texels(arm), texels(lump)
    ma, sa, mh, sh = ta.mean(0), ta.std(0), th.mean(0), th.std(0)
    del px
    log(f"skin sRGB: forearm {np.round(ma, 3)} +- {np.round(sa, 3)} ({len(ta)} texels), old hands {np.round(mh, 3)} +- {np.round(sh, 3)}")

    # bake cage: every hand vertex looks at its nearest point on the old lump (a nearest-surface transfer, so the
    # narrower new palm and the spread fingers pick up the paint right under them, with no misses or far hits)
    lc = vco(lump_obj)
    lump_obj.data.calc_loop_triangles()
    lt = np.empty(len(lump_obj.data.loop_triangles) * 3, np.int64); lump_obj.data.loop_triangles.foreach_get("vertices", lt)
    lbvh = BVHTree.FromPolygons([Vector(p_) for p_ in lc], lt.reshape(-1, 3).tolist())
    cage = hj.copy(); cage.data = hj.data.copy(); cage.name = cage.data.name = f"{NAME}_hands_cage"
    bpy.context.scene.collection.objects.link(cage)
    hc_ = vco(hj, world=False)
    cg = np.empty_like(hc_)
    for i_, v_ in enumerate(hc_):
        loc, nn, _, d_ = lbvh.find_nearest(Vector(v_))
        loc = np.array(loc)
        cg[i_] = loc + (np.array(nn) if d_ < 1e-5 else (loc - v_) / d_) * 0.002
    cage.data.vertices.foreach_set("co", cg.ravel()); cage.data.update()

    def bake_emit(src_img, size, colorspace, label, fill):
        tgt = bpy.data.images.new(f"{NAME}_master_hands_{label}", size, size, alpha=False)
        tgt.colorspace_settings.name = colorspace
        tgt.generated_color = (*fill, 1.0)
        em = bpy.data.materials.new(f"tmp_emit_{label}"); em.use_nodes = True
        nt = em.node_tree; nt.nodes.clear()
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = src_img
        es = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(ti.outputs["Color"], es.inputs["Color"]); nt.links.new(es.outputs[0], out.inputs[0])
        lump_obj.data.materials.clear(); lump_obj.data.materials.append(em)
        bm_ = bpy.data.materials.new(f"tmp_target_{label}"); bm_.use_nodes = True
        tt = bm_.node_tree.nodes.new("ShaderNodeTexImage"); tt.image = tgt; bm_.node_tree.nodes.active = tt
        hj.data.materials.clear(); hj.data.materials.append(bm_)
        select_only(hj, lump_obj); bpy.context.view_layer.objects.active = hj
        bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, use_cage=True, cage_object=cage.name,
                            max_ray_distance=0.0, margin=8, use_clear=False)
        bpy.data.materials.remove(em); bpy.data.materials.remove(bm_)
        return tgt
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
    sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
    hbc = bake_emit(img_bc, 2048, "sRGB", "BC", tuple(float(c) for c in mh))
    hmr = bake_emit(img_mr, 1024, "Non-Color", "MR", (0.0, 0.7, 0.0))
    bpy.data.objects.remove(cage)
    # colour match: hands take the forearm's tone (mean and spread per channel), 85 %
    a = np.empty(2048 * 2048 * 4, np.float32); hbc.pixels.foreach_get(a); a = a.reshape(-1, 4)
    k = np.clip(sa / np.maximum(sh, 1e-4), 0.7, 1.3)
    matched = (a[:, :3] - mh) * k + ma
    a[:, :3] = np.clip(a[:, :3] * 0.15 + matched * 0.85, 0, 1)
    hbc.pixels.foreach_set(a.ravel())
    # nails: a mask on the back of each distal phalanx, painted into the colour map through a second bake
    Pn = vco(hj, world=False)
    nail = np.zeros(len(Pn), np.float32)
    for side in "LR":
        F = fit[side]
        for f in FINGERS + ["thumb"]:
            c = F["new"][f]
            d = (c[3] - c[2]) / np.linalg.norm(c[3] - c[2])
            zb = F["palm"] if f != "thumb" else 0.5 * F["palm"] + F["hx"]
            zb = zb - d * (zb @ d); zb /= np.linalg.norm(zb)
            xb = np.cross(d, zb)
            rel = Pn - c[2]
            along = (rel @ d) / np.linalg.norm(c[3] - c[2])
            lat = np.abs(rel @ xb); up = -(rel @ zb)
            r = HALF_W.get(f, 0.0095) * F["plen"] / 0.104
            near = np.linalg.norm(rel - np.outer(rel @ d, d), axis=1) < r * 1.6
            m = near & (along > 0.4) & (along < 1.05) & (up > 0.25 * r) & (lat < 0.55 * r)
            soft = 0.85 * smoothstep(0.4, 0.55, along) * (1 - smoothstep(0.38, 0.55, lat / r)) * smoothstep(0.25, 0.5, up / r)
            nail = np.maximum(nail, np.where(m, soft, 0))
    at = hj.data.attributes.new("nail", "FLOAT", "POINT"); at.data.foreach_set("value", nail)
    final_bc = bpy.data.images.new(f"{NAME}_master_hands_BC_final", 2048, 2048, alpha=False)
    em = bpy.data.materials.new("tmp_nail"); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear()
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = hbc
    at_n = nt.nodes.new("ShaderNodeAttribute"); at_n.attribute_name = "nail"
    mixn = nt.nodes.new("ShaderNodeMix"); mixn.data_type = "RGBA"; mixn.blend_type = "MIX"
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MIX"
    tint.inputs[0].default_value = 0.32; tint.inputs[7].default_value = (0.62, 0.42, 0.36, 1)
    nt.links.new(ti.outputs["Color"], tint.inputs[6])
    nt.links.new(at_n.outputs["Fac"], mixn.inputs[0])
    nt.links.new(ti.outputs["Color"], mixn.inputs[6]); nt.links.new(tint.outputs[2], mixn.inputs[7])
    es = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mixn.outputs[2], es.inputs["Color"]); nt.links.new(es.outputs[0], out.inputs[0])
    tt = nt.nodes.new("ShaderNodeTexImage"); tt.image = final_bc; nt.nodes.active = tt
    hj.data.materials.clear(); hj.data.materials.append(em)
    select_only(hj)
    bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, margin=8, use_clear=True)
    bpy.data.materials.remove(em)
    bpy.data.images.remove(hbc)
    final_bc.name = f"{NAME}_master_hands_BC"
    tex_dir.mkdir(parents=True, exist_ok=True)
    for img, fn in ((final_bc, f"{NAME.lower()}_master_hands_BC.png"), (hmr, f"{NAME.lower()}_master_hands_MR.png")):
        p = common.no_overwrite(tex_dir / fn)
        img.filepath_raw = str(p); img.file_format = "PNG"; img.save(); img.pack()
        R.setdefault("textures", []).append(str(p))
    hj.data.attributes.remove(hj.data.attributes["nail"])
    hand_faces = len(hj.data.polygons)
    # material: the body's own skin material, on the hand maps
    hm = hand_mat_template.copy(); hm.name = f"{NAME}_hands_detail"
    hn = {n.name: n for n in hm.node_tree.nodes if n.type == "TEX_IMAGE"}
    hn["Image Texture"].image = final_bc; hn["Image Texture.001"].image = hmr
    hb = next(n for n in hm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")      # thin fingers glow pale with the body's
    hb.inputs["Subsurface Scale"].default_value *= 0.4                         # 12 mm scatter: a third of it on the hands
    sl = hb.inputs["Subsurface Weight"].links
    if sl and sl[0].from_node.type == "MATH":
        for inp in sl[0].from_node.inputs:
            if not inp.links:
                inp.default_value *= 0.6
    hj.data.materials.clear(); hj.data.materials.append(hm)
    for nm, val in (("skin", 1.0), ("steel_zone", 0.0)):
        if nm in body.data.attributes:
            a_ = hj.data.attributes.new(nm, "FLOAT", "POINT"); a_.data.foreach_set("value", np.full(len(hj.data.vertices), val, np.float32))
    bpy.data.objects.remove(lump_obj)
    # ---- cut the lumps from the body and join the new hands -----------------------------------------------------------------
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(body_cut)[0]], context="VERTS")
    bm.to_mesh(body.data); bm.free()
    body.data.update()
    bn = np.empty(len(body.data.loops) * 3, np.float32); body.data.corner_normals.foreach_get("vector", bn)
    hj.data.update()
    hn_ = np.empty(len(hj.data.loops) * 3, np.float32); hj.data.corner_normals.foreach_get("vector", hn_)
    select_only(body, hj); bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.data.normals_split_custom_set(np.r_[bn, hn_].reshape(-1, 3).tolist())
    R["hands"] = dict(per_side=sides, weights=wstats, finger_fit={s: dict(old_min_axis_gap_mm=fit[s]["old_min_axis_gap_mm"],
                      new_min_axis_gap_mm=fit[s]["min_axis_gap_mm"], middle_finger_m=round(fit[s]["mid"], 4)) for s in fit},
                      body_verts_cut=int(body_cut.sum()),
                      skin_srgb_forearm=np.round(ma, 3).tolist(), skin_srgb_old_hands=np.round(mh, 3).tolist(),
                      voxel_mm=VOXEL * 1000, material=hm.name, hand_faces_both=hand_faces)
    return hm


# ==== 2. dhoti ================================================================================================================
def leg_profile(z, knots):
    """weights along a leg chain (bones top to bottom) for heights z; knots = head heights + the last tail height"""
    n = len(knots) - 1
    s = np.zeros_like(z)
    for i in range(n):
        top, bot = knots[i], knots[i + 1]
        inside = (z <= top) & (z > bot)
        s = np.where(inside, i + (top - z) / max(top - bot, 1e-6), s)
    s = np.where(z > knots[0], 0.0, s); s = np.where(z <= knots[-1], n - 1e-3, s)
    W = np.zeros((len(z), n))
    for i in range(n):
        W[:, i] = np.clip(1 - np.abs(s - (i + 0.5)), 0, 1)
    W[s < 0.5, 0] = 1.0
    W[s > n - 0.5, n - 1] = 1.0
    W /= W.sum(1, keepdims=True)
    return W


def lunge_stretch(body, P, AL, clips):
    """edge stretch (posed / rest length) in the cloth below the waist, for lunge poses"""
    me = body.data
    E = edges_of(me)
    R0 = vco(body, world=False)
    skin = point_attr(body, "skin")
    reg = (R0[:, 2] > 0.08 * P.s) & (R0[:, 2] < 1.0 * P.s) & (np.abs(R0[:, 0]) < 0.32 * P.s) & (skin < 0.5)
    er = reg[E[:, 0]] & reg[E[:, 1]]
    L0 = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
    sub = [m for m in body.modifiers if m.type == "SUBSURF"]
    for m in sub:
        m.show_viewport = False
    out = {}
    for clip, t in clips:
        P.begin(); getattr(AL, clip)(P, t); P.apply_face(); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); oe = body.evaluated_get(dg); m = oe.to_mesh()
        X = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", X); oe.to_mesh_clear(); X = X.reshape(-1, 3)
        r = (np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / np.maximum(L0, 1e-7))[er]
        out[f"{clip}@{t}"] = dict(p99=round(float(np.percentile(r, 99)), 2), p999=round(float(np.percentile(r, 99.9)), 2),
                                  max=round(float(r.max()), 1), edges_over_2x=int((r > 2).sum()), edges_over_4x=int((r > 4).sum()),
                                  edges=int(er.sum()))
    for m in sub:
        m.show_viewport = True
    P.begin()
    return out


def dhoti_fix(body, rig, R):
    B = rig.data.bones
    hipc = (np.array(B["DEF-thigh.L"].head_local) + np.array(B["DEF-thigh.R"].head_local)) / 2
    knee = (np.array(B["DEF-shin.L"].head_local) + np.array(B["DEF-shin.R"].head_local)) / 2
    ank = (np.array(B["DEF-foot.L"].head_local) + np.array(B["DEF-foot.R"].head_local)) / 2
    # helper bones
    select_only(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    parent = eb.get("DEF-spine") or eb.get("root")

    def bone(name, h, t, par, deform, conn=False):
        b = eb.get(name) or eb.new(name)
        b.head, b.tail = Vector(h), Vector(t); b.parent = par; b.use_deform = deform; b.use_connect = conn
        b.align_roll(Vector((0, -1, 0)))
        return b
    up = np.array([0, 0, 0.04])
    bone("MCH-dhoti_knee", knee, knee + up, eb["root"], False)
    bone("MCH-dhoti_ankle", ank, ank + up, eb["root"], False)
    d0 = bone("DEF-dhoti", hipc, knee, parent, True)
    bone("DEF-dhoti.001", knee, ank, d0, True, conn=True)
    bpy.ops.object.mode_set(mode="POSE")
    pb = rig.pose.bones
    for mch, tgt in (("MCH-dhoti_knee", "DEF-shin"), ("MCH-dhoti_ankle", "DEF-foot")):
        for c in list(pb[mch].constraints):
            pb[mch].constraints.remove(c)
        for sd, inf in (("L", 1.0), ("R", 0.5)):
            c = pb[mch].constraints.new("COPY_LOCATION"); c.target = rig; c.subtarget = f"{tgt}.{sd}"; c.influence = inf
    for d, tgt in (("DEF-dhoti", "MCH-dhoti_knee"), ("DEF-dhoti.001", "MCH-dhoti_ankle")):
        for c in list(pb[d].constraints):
            pb[d].constraints.remove(c)
        c = pb[d].constraints.new("STRETCH_TO"); c.target = rig; c.subtarget = tgt; c.volume = "NO_VOLUME"
        c.rest_length = rig.data.bones[d].length
    bpy.ops.object.mode_set(mode="OBJECT")
    for n in ("MCH-dhoti_knee", "MCH-dhoti_ankle", "DEF-dhoti", "DEF-dhoti.001"):
        rig.data.bones[n].hide = n.startswith("MCH")
    # weights: harmonic left/right split of the leg share between the legs
    co = vco(body, world=False)
    me = body.data
    E = edges_of(me)
    legs = {sd: [f"DEF-thigh.{sd}", f"DEF-thigh.{sd}.001", f"DEF-shin.{sd}", f"DEF-shin.{sd}.001"] for sd in "LR"}
    allleg = legs["L"] + legs["R"]
    zf = float(B["DEF-foot.L"].head_local.z)
    zh = float(B["DEF-thigh.L"].head_local.z)
    region = (co[:, 2] > zf + 0.03) & (co[:, 2] < zh + 0.03) & (np.abs(co[:, 0]) < 0.34)
    Wl = get_weights(body, allleg)
    S = Wl.sum(1)
    region &= S > 0.02
    idx = np.nonzero(region)[0]

    def centre_x(sd, z):
        pts = [B[f"DEF-thigh.{sd}"].head_local, B[f"DEF-shin.{sd}"].head_local, B[f"DEF-foot.{sd}"].head_local]
        zs = np.array([p.z for p in pts])[::-1]; xs = np.array([p.x for p in pts])[::-1]
        return np.interp(z, zs, xs)
    z = co[idx, 2]; x = co[idx, 0]
    cL, cR = centre_x("L", z), centre_x("R", z)
    lam0 = np.clip((cL - x) / np.maximum(cL - cR, 1e-3), 0, 1)
    fixL = x >= cL + DHOTI_FIX; fixR = x <= cR - DHOTI_FIX
    free = ~(fixL | fixR)
    loc = -np.ones(len(co), np.int64); loc[idx] = np.arange(len(idx))
    e = E[(loc[E[:, 0]] >= 0) & (loc[E[:, 1]] >= 0)]; e = loc[e]
    deg = np.maximum(np.bincount(e.ravel(), minlength=len(idx)), 1).astype(np.float64)
    lam = lam0.copy(); lam[fixL] = 0; lam[fixR] = 1
    for it in range(4000):
        s_ = np.bincount(e[:, 0], weights=lam[e[:, 1]], minlength=len(idx)) + np.bincount(e[:, 1], weights=lam[e[:, 0]], minlength=len(idx))
        new = s_ / deg
        lam = np.where(free, 0.3 * lam + 0.7 * new, lam)
    old_lr = Wl[idx][:, 4:].sum(1) / np.maximum(S[idx], 1e-6)          # how much of the leg share was on the right before
    prof = {sd: leg_profile(z, [B[n].head_local.z for n in legs[sd]] + [B[f"DEF-shin.{sd}.001"].tail_local.z]) for sd in "LR"}
    h = DHOTI_HELPER * (4 * lam * (1 - lam))                                   # helper share, most at the middle of a bridge
    hz = np.clip((z - knee[2]) / 0.06 + 0.5, 0, 1)                    # DEF-dhoti above the knees, .001 below
    names = allleg + ["DEF-dhoti", "DEF-dhoti.001"]
    Wn = np.zeros((len(idx), len(names)), np.float32)
    Si = S[idx]
    Wn[:, 0:4] = (Si * (1 - lam) * (1 - h))[:, None] * prof["L"]
    Wn[:, 4:8] = (Si * lam * (1 - h))[:, None] * prof["R"]
    Wn[:, 8] = Si * h * hz; Wn[:, 9] = Si * h * (1 - hz)
    # keep the rest of each vertex's weights (spine, pelvis, feet) as they were
    other = [n for n in all_deform_names(body) if n not in names]
    Wo = get_weights(body, other)[idx]
    Wall = np.c_[Wo, Wn]
    Wall = prune(Wall, 4).astype(np.float32)
    set_weights(body, idx, other + names, Wall, clear=names)
    # corrective smooth on the cloth below the waist (Blender only)
    skin = point_attr(body, "skin")
    g = body.vertex_groups.get("dhoti_smooth") or body.vertex_groups.new(name="dhoti_smooth")
    cs_w = (1 - skin[idx]) * (0.35 + 0.65 * np.clip(4 * lam * (1 - lam) * 1.5, 0, 1))
    for v, x_ in zip(idx, cs_w):
        if x_ > 0.01:
            g.add([int(v)], float(x_), "REPLACE")
    cs = body.modifiers.get("dhoti_corrective") or body.modifiers.new("dhoti_corrective", "CORRECTIVE_SMOOTH")
    cs.vertex_group = "dhoti_smooth"; cs.factor = 0.5; cs.iterations = 10; cs.smooth_type = "LENGTH_WEIGHTED"
    cs.rest_source = "ORCO"; cs.use_only_smooth = False
    # order: armature, corrective smooth, subdivision
    arm = next(m for m in body.modifiers if m.type == "ARMATURE")
    body.modifiers.move(body.modifiers.find(cs.name), body.modifiers.find(arm.name) + 1)
    bridge = int(((lam > 0.15) & (lam < 0.85)).sum())
    moved = float(np.abs(lam - old_lr).mean())
    R["dhoti"] = dict(helper_bones=["DEF-dhoti", "DEF-dhoti.001"], mch_bones=["MCH-dhoti_knee", "MCH-dhoti_ankle"],
                      region_verts=int(len(idx)), bridge_verts=bridge, mean_lr_change=round(moved, 3),
                      corrective_smooth=dict(factor=cs.factor, iterations=cs.iterations, group="dhoti_smooth"))
    log(f"dhoti: {len(idx)} verts re-split left/right, {bridge} bridging, helper chain DEF-dhoti(.001) added")


# ==== 3. detail: normal map from the TRELLIS mesh =============================================================================
def load_high(path, H):
    before = set(bpy.data.objects); bimg = set(bpy.data.images); bmat = set(bpy.data.materials)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    o = max((x for x in new if x.type == "MESH"), key=lambda x: len(x.data.vertices))
    for x in new:
        if x is not o:
            bpy.data.objects.remove(x)
    o.parent = None
    select_only(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    A = vco(o, world=False)
    lo, hi = A.min(0), A.max(0); s = H / (hi[2] - lo[2])
    A = (A - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * s
    o.data.vertices.foreach_set("co", A.ravel()); o.data.update()
    o.data.materials.clear()
    for m in set(bpy.data.materials) - bmat:
        bpy.data.materials.remove(m)
    for im in set(bpy.data.images) - bimg:
        bpy.data.images.remove(im)
    return o, A


def detail_bake(body, rig, NAME, highs, tex_dir, R):
    H = float(rig.data.bones["DEF-spine.006"].tail_local.z)
    Bc = vco(body)
    rng = np.random.default_rng(0)
    samp = Bc[rng.choice(len(Bc), min(4000, len(Bc)), replace=False)]
    tried = []
    hi_obj = None
    for g in highs:
        if not pathlib.Path(g).exists():
            tried.append(dict(glb=str(g), missing=True)); continue
        o, A = load_high(g, H)
        o.data.calc_loop_triangles()
        T = np.empty(len(o.data.loop_triangles) * 3, np.int64); o.data.loop_triangles.foreach_get("vertices", T)
        bvh = BVHTree.FromPolygons([Vector(p) for p in A], T.reshape(-1, 3).tolist())
        d = np.array([(bvh.find_nearest(Vector(p))[3] or 9.0) for p in samp])
        med = float(np.median(d)) * 1000
        rec = dict(glb=str(g), tris=int(len(T) // 3), median_mm=round(med, 3), p90_mm=round(float(np.percentile(d, 90)) * 1000, 2))
        tried.append(rec)
        log(f"high mesh {pathlib.Path(g).name}: {rec['tris']} tris, body-to-high median {med:.2f} mm")
        if med < 1.0:
            hi_obj = o; rec["used"] = True
            break
        bpy.data.objects.remove(o)
    R["detail"] = dict(candidates=tried)
    if hi_obj is None:
        R["detail"]["skipped"] = "no TRELLIS mesh lines up with the body"
        return
    size = 4096
    img = bpy.data.images.new(f"{NAME}_master_body_N", size, size, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0.5, 0.5, 1.0, 0.0)
    mat = body.active_material
    nt = mat.node_tree
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.name = tn.label = "master_normal_tex"; tn.image = img
    nt.nodes.active = tn
    mods = [(m, m.show_viewport, m.show_render) for m in body.modifiers]
    for m, _, _ in mods:
        m.show_viewport = m.show_render = False
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
    sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
    select_only(body, hi_obj); bpy.context.view_layer.objects.active = body
    tb = time.time()
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_selected_to_active=True, cage_extrusion=0.006,
                        max_ray_distance=0.015, margin=16, use_clear=False)
    log(f"normal map baked in {time.time() - tb:.0f} s")
    for m, v, r in mods:
        m.show_viewport, m.show_render = v, r
    bpy.data.objects.remove(hi_obj)
    a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(-1, 4)
    hit = a[:, 3] > 0.5
    n = a[hit, :3] * 2 - 1
    ang = np.degrees(np.arccos(np.clip(n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-6), -1, 1)))
    a[~hit] = (0.5, 0.5, 1.0, 1.0); a[:, 3] = 1.0
    img.pixels.foreach_set(a.ravel())
    tex_dir.mkdir(parents=True, exist_ok=True)
    p = common.no_overwrite(tex_dir / f"{NAME.lower()}_master_body_N.png")
    img.filepath_raw = str(p); img.file_format = "PNG"; img.save(); img.pack()
    # wire: normal map -> the existing bump's Normal input (procedural detail stays on top)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.name = nm.label = "master_normal_map"; nm.uv_map = body.data.uv_layers.active.name
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    bump = next((x for x in nt.nodes if x.type == "BUMP"), None)
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    if bump is not None:
        nt.links.new(nm.outputs["Normal"], bump.inputs["Normal"])
    else:
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    R["detail"].update(normal_map=str(p), size=size, covered=round(float(hit.mean()), 3),
                       mean_tilt_deg=round(float(ang.mean()), 2), p95_tilt_deg=round(float(np.percentile(ang, 95)), 1),
                       wired_into="Bump.Normal" if bump else "BSDF.Normal", head="untouched (its source does not line up; keys kept)")
    log(f"normal map: {hit.mean() * 100:.0f} % of texels, mean tilt {ang.mean():.1f} deg -> {p}")


# ==== glTF export with plain PBR materials ===================================================================================
def gltf_export(path, rig, meshes):
    swaps = []
    for o in meshes:
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            imgs = {n.name: n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
            if "Image Texture" not in imgs:
                continue
            s = bpy.data.materials.new(m.name + "_gltf"); s.use_nodes = True
            nt = s.node_tree; bs = nt.nodes["Principled BSDF"]
            c = nt.nodes.new("ShaderNodeTexImage"); c.image = imgs["Image Texture"].image
            nt.links.new(c.outputs["Color"], bs.inputs["Base Color"])
            if "Image Texture.001" in imgs:
                mr = nt.nodes.new("ShaderNodeTexImage"); mr.image = imgs["Image Texture.001"].image
                sp = nt.nodes.new("ShaderNodeSeparateColor")
                nt.links.new(mr.outputs["Color"], sp.inputs[0])
                nt.links.new(sp.outputs[1], bs.inputs["Roughness"]); nt.links.new(sp.outputs[2], bs.inputs["Metallic"])
            if "master_normal_tex" in imgs:
                nn = nt.nodes.new("ShaderNodeTexImage"); nn.image = imgs["master_normal_tex"].image
                nm = nt.nodes.new("ShaderNodeNormalMap")
                nt.links.new(nn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
            swaps.append((o, i, m, s)); slot.material = s
    bpy.ops.object.select_all(action="DESELECT")
    for o in [rig] + meshes:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    path = common.no_overwrite(path)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_def_bones=True,
                              export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
                              export_image_format="AUTO", export_apply=False, export_yup=True,
                              export_morph=True, export_morph_animation=True, export_optimize_animation_size=True,
                              export_anim_slide_to_zero=True)
    for o, i, m, s in swaps:
        o.material_slots[i].material = m
        bpy.data.materials.remove(s)
    return path


# ==== 5. checks ===============================================================================================================
class Shooter:
    def __init__(self, size, samples):
        sc = common.studio_scene(size=size, samples=samples)
        sc.render.resolution_y = size
        sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
        self.sc = sc
        cd = bpy.data.cameras.new("chk_cam"); self.cam = bpy.data.objects.new("chk_cam", cd); sc.collection.objects.link(self.cam)
        sc.camera = self.cam
        td = bpy.data.curves.new("chk_label", "FONT"); td.size = 0.03
        self.txt = bpy.data.objects.new("chk_label", td); sc.collection.objects.link(self.txt)
        tm = bpy.data.materials.new("chk_label"); tm.use_nodes = True
        em = tm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 1, 0.85, 1)
        tm.node_tree.links.new(em.outputs[0], tm.node_tree.nodes["Material Output"].inputs[0]); td.materials.append(tm)
        self.txt.parent = self.cam

    def shot(self, path, tgt, frm, dist, lens, label):
        self.cam.data.lens = lens
        self.cam.location = Vector(tgt) + Vector(frm).normalized() * dist
        self.cam.rotation_euler = (Vector(tgt) - self.cam.location).to_track_quat("-Z", "Y").to_euler()
        w = 36 / lens                                     # sensor / focal = view size at 1 m (the longer side)
        rx, ry = self.sc.render.resolution_x, self.sc.render.resolution_y
        vx, vy = w * rx / max(rx, ry), w * ry / max(rx, ry)
        self.txt.data.size = 0.045 * vx
        self.txt.location = (-0.47 * vx, 0.44 * vy - 0.045 * vx, -1.0)
        self.txt.data.body = label
        self.sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        return str(path)


def grip_bow(P, AL):
    """anim_library's preview bow, turned and moved so the middle of its grip sits at the origin, then attached to the
    left fist. make_props bends the bow 0.14 m along -Y and keeps the origin on the chord between the tips, so
    attach_props puts the grip at the wrist with the tips toward the target. Turned 180 degrees about its long axis and
    moved back by the bend, the shaft runs through the closed fingers and the tips lean back toward the archer."""
    props = AL.make_props(P, ["bow"])
    bow = props["bow"][0]
    bow.data.transform(Matrix.Translation((0, -0.14 * P.s, 0)) @ Matrix.Rotation(math.pi, 4, "Z"))
    AL.attach_props(P, props)
    return bow


def pose_cells(file_label, NAME, tmp, AL, size=400, samples=16):
    """render the check cells for the file that is open now; returns png paths and measured numbers"""
    rig = bpy.data.objects.get(f"{NAME}_rig") or next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_rig"))
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    head = bpy.data.objects.get(f"{NAME}_head")
    if head and head.data.shape_keys and head.data.shape_keys.animation_data:
        for tr in head.data.shape_keys.animation_data.nla_tracks:
            tr.mute = True
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    P = AL.Poser(rig, head)
    sh = Shooter(size, samples)
    cells, nums = [], {}
    bow = grip_bow(P, AL); bow.hide_render = True
    # fist
    P.begin(); P.fingers("L", 90, thumb=55); P.apply_face(); bpy.context.view_layer.update()
    tips = [P.wp(f"DEF-{f}.03.L", tail=True) for f in FINGERS]
    pc = (P.wp("DEF-hand.L") + P.wp("DEF-f_middle.01.L")) / 2
    nums["fist_tip_to_palm_mm"] = round(sum((t - pc).length for t in tips) / 4 * 1000, 1)
    t = P.wp("DEF-hand.L", tail=True)
    cells.append(sh.shot(tmp / f"{file_label}_fist.png", t, (1, -0.55, 0.15), 0.42, 85, f"{file_label}: fist"))
    cells.append(sh.shot(tmp / f"{file_label}_fist_front.png", t, (0.15, -1, -0.1), 0.42, 85, f"{file_label}: fist, front"))
    # bow grip
    P.begin(); P.fingers("L", 82, thumb=50); P.apply_face(); bow.hide_render = False; bpy.context.view_layer.update()
    cells.append(sh.shot(tmp / f"{file_label}_grip.png", t, (1, -0.7, 0.25), 0.45, 85, f"{file_label}: bow grip"))
    bow.hide_render = True
    # lunge (spear_thrust at full extension)
    P.begin(); AL.spear_thrust(P, 0.75); P.apply_face(); bpy.context.view_layer.update()
    c = P.wp("DEF-spine")
    cells.append(sh.shot(tmp / f"{file_label}_lunge.png", Vector((c.x, c.y, 0.55 * P.s)), (1, -0.25, 0.08), 2.9, 50,
                         f"{file_label}: lunge (spear_thrust)"))
    cells.append(sh.shot(tmp / f"{file_label}_lunge_back.png", Vector((c.x, c.y, 0.55 * P.s)), (-0.6, 1, 0.1), 2.9, 50,
                         f"{file_label}: lunge, back"))
    # face close-up, rage
    P.begin(); P.face(brow_angry=1.0, frown=0.6, jaw_open=0.45, mouth_wide=0.55); P.apply_face(); bpy.context.view_layer.update()
    hd = P.wp("DEF-spine.006") + Vector((0, -0.02, 0.12 * P.s))
    cells.append(sh.shot(tmp / f"{file_label}_face.png", hd, (0.35, -1, 0.05), 0.62, 85, f"{file_label}: face, rage"))
    # surface detail, rest pose
    P.begin(); P.apply_face(); bpy.context.view_layer.update()
    cells.append(sh.shot(tmp / f"{file_label}_detail.png", Vector((0.05, -0.05, 1.12 * P.s)), (0.5, -1, 0.15), 0.85, 70,
                         f"{file_label}: surface detail"))
    bpy.data.objects.remove(bow)
    return cells, nums


def mp4(NAME, out, tmp, AL, reel, s=1.0):
    """bow_draw then emote_rage, 480x640 on twos at 12 fps, from the master that is open now"""
    rig = bpy.data.objects[f"{NAME}_rig"]; head = bpy.data.objects.get(f"{NAME}_head")
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = False
    P = AL.Poser(rig, head)
    bow = grip_bow(P, AL)
    for tr in rig.animation_data.nla_tracks:
        tr.mute = False
    if head and head.data.shape_keys and head.data.shape_keys.animation_data:
        for tr in head.data.shape_keys.animation_data.nla_tracks:
            tr.mute = False
    sh = Shooter(480, 10)
    sh.sc.render.resolution_x, sh.sc.render.resolution_y = 480, 640
    sh.sc.render.use_persistent_data = True
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.object; g.name = "chk_ground"
    gm = bpy.data.materials.new("chk_ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.36, 0.3, 1)
    g.data.materials.append(gm)
    d = tmp / "mp4"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    i = 0
    for clip in ("bow_draw", "emote_rage"):
        r0, n = reel[clip]
        bow.hide_render = clip != "bow_draw"
        for f in range(1, n + 1, 2):
            bpy.context.scene.frame_set(r0 + f - 1)
            c = P.wp("DEF-spine")
            if clip == "bow_draw":
                tgt = Vector((c.x + 0.1 * s, c.y, 0.95 * s)); frm, dist, lens = (0.75, -1, 0.12), 3.4 * s, 50
            else:
                tgt = Vector((c.x, c.y, 1.42 * s)); frm, dist, lens = (0.3, -1, 0.04), 1.55 * s, 50
            sh.shot(d / f"{i:04d}.png", tgt, frm, dist, lens, f"{NAME.lower()}_master  {clip}  f{f}")
            i += 1
    bpy.data.objects.remove(bow)
    path = common.no_overwrite(out / "checks" / f"{NAME.lower()}_master_bow_rage.mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(d / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", str(path)], check=False)
    return path, i


def mesh_numbers(NAME):
    out = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(NAME + "_") and not o.name.startswith("WGT"):
            out[o.name] = dict(common.stats(o), shape_keys=len(o.data.shape_keys.key_blocks) - 1 if o.data.shape_keys else 0)
    rig = bpy.data.objects[f"{NAME}_rig"]
    out["rig"] = dict(bones=len(rig.data.bones), deform=sum(b.use_deform for b in rig.data.bones),
                      emotion_props=sorted(k for k in rig.keys() if k.startswith("emotion_")))
    return out


# ==== main ====================================================================================================================
def main():
    a = common.argv()
    opts = {"--before": None, "--out": None, "--stage": "all", "--geo": None, "--master": None}
    highs = []
    pos = []
    i = 0
    while i < len(a):
        if a[i] == "--high":
            highs.append(a[i + 1]); i += 2
        elif a[i] in opts:
            opts[a[i]] = a[i + 1]; i += 2
        else:
            pos.append(a[i]); i += 1
    if len(pos) < 2:
        raise SystemExit(__doc__)
    src, NAME = pathlib.Path(pos[0]).resolve(), pos[1].upper()
    name = NAME.lower()
    out = pathlib.Path(opts["--out"]) if opts["--out"] else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/prod/master") / name; tmp.mkdir(parents=True, exist_ok=True)
    cast = REPO / "studio" / "cast" / name
    if not highs:
        highs = [cast / "model" / "trellis_out" / f"{name}_front_v3_1536_s2.glb", cast / "model" / "trellis_out" / f"{name}_web_front_1536.glb"]
    before = pathlib.Path(opts["--before"]) if opts["--before"] else next(iter(sorted((cast / "model" / "rig").glob(f"{name}_hero_v4.blend"))), src)
    stage = opts["--stage"]
    import anim_library as AL
    R = dict(input=str(src), name=NAME, before=str(before))
    rep_path = tmp / "report_parts.json"
    if rep_path.exists() and stage != "all" and stage != "geo":
        R.update(json.loads(rep_path.read_text()))
    # ---- geo -----------------------------------------------------------------------------------------------------------------
    geo = pathlib.Path(opts["--geo"]) if opts["--geo"] else tmp / f"{name}_master_geo.blend"
    if stage in ("all", "geo"):
        tg = time.time()
        common.load(src)
        addon_utils.enable("rigify", default_set=True)
        rig = bpy.data.objects[f"{NAME}_rig"]; body = bpy.data.objects[f"{NAME}_body"]
        head = bpy.data.objects.get(f"{NAME}_head")
        meta = bpy.data.objects.get("metarig") or next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not rig)
        for o in list(bpy.data.objects):
            if o.type in ("CAMERA", "LIGHT"):
                bpy.data.objects.remove(o)
        R["before_numbers"] = mesh_numbers(NAME)
        hand_tpl = body.active_material.copy(); hand_tpl.name = f"{NAME}_hand_tpl"
        P = AL.Poser(rig, head)
        LUNGES = [("spear_thrust", 0.75), ("sword_thrust", 0.72)]
        R["dhoti_stretch_before"] = lunge_stretch(body, P, AL, LUNGES)
        log("stretch before", R["dhoti_stretch_before"])
        if "detail" not in os.environ.get("MASTER_SKIP", ""):         # MASTER_SKIP=detail: quicker test runs
            detail_bake(body, rig, NAME, highs, out / "textures", R)
        fit = refit_fingers(rig, meta)
        dhoti_fix(body, rig, R)
        hm = build_hands(body, rig, fit, hand_tpl, NAME, out / "textures", R)
        bpy.data.materials.remove(hand_tpl)
        P = AL.Poser(rig, head)
        R["dhoti_stretch_after"] = lunge_stretch(body, P, AL, LUNGES)
        log("stretch after", R["dhoti_stretch_after"])
        R["geo_numbers"] = mesh_numbers(NAME)
        R["geo_seconds"] = round(time.time() - tg, 1)
        if geo.exists():
            geo.unlink()
        bpy.ops.wm.save_as_mainfile(filepath=str(geo), compress=True)
        log("geo saved", geo)
        rep_path.write_text(json.dumps(R, indent=1, default=str))
    # ---- anim ----------------------------------------------------------------------------------------------------------------
    master = pathlib.Path(opts["--master"]) if opts["--master"] else None
    if stage in ("all", "anim"):
        ta = time.time()
        anim_out = tmp / "anim"; shutil.rmtree(anim_out, ignore_errors=True); anim_out.mkdir(parents=True)
        argv0 = sys.argv
        sys.argv = ["anim_library.py", str(geo), NAME, "--out", str(anim_out)]
        try:
            AL.main()                                                     # the 38-clip library, called, not copied
        finally:
            sys.argv = argv0
        aj = sorted(anim_out.glob(f"{name}_anim*.json"), key=lambda p: p.stat().st_mtime)[-1]
        AR = json.loads(aj.read_text())
        R["anim"] = dict(clips=len(AR["clips"]), keys_total=AR.get("keys_total"), report=str(aj),
                         clip_list=[dict(name=c["name"], frames=c["frames"], reel=c["reel"], loop=c["loop"],
                                         foot_slide_max_mps=c["foot_slide_max_mps"], hand_in_body_frames=c["hand_in_body_frames"],
                                         leg_overstretch_frames=c["leg_overstretch_frames"]) for c in AR["clips"]])
        R["anim_seconds"] = round(time.time() - ta, 1)
        # the file open now is the geo file plus every action: that is the master
        for o in bpy.data.objects:
            if o.name.startswith(("PREVIEW_",)):
                bpy.data.objects.remove(o)
        rig = bpy.data.objects[f"{NAME}_rig"]
        rig["master"] = json.dumps(dict(source=str(src), script="hero_master.py", written=time.strftime("%Y-%m-%d %H:%M")))
        master = common.save(out / f"{name}_master.blend")
        meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name in (f"{NAME}_body", f"{NAME}_head")]
        tg = time.time()
        try:
            glb = gltf_export(out / f"{name}_master.glb", rig, meshes)
            R["glb"] = str(glb); R["glb_mb"] = round(glb.stat().st_size / 1e6, 1)
            log(f"glb {glb} {R['glb_mb']} MB in {time.time() - tg:.0f} s")
        except Exception as e:                                            # noqa: BLE001 (keep the blend, report it)
            R["glb_error"] = repr(e); log("glb export failed", e)
        R["master"] = str(master)
        R["master_numbers"] = mesh_numbers(NAME)
        R["actions"] = sorted(a_.name for a_ in bpy.data.actions if a_.users or a_.use_fake_user)
        rep_path.write_text(json.dumps(R, indent=1, default=str))
    # ---- checks --------------------------------------------------------------------------------------------------------------
    if stage in ("all", "checks"):
        tc = time.time()
        master = master or pathlib.Path(R.get("master", out / f"{name}_master.blend"))
        cdir = tmp / "cells"; cdir.mkdir(exist_ok=True)
        common.load(before)
        b_cells, b_nums = pose_cells("before", NAME, cdir, AL)
        common.load(master)
        a_cells, a_nums = pose_cells("master", NAME, cdir, AL)
        sheet = common.no_overwrite(out / "checks" / f"{name}_master_before_after.jpg")
        sheet.parent.mkdir(parents=True, exist_ok=True)
        common.contact_sheet(b_cells + a_cells, sheet, cols=len(b_cells))
        R["checks"] = dict(sheet=str(sheet), before=b_nums, master=a_nums)
        reel = {c["name"]: (c["reel"][0], c["frames"][1]) for c in R["anim"]["clip_list"]}
        H = float(bpy.data.objects[f"{NAME}_rig"].data.bones["DEF-spine.006"].tail_local.z)
        mp, nfr = mp4(NAME, out, tmp, AL, reel, s=H / 1.9)
        R["checks"].update(mp4=str(mp), mp4_frames=nfr)
        R["checks_seconds"] = round(time.time() - tc, 1)
        # qa.py on the master (its own process)
        qa = subprocess.run(["nice", "-n", "10", sys.executable, "-I", str(HERE / "qa.py"), str(master), f"{name}_master", "--out", str(out),
                             "--tag", NAME, "--views", "4", "--size", "280"], capture_output=True, text=True)
        R["qa"] = dict(exit=qa.returncode, tail=qa.stdout.strip().splitlines()[-12:])
        rep_path.write_text(json.dumps(R, indent=1, default=str))
    if stage == "all" or stage == "checks":
        R["seconds_total"] = round(time.time() - T0, 1)
        common.report(common.no_overwrite(out / f"{name}_master.json"), R)


if __name__ == "__main__":
    main()
