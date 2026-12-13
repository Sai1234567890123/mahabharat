#!/usr/bin/env python3
"""Stage 3 of the production pipeline: rig any humanoid <NAME>_body with a Rigify human rig, no hand-measured constants.

  python3 -I body_rig.py IN.blend NAME [--height 1.9] [--out DIR] [--joints joints.json] [--detect-only]
                         [--weights auto|heat|distance] [--no-checks]

  IN.blend   a stage 2 file (<name>_textured.blend) or any .blend holding <NAME>_body (metres, Z up, facing -Y, his left
             +X, feet at z 0). <NAME>_body_LOD1/_LOD2, if present, are skinned too; <NAME>_high is left alone.
  NAME       asset id, for example karna (objects are <NAME upper-case>_body, <NAME>_rig).
  --height   scale the body (and its LODs) to this height first; default: keep the height it has.
  --out      output folder; default /mnt/project-files/production_assets/<name>/ (env PROD_OUT changes the root).
  --joints   JSON file of joint fixes in metres, for example {"elbow": [0.33, -0.02, 1.17], "neck": 1.50}. Keys are the
             ones written to <name>_joints.json (left side only; the right side is mirrored). Point keys take [x, y, z],
             height keys (hip_z, crotch, neck, chin, head_base) take a number.
  --detect-only  write the joints file and the joint check picture, then stop (for fixing joints by hand).
  --weights  auto (default): on a clean quad mesh Blender bone heat is tried, kept inside the body parts below, and
             scored against the distance weights on the stress poses; the better one is used. On fused TRELLIS meshes
             (split seams, triangles) bone heat is skipped. heat or distance forces one.

What it does
  1. Joints from the mesh itself. The surface is sampled, voxelised (H/200) and filled, then read in slices: the arms
     from the front silhouette (the runs of each row outside the body run, below the armpit), the shoulder from the
     shoulder top and the gap between torso and arm at the armpit, the wrist as the thinnest point of the arm's cross-
     section profile, the elbow at 56.5 % of shoulder-wrist (Karna's fit), the finger tips as the far end of the arm,
     the palm plane from the flattest axis of the hand; the legs from the crotch gap (or a proportion when a dhoti or
     skirt hides it), the ankle as the thinnest point (front to back) of the lower leg above the foot, toes and heel from
     the foot slab; the neck where the front of the body steps back most under the head, the chin where it steps forward
     again, the crown as the top. Each joint is checked against Karna's hand-fitted proportions (karna_rig.py) in a
     body-relative frame (upper body from the neck, legs from the hips, front-back from the hips, so crowns and quivers do
     not matter); a joint far off is replaced by Karna's proportion with a warning in the report. --joints fixes win.
     Elbows and knees are then put in a clean front-back bend plane (elbow a little behind, knee a little in front).
  2. Rigify human metarig without face and breast bones, fitted to the joints (the finger template turned, rolled onto
     the detected palm plane and scaled onto the hand, its bone rolls kept), then generated as <NAME>_rig
     (enabled through addon_utils).
  3. Skin weights (the distance method of karna_rig.py, made safer for fused TRELLIS meshes):
     - vertices closer than 0.5 mm (TRELLIS splits the skin at every UV seam) are merged for the weights only, so seams
       cannot tear; vertex pairs closer than 4 mm with no edge between them (armour over skin, double shells) are
       coupled in the smoothing, so layers move together;
     - every vertex gets a body part (arm L/R, leg L/R, core) by growing the parts along the mesh from the vertices that
       clearly belong to one, so a hanging hand does not drag the dhoti it touches; part borders blend over ~4 cm;
     - inside a part the weights follow the bone chain (spine, arm, leg): each bone is full at its middle and hands over
       to the next around the joint, by where the vertex projects onto the chain, so outer armour and the skin under it
       get the same weights (no poke-through on twists); head and hand are rigid from just past their joint; shoulder
       and pelvis bones blend in by distance on their own side; fingers by inverse distance inside the hand;
     - masks as in karna_rig.py: arm bones let go inside the shoulder joint and on the torso's side wall (the cuirass
       stays with the chest and shoulder bones), finger bones let go behind the knuckles (the palm stays with the hand
       bone), and the jaw and beard ride the head, not the neck; then smoothing along the mesh, 4 bones per vertex.
     The armature modifier uses preserve volume (dual quaternion: no candy-wrapper collapse); Rigify's two-segment
     B-bone arms and legs (DEF-upper_arm.L and .001 ...) are the twist helpers. LODs are skinned the same way.
  4. Deformation check: rest and four stress poses (arms up with the collarbones lifted, deep lunge on IK legs, chest
     twist with a head turn, fists with the forearms twisted 70 degrees) rendered in clay (front and three-quarter),
     close-ups of shoulder, hips, neck and hands, and per pose the share of edges squashed below 55 % or stretched
     over 180 % and the largest gap opening at merged seams, all in the report.
  5. Game export: <name>_rigged.glb with the body on a plain skeleton of the DEF bones only (each parented to its
     nearest DEF ancestor through the rig's ORG chain, one root DEF-spine, no constraints, no B-bones), named
     <NAME>_rig in the file.

Writes (never overwriting, _v2 ... added): OUT/<name>_rigged.blend, OUT/<name>_rigged.glb, OUT/<name>_rigged.json
(report), OUT/<name>_joints.json (detected joints, editable for --joints), OUT/checks/<name>_rig_*.png|jpg,
and OUT/STAGE3_DONE when the blend is written.
"""
import argparse, heapq, json, math, os, pathlib, sys, time

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

T0 = time.time()
ap = argparse.ArgumentParser(description="Stage 3: rig a humanoid <NAME>_body with Rigify")
ap.add_argument("blend"); ap.add_argument("name")
ap.add_argument("--height", type=float, default=None)
ap.add_argument("--out", default=None)
ap.add_argument("--joints", default=None)
ap.add_argument("--detect-only", action="store_true")
ap.add_argument("--weights", choices=("auto", "heat", "distance"), default="auto")
ap.add_argument("--no-checks", action="store_true")
A = ap.parse_args(common.argv())
NAME = A.name.upper()
name = A.name.lower()
OUT = pathlib.Path(A.out) if A.out else common.out_dir(name)
OUT.mkdir(parents=True, exist_ok=True)
CHK = OUT / "checks"
CHK.mkdir(exist_ok=True)
WARN = []


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def warn(msg):
    WARN.append(msg)
    log("WARNING:", msg)


def select_only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]


def verts(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(n, 3)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ==== 0. load =============================================================================================================
import addon_utils  # noqa: E402

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A.blend))       # not resolve(): keep the /mnt/project-files path
addon_utils.enable("rigify", default_set=True)
scene = bpy.context.scene
IMG_ABS = {im.name: os.path.normpath(bpy.path.abspath(im.filepath)) for im in bpy.data.images
           if im.source == "FILE" and im.filepath and not im.packed_file}
if f"{NAME}_body" not in bpy.data.objects:
    raise SystemExit(f"no {NAME}_body in {A.blend}")
body = bpy.data.objects[f"{NAME}_body"]
lods = [bpy.data.objects[n] for n in (f"{NAME}_body_LOD1", f"{NAME}_body_LOD2") if n in bpy.data.objects]
LOD_NAMES = [o.name for o in lods]
for o in [body] + lods:                                   # transforms applied, old rigging removed
    for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
        o.modifiers.remove(m)
    o.vertex_groups.clear()
    if o.parent or o.matrix_world != Matrix.Identity(4):
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        if o.data.shape_keys is None:
            select_only(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        else:
            warn(f"{o.name} has shape keys and a transform; transform left in place")
co = verts(body) @ np.array(body.matrix_world.to_3x3()).T + np.array(body.matrix_world.translation)
H0 = float(co[:, 2].max() - co[:, 2].min())
if A.height and abs(A.height / H0 - 1) > 0.005:
    s = A.height / H0
    for o in [body] + lods:
        c = verts(o)
        c[:, 2] -= co[:, 2].min()
        o.data.vertices.foreach_set("co", (c * s).ravel()); o.data.update()
    co = verts(body)
    log(f"scaled {H0:.3f} m -> {A.height} m")
H = float(co[:, 2].max())
K = H / 1.9                                               # Karna's joints were fitted on a 1.9 m body
log(f"{NAME}_body: {len(body.data.vertices)} verts, {len(body.data.polygons)} faces, height {H:.3f} m, LODs {len(lods)}")

# ==== 1. joints from the mesh =============================================================================================
# Karna's hand-fitted joints (karna_rig.py, 1.9 m body), used for the sanity checks and as the fallback
KARNA = dict(shoulder=(0.20, 0.0, 1.41), elbow=(0.332, -0.02, 1.172), wrist=(0.436, -0.06, 0.993),
             hand_tip=(0.49, -0.12, 0.72), hip=(0.095, 0.0, 0.98), knee=(0.125, -0.01, 0.52), ankle=(0.15, 0.045, 0.09),
             toe_base=(0.16, -0.09, 0.03), toe_tip=(0.17, -0.18, 0.02), heel=(0.15, 0.115, 0.0),
             neck=1.50, chin=1.54, hip_z=0.98)
TOL = dict(shoulder=0.05, elbow=0.08, wrist=0.10, hand_tip=0.14, hip=0.045, knee=0.05, ankle=0.035, toe_base=0.05,
           toe_tip=0.06, heel=0.05, neck=0.045, chin=0.05, hip_z=0.05)   # share of H


def tri_arrays(o):
    me = o.data
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    return t.reshape(-1, 3)


def voxelize(c, tris, res):
    """solid occupancy grid of a (possibly leaky, fused) surface: area-sampled points, one voxel of closing, outside
    flood-filled from the border, inside = the rest, then eroded back by one voxel"""
    a, b, d = c[tris[:, 0]], c[tris[:, 1]], c[tris[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, d - a), axis=1)
    n = int(min(4e6, area.sum() / (res * 0.35) ** 2))
    rng = np.random.default_rng(7)
    pick = rng.choice(len(tris), n, p=area / area.sum())
    u, v = rng.random(n, np.float32), rng.random(n, np.float32)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    pts = a[pick] + (b[pick] - a[pick]) * u[:, None] + (d[pick] - a[pick]) * v[:, None]
    pts = np.vstack([pts, c])
    lo = c.min(0) - 2 * res
    shape = tuple(((c.max(0) + 2 * res - lo) / res).astype(int) + 1)
    surf = np.zeros(shape, bool)
    ij = ((pts - lo) / res).astype(int)
    surf[ij[:, 0], ij[:, 1], ij[:, 2]] = True

    def dil(g):
        o = g.copy()
        o[1:] |= g[:-1]; o[:-1] |= g[1:]; o[:, 1:] |= g[:, :-1]; o[:, :-1] |= g[:, 1:]; o[:, :, 1:] |= g[:, :, :-1]; o[:, :, :-1] |= g[:, :, 1:]
        return o
    wall = dil(surf)
    ext = np.zeros(shape, bool)
    ext[0], ext[-1], ext[:, 0], ext[:, -1], ext[:, :, 0], ext[:, :, -1] = True, True, True, True, True, True
    ext &= ~wall
    free = ~wall
    for _ in range(2000):
        nxt = dil(ext) & free
        if nxt.sum() == ext.sum():
            break
        ext = nxt
    solid = ~ext & ~dil(ext) | surf                      # erode the closing shell, keep the surface itself
    return solid, lo


def runs(row):
    """(start, end) index pairs of the True runs of a 1-D bool array, end inclusive"""
    d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1))


def label2d(mask):
    """4-connected components of a 2-D bool array (small grids): label array, 0 = background"""
    lab = np.zeros(mask.shape, np.int32)
    nl = 0
    for start in zip(*np.nonzero(mask)):
        if lab[start]:
            continue
        nl += 1
        stack = [start]
        lab[start] = nl
        while stack:
            i, j = stack.pop()
            for p, q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= p < mask.shape[0] and 0 <= q < mask.shape[1] and mask[p, q] and not lab[p, q]:
                    lab[p, q] = nl
                    stack.append((p, q))
    return lab, nl


def detect_joints(c, tris):
    res = H / 200
    G, lo = voxelize(c, tris, res)
    nx, ny, nz = G.shape
    X = lo[0] + (np.arange(nx) + 0.5) * res
    Y = lo[1] + (np.arange(ny) + 0.5) * res
    Z = lo[2] + (np.arange(nz) + 0.5) * res
    zi = lambda z: int(np.clip(round((z - lo[2]) / res - 0.5), 0, nz - 1))
    xi = lambda x: int(np.clip(round((x - lo[0]) / res - 0.5), 0, nx - 1))
    F = G.any(1)                                          # front silhouette [x, z]
    J, src, info = {}, {}, {}

    # ---- arms: lateral runs of the front silhouette, both sides, mirrored and averaged -------------------------------
    arm_mask = np.zeros_like(F)
    sides = {}
    x0 = xi(0.0)
    for sx in (1, -1):
        lat = np.zeros_like(F)
        for k in range(zi(0.25 * H), zi(0.86 * H)):
            row = F[x0:, k] if sx > 0 else F[x0::-1, k]
            rr = runs(row)
            if len(rr) < 2:
                continue
            for s0, s1 in rr[1:]:
                idx = np.arange(s0, s1 + 1)
                lat[(x0 + idx) if sx > 0 else (x0 - idx), k] = True
        lab, nl = label2d(lat)
        best, best_n = 0, 0
        for l in range(1, nl + 1):
            m = lab == l
            ks = np.nonzero(m.any(0))[0]
            if Z[ks.max()] > 0.55 * H and m.sum() > best_n:
                best, best_n = l, m.sum()
        if not best:
            warn(f"arm {'L' if sx > 0 else 'R'}: not separate from the body in the front view")
            continue
        m2 = lab == best
        arm_mask |= m2
        armpit = Z[np.nonzero(m2.any(0))[0].max()]
        ii, kk = np.nonzero(m2)
        vox = []
        for i, k in zip(ii, kk):
            js = np.nonzero(G[i, :, k])[0]
            vox.append(np.stack([np.full(len(js), X[i]), Y[js], np.full(len(js), Z[k])], 1))
        vox = np.concatenate(vox)
        vox[:, 0] *= sx                                   # work in his-left coordinates
        cen = vox.mean(0)
        u, s_, vt = np.linalg.svd(vox - cen, full_matrices=False)
        d = vt[0] if vt[0][2] < 0 else -vt[0]             # down the arm
        proj = (vox - cen) @ d
        tip = vox[proj > np.percentile(proj, 99.3)].mean(0)
        top = vox[proj < np.percentile(proj, 12)]         # upper arm just under the armpit
        top_c = top.mean(0)
        # shoulder top over the arm line: highest silhouette point in the column of the upper arm, below the neck
        col = xi(sx * top_c[0])
        zs = np.nonzero(F[col])[0]
        zs = zs[Z[zs] < 0.86 * H]
        sh_top = Z[zs.max()] if len(zs) else armpit + 0.08 * H
        sides[sx] = dict(vox=vox, d=d, tip=tip, top_c=top_c, top_y=float(np.median(top[:, 1])), armpit=armpit, sh_top=sh_top)
        log(f"arm {'L' if sx > 0 else 'R'}: armpit z {armpit:.3f}, shoulder top {sh_top:.3f}, tip {np.round(tip, 3)}")
    if sides:
        def avg(key):
            return np.mean([sides[s][key] for s in sides], 0)
        armpit, sh_top, tip = float(avg("armpit")), float(avg("sh_top")), avg("tip")
        if len(sides) == 2:
            info["arm_asymmetry_m"] = round(float(np.linalg.norm(sides[1]["tip"] - sides[-1]["tip"])), 3)
        vox = np.concatenate([sides[s]["vox"] for s in sides])
        # shoulder joint: down from the shoulder top by about half the arm's thickness, on the upper arm line
        sz = sh_top - 0.15 * (sh_top - armpit)
        # shoulder x: between the torso's side and the arm's inner edge at the armpit, moved in by the arm's half-width
        ka = zi(armpit)
        rr = runs(F[x0:, ka])
        gap = [(r0, r1) for r0, r1 in rr if r0 > 0]
        xb = X[x0 + rr[0][1]] if rr else 0.1 * H
        xa = X[x0 + gap[0][0]] if gap else xb
        info.update(torso_edge_at_armpit=round(float(xb), 3), arm_inner_at_armpit=round(float(xa), 3))
        sxp = (xb + xa) / 2
        xarm = X[x0 + (gap[0][0] + gap[0][1]) // 2] if gap else sxp + 0.03 * H
        cy = G[xi(xarm), :, zi(sz)]
        sy_cap = float((Y[cy].min() + Y[cy].max()) / 2) if cy.any() else 0.0
        sy = float(avg("top_y"))                          # the upper arm's own depth centre (capes and quivers ignored)
        info.update(shoulder_cap_y=round(sy_cap, 3), upper_arm_y=round(sy, 3))
        shoulder = np.array([sxp, sy, sz])
        L = np.linalg.norm(tip - shoulder)
        axis = (tip - shoulder) / L
        s = (vox - shoulder) @ axis
        bins = np.linspace(0, L, 61)
        area = np.array([((s >= bins[i]) & (s < bins[i + 1])).sum() for i in range(60)], float)
        cent = [vox[(s >= bins[i]) & (s < bins[i + 1])].mean(0) if area[i] else None for i in range(60)]
        mid = (bins[:-1] + bins[1:]) / 2 / L
        win = (mid > 0.60) & (mid < 0.80) & (area > 0)
        wi = int(np.nonzero(win)[0][np.argmin(area[win])]) if win.any() else int(0.72 * 60)
        wrist = cent[wi] if cent[wi] is not None else shoulder + axis * L * 0.72
        ef = 0.565 * mid[wi]                              # elbow at 56.5 % of shoulder-wrist (Karna's fit, human norm)
        ei = int(np.clip(round(ef * 60 - 0.5), 0, 59))
        elbow = cent[ei] if cent[ei] is not None else shoulder + axis * L * ef
        line_y = shoulder[1] + (wrist[1] - shoulder[1]) * (ef / mid[wi])
        elbow = elbow.copy()
        J.update(shoulder=shoulder, elbow=elbow, wrist=np.array(wrist), hand_tip=tip)
        src.update(shoulder="detected", elbow="detected", wrist="detected", hand_tip="detected")
        info.update(armpit=round(armpit, 3), shoulder_top=round(float(sh_top), 3), wrist_share=round(float(mid[wi]), 3))
        # palm plane: the flattest axis of the hand voxels
        hv = vox[(s > mid[wi] * L + 0.01 * H)]
        if len(hv) > 30:
            hv = hv - hv.mean(0)
            _, sv, vt2 = np.linalg.svd(hv, full_matrices=False)
            info["hand_flatness"] = round(float(sv[1] / max(sv[2], 1e-6)), 2)
            if sv[1] / max(sv[2], 1e-6) > 1.4:
                J["palm_normal"] = vt2[2]
                src["palm_normal"] = "detected"
    # ---- spine: neck, chin, crown from the side profile of the central column ------------------------------------------
    cx = np.abs(X) < 0.03 * H
    front = np.array([Y[np.nonzero(G[cx, :, k].any(0))[0]].min() if G[cx, :, k].any() else np.nan for k in range(nz)])
    ks = np.nonzero((Z > 0.72 * H) & (Z < 0.88 * H) & ~np.isnan(front))[0]
    if len(ks):
        kn = ks[np.nanargmax(front[ks])]
        neck = Z[kn]
        hk = np.nonzero((Z > neck) & (Z < 0.95 * H) & ~np.isnan(front))[0]
        fmin = np.nanmin(front[hk])
        thr = front[kn] - 0.35 * (front[kn] - fmin)
        above = hk[front[hk] < thr]
        chin = Z[above.min()] if len(above) else neck + 0.03 * H
        J.update(neck=float(neck), chin=float(chin), neck_front_y=float(front[kn]))
        src.update(neck="detected", chin="detected")
    # ---- legs ----------------------------------------------------------------------------------------------------------
    body_only = G & ~arm_mask[:, None, :]
    ccol = np.abs(X) < 0.012 * H
    fc = F[ccol].any(0) & ~arm_mask[ccol].any(0)
    crotch = None
    for k in range(zi(0.02 * H), zi(0.62 * H)):
        if fc[k:zi(0.62 * H)].all():
            crotch = Z[k]
            break
    info["crotch_raw"] = None if crotch is None else round(float(crotch), 3)
    if crotch is not None and 0.40 * H < crotch < 0.53 * H:
        J["crotch"] = float(crotch); src["crotch"] = "detected"
        J["hip_z"] = float(crotch + 0.045 * H); src["hip_z"] = "detected"
    else:
        J["hip_z"] = KARNA["hip_z"] * K; src["hip_z"] = "karna_ratio (crotch hidden by clothing)"
    hz = J["hip_z"]
    sl = body_only[:, :, zi(hz)]
    xs = X[np.nonzero(sl.any(1))[0]]
    halfw = float(np.median([xs.max(), -xs.min()])) if len(xs) else 0.17 * K
    ys = Y[np.nonzero(sl[np.abs(X) < 0.06 * H].any(0))[0]]
    hip_y = float(np.clip((ys.min() + ys.max()) / 2, -0.03 * H, 0.03 * H)) if len(ys) else 0.0
    J["hip"] = np.array([0.56 * halfw, hip_y, hz]); src["hip"] = "detected (0.56 of the hip half-width)"
    info["hip_half_width"] = round(halfw, 3)
    legx = X > 0.01 * H
    leg = body_only & legx[:, None, None]
    # foot slab
    kf = zi(0.035 * H)
    foot = leg[:, :, :kf + 1].any(2)
    fi, fj = np.nonzero(foot)
    if len(fj):
        toe_y = Y[fj].min()
        heel_y = Y[fj].max()
        toe_x = float(np.median(X[fi[Y[fj] < toe_y + 0.03 * H]]))
        # ankle: lowest point above the foot where the lower leg is near its thinnest (front to back)
        dep = []
        for k in range(zi(0.03 * H), zi(0.11 * H) + 1):
            yy = np.nonzero(leg[:, :, k].any(0))[0]
            dep.append((Z[k], (Y[yy].max() - Y[yy].min()) if len(yy) else np.inf, Y[yy].mean() if len(yy) else 0.0, k))
        dmin = min(d_[1] for d_ in dep)
        az, _, ay, ak = next(d_ for d_ in dep if d_[1] <= 1.3 * dmin)
        ii = np.nonzero(leg[:, :, ak].any(1))[0]
        yy = np.nonzero(leg[:, :, ak].any(0))[0]
        ankle = np.array([X[ii].mean(), (Y[yy].min() + Y[yy].max()) / 2, az])
        J["ankle"] = ankle; src["ankle"] = "detected"
        J["toe_tip"] = np.array([toe_x, toe_y + 0.004 * H, 0.011 * H]); src["toe_tip"] = "detected"
        J["toe_base"] = np.array([(ankle[0] + toe_x) / 2, ankle[1] + 0.6 * (toe_y - ankle[1]), 0.016 * H]); src["toe_base"] = "detected"
        J["heel"] = np.array([ankle[0], heel_y - 0.01 * H, 0.0]); src["heel"] = "detected"
        info["foot_length"] = round(float(heel_y - toe_y), 3)
        # knee: 48 % up from ankle to hip (Karna's fit), centred in the leg slice, a little in front of the line
        kz = ankle[2] + 0.483 * (hz - ankle[2])
        sl = leg[:, :, zi(kz)]
        ii, jj = np.nonzero(sl)
        if len(ii):
            kx = float(np.clip(X[ii].mean(), 0.6 * J["hip"][0], ankle[0] + 0.04 * H))
            ky = float((Y[jj].min() + Y[jj].max()) / 2)
            ly = J["hip"][1] + (ankle[1] - J["hip"][1]) * 0.517
            J["knee"] = np.array([kx, min(ky, ly - 0.006 * H), kz]); src["knee"] = "detected"
    # spine y: centre of the body's depth at each height, kept near the middle (quivers and back plates are ignored)
    def mid_y(z):
        sl = body_only[np.abs(X) < 0.06 * H, :, zi(z)].any(0)
        yy = np.nonzero(sl)[0]
        return float(np.clip(np.median(Y[yy]), -0.03 * H, 0.03 * H)) if len(yy) else 0.0
    J["_mid_y"] = mid_y
    return J, src, info, (G, lo, res, F, arm_mask)


tris = tri_arrays(body)
J, SRC, INFO, GRID = detect_joints(co, tris)
mid_y = J.pop("_mid_y")
INFO["height"] = round(H, 3)
OVR = json.loads(pathlib.Path(A.joints).read_text()) if A.joints else {}
for k, v in OVR.items():                                   # manual fixes win over detection and checks
    J[k] = np.array(v, float) if isinstance(v, (list, tuple)) else float(v)
    SRC[k] = "override"
if OVR:
    log("joint overrides:", list(OVR))


def check(k, ref, tol, why):
    """keep a detected joint if it is within tol (share of H) of Karna's proportion, else use the proportion"""
    ref = np.array(ref, float)
    if k in OVR:
        return
    if k not in J:
        J[k] = ref if ref.size > 1 else float(ref); SRC[k] = f"karna_ratio (not detected)"
        warn(f"{k}: not detected, Karna's proportion used ({why})")
        return
    dev = float(np.abs(np.array(J[k], float) - ref).max()) / H
    INFO.setdefault("karna_deviation_H", {})[k] = round(dev, 3)
    if dev > tol:
        warn(f"{k}: detected {np.round(J[k], 3).tolist()} is {dev:.3f} H from Karna's proportion "
             f"{np.round(ref, 3).tolist()} ({why}); proportion used")
        J[k] = ref if ref.size > 1 else float(ref); SRC[k] = f"karna_ratio (detected was {dev:.3f} H off)"


# Karna's proportions, compared in a body-relative frame: heads, crowns and quivers differ between heroes, so the upper
# body is checked relative to the neck height, the legs relative to the hip height, and front-back relative to the hips
check("neck", (KARNA["neck"] * K,), 0.08, "neck between 0.71 and 0.87 H")
check("hip_z", (KARNA["hip_z"] * K,), 0.05, "hip height")
dz = J["neck"] - KARNA["neck"] * K
yc = float(np.array(J["hip"])[1]) if "hip" in J else 0.0
hs = J["hip_z"] / (KARNA["hip_z"] * K)
up = lambda k: np.array(KARNA[k]) * K + np.array([0, yc, dz])
lowp = lambda k: np.array(KARNA[k]) * K * np.array([1, 1, hs]) + np.array([0, yc, 0])
check("chin", (KARNA["chin"] * K + dz,), 0.03, "relative to the neck")
for k in ("shoulder", "elbow", "wrist", "hand_tip"):
    check(k, up(k), TOL[k], "relative to the neck")
check("hip", lowp("hip"), TOL["hip"], "relative to the hips")
check("knee", lowp("knee"), TOL["knee"], "relative to the hips")
for k in ("ankle", "toe_base", "toe_tip", "heel"):
    check(k, np.array(KARNA[k]) * K + np.array([0, yc, 0]), TOL[k], "relative to the hips")
if J["chin"] <= J["neck"] + 0.005 * H:
    J["chin"] = J["neck"] + (KARNA["chin"] - KARNA["neck"]) * K; SRC["chin"] = "neck + Karna's neck-chin gap"
    warn("chin not above the neck; Karna's gap used")
if "head_base" not in OVR:
    J["head_base"] = J["chin"] + 0.025 * H; SRC["head_base"] = "chin + 0.025 H"
J["head_top"] = H


def bend_plane(a, m, b, toward, least):
    """put the middle joint m on the line a-b (same share along it) pushed off the line only along `toward` (the
    part of it square to the line), by at least `least`: the elbow and knee then bend in a clean front-back plane"""
    a, m, b, toward = (np.array(v, float) for v in (a, m, b, toward))
    ln = b - a
    u = ln / np.linalg.norm(ln)
    f = float(np.clip(np.dot(m - a, u) / np.linalg.norm(ln), 0.3, 0.7))
    on = a + ln * f
    t = toward - u * np.dot(toward, u)
    t /= np.linalg.norm(t)
    off = max(float(np.dot(m - on, t)), least)
    return on + t * off


for k, a_, b_, tw, least in (("elbow", "shoulder", "wrist", (0, 1, 0), 0.012 * H), ("knee", "hip", "ankle", (0, -1, 0), 0.014 * H)):
    if k not in OVR:
        J[k] = bend_plane(J[a_], J[k], J[b_], tw, least)
for k in ("shoulder", "elbow", "wrist", "hand_tip", "hip", "knee", "ankle", "toe_base", "toe_tip", "heel"):
    J[k] = np.array(J[k], float)
    J[k][0] = abs(J[k][0])
jout = {k: (np.round(v, 4).tolist() if isinstance(v, np.ndarray) else round(float(v), 4)) for k, v in J.items()}
jpath = common.no_overwrite(OUT / f"{name}_joints.json")
jpath.write_text(json.dumps(dict(joints=jout, source=SRC, info=INFO), indent=2))
log("joints:", json.dumps(jout))


def joint_picture(path):
    """front and side silhouettes with the joints marked (a quick look before the rig is built)"""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    G, lo, res, F, arm_mask = GRID
    S = G.any(0)
    sc = 3

    def img(sil, ax):
        a = np.where(sil.T[::-1], 150, 255).astype(np.uint8)
        im = Image.fromarray(a).convert("RGB").resize((a.shape[1] * sc, a.shape[0] * sc), Image.NEAREST)
        d = ImageDraw.Draw(im)
        pts = {k: v for k, v in J.items() if isinstance(v, np.ndarray) and len(v) == 3 and k != "palm_normal"}
        for k, p in pts.items():
            for sx in ((1, -1) if ax == 0 else (1,)):
                u = ((p[ax] * (sx if ax == 0 else 1)) - lo[ax]) / res * sc
                v = (a.shape[0] - (p[2] - lo[2]) / res) * sc
                d.ellipse([u - 4, v - 4, u + 4, v + 4], fill=(220, 30, 30))
                if sx == 1:
                    d.text((u + 6, v - 6), k, fill=(160, 0, 0))
        for k in ("neck", "chin", "hip_z", "head_base", "crotch"):
            if k in J:
                v = (a.shape[0] - (J[k] - lo[2]) / res) * sc
                d.line([0, v, 30, v], fill=(30, 30, 220), width=2)
                d.text((2, v - 12), k, fill=(30, 30, 200))
        return im
    a, b = img(F, 0), img(S, 1)
    im = Image.new("RGB", (a.width + b.width, max(a.height, b.height)), "white")
    im.paste(a, (0, 0)); im.paste(b, (a.width, 0))
    im.save(path)
    return path


jp = joint_picture(common.no_overwrite(CHK / f"{name}_rig_joints.png"))
log("joint picture", jp)
if A.detect_only:
    common.report(common.no_overwrite(OUT / f"{name}_joints_report.json"), dict(joints=jout, source=SRC, info=INFO, warnings=WARN))
    raise SystemExit(0)

# ==== 2. metarig, fitted, generated =========================================================================================
SPINE = ["spine", "spine.001", "spine.002", "spine.003", "spine.004", "spine.005", "spine.006"]
z0 = J["hip_z"] + 0.01 * H
n0 = J["neck"] - 0.005 * H
hb = max(J["head_base"], n0 + 0.04 * H)
SPINE_Z = list(np.linspace(z0, n0, 5)) + [(n0 + hb) / 2, hb, H]
SPINE_P = [Vector((0.0, mid_y(z), z)) for z in SPINE_Z[:-1]] + [Vector((0.0, mid_y(hb), H))]
V = lambda a: Vector(tuple(float(x) for x in a))
SH, EL, WR, TIP = V(J["shoulder"]), V(J["elbow"]), V(J["wrist"]), V(J["hand_tip"])
HIP, KNEE, ANK, TB, TT, HEEL = V(J["hip"]), V(J["knee"]), V(J["ankle"]), V(J["toe_base"]), V(J["toe_tip"]), V(J["heel"])
fw = 0.026 * H                                              # half the heel width (Karna 0.05 m)

bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.object
meta.name = "metarig"
bpy.ops.object.mode_set(mode="EDIT")
eb = meta.data.edit_bones


def descendants(b):
    out = []
    for c_ in b.children:
        out += [c_] + descendants(c_)
    return out


doomed = set()
for root in ("face", "breast.L", "breast.R"):               # the face moves by shape keys (stage 4), not bones
    if root in eb:
        doomed |= {root} | {b.name for b in descendants(eb[root])}
for n in doomed:
    eb.remove(eb[n])
connected = {b.name: b.use_connect for b in eb}
for b in eb:
    b.use_connect = False


def put(nm, h, t):
    if nm in eb:
        eb[nm].head, eb[nm].tail = h, t


for i, n in enumerate(SPINE):
    put(n, SPINE_P[i], SPINE_P[i + 1])
# hand: the template turned onto wrist -> finger tips, rolled so its palm matches the detected palm plane, scaled
hand = eb["hand.L"]
h0 = hand.head.copy()
tips = [b for b in descendants(hand) if b.name.startswith(("f_middle.03", "f_index.03", "f_ring.03", "f_pinky.03"))]
old = sum((b.tail for b in tips), Vector()) / len(tips) - h0
new = TIP - WR
rot = old.normalized().rotation_difference(new.normalized()).to_matrix()
kn = [eb[f"{f}.01.L"].head - h0 for f in ("f_index", "f_pinky")]
tmpl_n = (rot @ old.normalized()).cross(rot @ (kn[1] - kn[0])).normalized()   # template palm normal after the turn
if "palm_normal" in J:
    pn = V(J["palm_normal"])
    ax_ = new.normalized()
    pn = (pn - ax_ * pn.dot(ax_)).normalized()
    if pn.dot(tmpl_n) < 0:
        pn = -pn
    ang = tmpl_n.angle(pn)
    sgn = 1 if tmpl_n.cross(pn).dot(ax_) > 0 else -1
    ang = min(ang, math.radians(35))                        # a lumpy hand only nudges the template
    rot = Matrix.Rotation(sgn * ang, 3, ax_) @ rot
    INFO["palm_roll_deg"] = round(math.degrees(sgn * ang), 1)
sc_ = new.length / old.length
fingers = [(b.name, b.head.copy(), b.tail.copy(), b.z_axis.copy()) for b in descendants(hand)]
hz_old = hand.z_axis.copy()
for n, (h, t) in {
    "shoulder.L": (Vector((0.016 * H, mid_y(SH.z), SH.z + 0.021 * H)), SH),
    "upper_arm.L": (SH, EL), "forearm.L": (EL, WR), "hand.L": (WR, WR + new * 0.35),
    "pelvis.L": (Vector((0.0, SPINE_P[0].y, z0)), Vector((0.053 * H, SPINE_P[0].y, z0 + 0.037 * H))),
    "thigh.L": (HIP, KNEE), "shin.L": (KNEE, ANK), "foot.L": (ANK, TB), "toe.L": (TB, TT),
    "heel.02.L": (Vector((ANK.x + fw, HEEL.y, 0.0)), Vector((ANK.x - fw, HEEL.y, 0.0))),
}.items():
    put(n, h, t)
eb["hand.L"].align_roll(rot @ hz_old)
for n, h, t, z in fingers:
    put(n, WR + (rot @ (h - h0)) * sc_, WR + (rot @ (t - h0)) * sc_)
    eb[n].align_roll(rot @ z)                                # keep each finger's curl axis with the turned template
for b in list(eb):                                           # mirror his left to his right
    if b.name.endswith(".L") and b.name[:-2] + ".R" in eb:
        r = eb[b.name[:-2] + ".R"]
        r.head, r.tail = Vector((-b.head.x, b.head.y, b.head.z)), Vector((-b.tail.x, b.tail.y, b.tail.z))
        z = b.z_axis.copy()
        r.align_roll(Vector((-z.x, z.y, z.z)))
for b in eb:
    if connected.get(b.name):
        b.use_connect = True
bpy.ops.object.mode_set(mode="OBJECT")
select_only(meta)
before = set(bpy.data.objects)
bpy.ops.pose.rigify_generate()
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not meta and o not in before) \
    if any(o.type == "ARMATURE" and o not in before for o in bpy.data.objects) else \
    next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not meta)
rig.name = rig.data.name = f"{NAME}_rig"
meta.hide_viewport = meta.hide_render = True
defs = [b for b in rig.data.bones if b.name.startswith("DEF-")]
names = [b.name for b in defs]
col = {n: i for i, n in enumerate(names)}
RIG_BONES = len(rig.data.bones)
log(f"rig {rig.name}: {RIG_BONES} bones, {len(defs)} DEF")
for need in ("torso", "hips", "chest", "head", "neck", "upper_arm_fk.L", "hand_ik.L", "foot_ik.L", "upper_arm_parent.L"):
    if need not in rig.pose.bones:
        warn(f"control {need} missing from the generated rig")

# ==== 3. skin weights ========================================================================================================
heads_ = np.array([list(b.head_local) for b in defs], np.float32)
tails_ = np.array([list(b.tail_local) for b in defs], np.float32)
seg = tails_ - heads_
seg2 = np.maximum((seg ** 2).sum(1), 1e-8)


def part_of(n):
    s = n[-2:] if n[-2:] in (".L", ".R") else (n.split(".")[-2][-2:] if n.endswith(".001") else "")
    side = "L" if (".L" in n) else ("R" if ".R" in n else "")
    if any(k in n for k in ("upper_arm", "forearm", "hand", "f_", "thumb", "palm")):
        return "arm" + side
    if any(k in n for k in ("thigh", "shin", "foot", "toe")):
        return "leg" + side
    return "core"


PARTS = ["core", "armL", "armR", "legL", "legR"]
bpart = np.array([PARTS.index(part_of(n)) for n in names])


def seg_dist(c, idx=None):
    """distance from every point to every (selected) DEF bone segment"""
    hh, ss, s2 = (heads_, seg, seg2) if idx is None else (heads_[idx], seg[idx], seg2[idx])
    out = np.empty((len(c), len(hh)), np.float32)
    for s0 in range(0, len(c), 8000):
        rel = c[s0:s0 + 8000, None] - hh[None]
        t = np.clip((rel * ss[None]).sum(2) / s2[None], 0, 1)
        out[s0:s0 + 8000] = np.linalg.norm(rel - t[..., None] * ss[None], axis=2)
    return out


_WELD = {}


def welded_graph(o, c):
    """vertices closer than 0.5 mm merged (TRELLIS splits the skin at every UV seam; karna_rig.py welded them for good,
    here they are only merged for the weights, so the mesh and its UVs stay as they are) and the unique edges between
    them. Merged vertices get the same weights, so the seams cannot tear open."""
    if o.name in _WELD:
        return _WELD[o.name]
    from mathutils import kdtree
    n = len(c)
    r = 0.0005 * K
    key = np.floor(c / r).astype(np.int64)
    _, first, inv0 = np.unique(key, axis=0, return_index=True, return_inverse=True)   # same cell: same vertex
    inv0 = inv0.ravel()
    cc = c[first]
    kd = kdtree.KDTree(len(cc))
    for i, p in enumerate(cc):
        kd.insert(p, i)
    kd.balance()
    parent = list(range(len(cc)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i, p in enumerate(cc):
        for _, j, _ in kd.find_range(p, r):
            if j != i:
                a, b = find(i), find(j)
                if a != b:
                    parent[max(a, b)] = min(a, b)
    root = np.array([find(i) for i in range(len(cc))])
    _, inv1 = np.unique(root, return_inverse=True)
    inv = inv1.ravel()[inv0]
    nu = int(inv.max()) + 1
    cu = np.zeros((nu, 3), np.float64)
    np.add.at(cu, inv, c)
    cu /= np.bincount(inv, minlength=nu)[:, None]
    ev = np.empty(len(o.data.edges) * 2, np.int32)
    o.data.edges.foreach_get("vertices", ev)
    e = inv[ev.reshape(-1, 2)]
    e = e[e[:, 0] != e[:, 1]]
    e = np.unique(np.sort(e, 1), axis=0)
    _WELD[o.name] = (inv, nu, e, cu.astype(np.float32))
    return _WELD[o.name]


def smooth(Wu, e, rounds, keep=0.5):
    nu = len(Wu)
    deg = np.maximum(np.bincount(e.ravel(), minlength=nu), 1).astype(np.float32)
    for _ in range(rounds):
        acc = np.zeros_like(Wu)
        np.add.at(acc, e[:, 0], Wu[e[:, 1]])
        np.add.at(acc, e[:, 1], Wu[e[:, 0]])
        Wu = keep * Wu + (1 - keep) * acc / deg[:, None]
    return Wu


def geodesic_parts(cu, e, dpart):
    """label each welded vertex with a body part by growing the parts along the mesh from their sure vertices"""
    nu = len(cu)
    srt = np.sort(dpart, 1)
    best = dpart.argmin(1)
    sure = srt[:, 0] < 0.6 * srt[:, 1]
    ln = np.linalg.norm(cu[e[:, 0]] - cu[e[:, 1]], axis=1)
    order = np.argsort(np.concatenate([e[:, 0], e[:, 1]]), kind="stable")
    nb = np.concatenate([e[:, 1], e[:, 0]])[order]
    wl = np.concatenate([ln, ln])[order]
    start = np.searchsorted(np.concatenate([e[:, 0], e[:, 1]])[order], np.arange(nu + 1))
    dist = np.full(nu, np.inf)
    lab = np.full(nu, -1)
    hp = []
    for v in np.nonzero(sure)[0]:
        dist[v] = 0.0
        lab[v] = best[v]
        hp.append((0.0, int(v)))
    heapq.heapify(hp)
    start_l, nb_l, wl_l, dist_l = start.tolist(), nb.tolist(), wl.tolist(), dist.tolist()
    lab_l = lab.tolist()
    while hp:
        d, v = heapq.heappop(hp)
        if d > dist_l[v]:
            continue
        lv = lab_l[v]
        for j in range(start_l[v], start_l[v + 1]):
            u = nb_l[j]
            nd = d + wl_l[j]
            if nd < dist_l[u]:
                dist_l[u] = nd
                lab_l[u] = lv
                heapq.heappush(hp, (nd, u))
    lab = np.array(lab_l)
    lab[lab < 0] = best[lab < 0]                           # loose pieces nothing reached: nearest part
    return lab, float(sure.mean())


def distance_weights(o, c, report, heat=None):
    """the part split and masks of the distance method; inside each part either the chain weights or, when `heat`
    (bone-heat weights per vertex) is given, the bone heat weights of that part's own bones"""
    inv, nu, e, cu = welded_graph(o, c)
    Hu = None
    if heat is not None:
        Hu = np.zeros((nu, len(defs)), np.float32)
        np.add.at(Hu, inv, heat)
        Hu /= np.maximum(np.bincount(inv, minlength=nu), 1)[:, None]
    elen = float(np.median(np.linalg.norm(cu[e[:, 0]] - cu[e[:, 1]], axis=1))) if len(e) else 0.01
    D = seg_dist(cu)
    dpart = np.stack([D[:, bpart == p].min(1) for p in range(len(PARTS))], 1)
    lab, sure = geodesic_parts(cu, e, dpart)
    M = np.zeros((nu, len(PARTS)), np.float32)
    M[np.arange(nu), lab] = 1
    rounds = int(np.clip((0.022 * H / elen) ** 2, 4, 120))  # blend part edges over about 4 cm
    ep = np.vstack([e, near_pairs(cu)])                      # smoothing also couples close but unconnected layers
    M = smooth(M, ep, rounds)
    report.update(close_pairs=int(len(ep) - len(e)), part_sure_share=round(sure, 3), part_blend_rounds=rounds, median_edge_m=round(elen, 4),
                  part_counts={p: int((lab == i).sum()) for i, p in enumerate(PARTS)})
    # cuirass mask: inside the shoulder joint the arm part lets go, the core (chest, shoulder bones) takes it
    for sd, sx in (("L", 1), ("R", -1)):
        b = rig.data.bones[f"DEF-upper_arm.{sd}"]
        ax_ = np.array(b.tail_local - b.head_local)
        ln_ = np.linalg.norm(ax_)
        t = (cu - np.array(b.head_local)) @ (ax_ / ln_)
        keep = smoothstep(-0.03 * H, -0.004 * H, t)
        # and nothing of the arm on the torso's side wall (TRELLIS often fuses the armpit)
        keep = keep * np.maximum(smoothstep(XE - 0.012 * H, XE + 0.008 * H, cu[:, 0] * sx), cu[:, 2] < J["hip_z"])
        pi = PARTS.index("arm" + sd)
        lost = M[:, pi] * (1 - keep)
        M[:, pi] -= lost
        M[:, 0] += lost
    # inside each part: weights along the part's bone chain (by where the vertex projects onto the chain, so the outer
    # armour and the skin under it get the same weights), side bones and fingers by inverse distance
    W = np.zeros((nu, len(defs)), np.float32)
    eps = 0.008 * H

    def inv_d(d, p_=2.5):
        return 1 / (d + eps) ** p_

    on = M[:, 0] > 1e-3
    if on.any():
        Wc = chain_weights(cu[on], SPINE_DEF, last_rigid=0.012 * H)
        dsp = D[np.ix_(on, [col[n] for n in SPINE_DEF])].min(1)
        side = np.zeros((on.sum(), len(SIDE_DEF)), np.float32)
        for j, n in enumerate(SIDE_DEF):
            a_, b_ = inv_d(D[on, col[n]]), inv_d(dsp)
            side[:, j] = a_ / (a_ + b_)
            if n.startswith("DEF-pelvis"):
                side[:, j] *= 1 - smoothstep(PEL_Z, PEL_Z + 0.03 * H, cu[on, 2])
            else:                                          # shoulder bones: their own side, below the neck
                sx_ = 1 if n.endswith("L") else -1
                side[:, j] *= (1 - smoothstep(SPINE_P[4].z, SPINE_P[4].z + 0.03 * H, cu[on, 2])) * smoothstep(-0.01 * H, 0.02 * H, cu[on, 0] * sx_)
        tot = side.sum(1)
        scale = np.where(tot > 0.85, 0.85 / np.maximum(tot, 1e-6), 1.0)
        side *= scale[:, None]
        Wsub = np.zeros((on.sum(), len(defs)), np.float32)
        Wsub[:, [col[n] for n in SPINE_DEF]] = Wc * (1 - side.sum(1))[:, None]
        Wsub[:, [col[n] for n in SIDE_DEF]] = side
        W[on] += Wsub * M[on, 0][:, None]
    for sd in "LR":
        on = M[:, PARTS.index("arm" + sd)] > 1e-3
        if on.any():
            chain = [f"DEF-upper_arm.{sd}", f"DEF-upper_arm.{sd}.001", f"DEF-forearm.{sd}", f"DEF-forearm.{sd}.001", f"DEF-hand.{sd}"]
            Wa = chain_weights(cu[on], chain, last_rigid=0.01 * H)
            hand_grp = [n for n in names if n == f"DEF-hand.{sd}" or (n.startswith(("DEF-f_", "DEF-thumb", "DEF-palm")) and n.endswith(sd))]
            gi = [col[n] for n in hand_grp]
            d = D[np.ix_(on, gi)]
            k = min(3, len(gi))
            top = np.argpartition(d, k - 1, axis=1)[:, :k]
            wn = 1 / (np.take_along_axis(d, top, 1) + 0.004 * H) ** 3
            wn /= wn.sum(1, keepdims=True)
            hg = np.zeros((on.sum(), len(gi)), np.float32)
            np.put_along_axis(hg, top, wn, 1)
            Wsub = np.zeros((on.sum(), len(defs)), np.float32)
            Wsub[:, [col[n] for n in chain[:-1]]] = Wa[:, :-1]
            Wsub[:, gi] += hg * Wa[:, -1:]
            W[on] += Wsub * M[on, PARTS.index("arm" + sd)][:, None]
        on = M[:, PARTS.index("leg" + sd)] > 1e-3
        if on.any():
            chain = [f"DEF-thigh.{sd}", f"DEF-thigh.{sd}.001", f"DEF-shin.{sd}", f"DEF-shin.{sd}.001", f"DEF-foot.{sd}", f"DEF-toe.{sd}"]
            Wl = chain_weights(cu[on], chain)
            Wsub = np.zeros((on.sum(), len(defs)), np.float32)
            Wsub[:, [col[n] for n in chain]] = Wl
            W[on] += Wsub * M[on, PARTS.index("leg" + sd)][:, None]
    if Hu is not None:                                      # bone heat inside each part, chain weights where it is empty
        dom = M.argmax(1)
        firm = M.max(1) > 0.95
        tot = Hu.sum(1)
        outside = (Hu * (bpart[None, :] != dom[:, None])).sum(1)
        report["heat_outside_part_share"] = round(float(outside[firm].sum() / max(tot[firm].sum(), 1e-9)), 4)
        W2 = np.zeros_like(W)
        for p in range(len(PARTS)):
            cols_ = bpart == p
            hp = Hu[:, cols_]
            sp = hp.sum(1, keepdims=True)
            cp = W[:, cols_]
            cs = cp.sum(1, keepdims=True)
            use = sp[:, 0] > 0.15 * np.maximum(cs[:, 0], 1e-9)
            W2[:, cols_] = np.where(use[:, None], hp / np.maximum(sp, 1e-9) * cs, cp)
            report.setdefault("heat_used_share", {})[PARTS[p]] = round(float(use[M[:, p] > 0.5].mean()) if (M[:, p] > 0.5).any() else 0.0, 3)
        W = W2
    W = masks(W, cu)
    W = smooth(W, ep, int(np.clip((0.008 * H / elen) ** 2, 3, 40)))
    W = masks(W, cu)                                         # the masks again, so smoothing does not undo them
    return W[inv]


def near_pairs(cu):
    """pairs of welded vertices closer than 4 mm that no edge joins: double shells, armour over skin, open seams"""
    from mathutils import kdtree
    kd = kdtree.KDTree(len(cu))
    for i, p in enumerate(cu):
        kd.insert(p, i)
    kd.balance()
    out = []
    for i, p in enumerate(cu):
        for _, j, _ in kd.find_range(p, 0.004 * K):
            if j > i:
                out.append((i, j))
    return np.array(out, np.int64).reshape(-1, 2)


SPINE_DEF = [n for n in ("DEF-spine", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-spine.004", "DEF-spine.005",
                         "DEF-spine.006") if n in col]
SIDE_DEF = [n for n in ("DEF-shoulder.L", "DEF-shoulder.R", "DEF-pelvis.L", "DEF-pelvis.R") if n in col]


def chain_weights(c, chain, last_rigid=None):
    """weights of a bone chain from where each point projects onto it: each bone is full strength at its middle and
    hands over to the next one around the joint (smoothstep between the two middles)"""
    hh = np.array([list(rig.data.bones[n].head_local) for n in chain], np.float32)
    tt = np.array([list(rig.data.bones[n].tail_local) for n in chain], np.float32)
    sg = tt - hh
    ln = np.linalg.norm(sg, axis=1)
    cum = np.concatenate([[0], np.cumsum(ln)])
    best_d = np.full(len(c), np.inf, np.float32)
    s = np.zeros(len(c), np.float32)
    for i in range(len(chain)):
        rel = c - hh[i]
        t = np.clip(rel @ sg[i] / ln[i] ** 2, 0, 1)
        d = np.linalg.norm(rel - t[:, None] * sg[i], axis=1)
        b = d < best_d
        best_d[b] = d[b]
        s[b] = cum[i] + t[b] * ln[i]
    ctr = cum[:-1] + ln / 2
    if last_rigid is not None:                            # head, hand: rigid from just past their joint
        ctr[-1] = min(ctr[-1], cum[-2] + last_rigid)
    w = np.zeros((len(c), len(chain)), np.float32)
    if len(chain) == 1:
        w[:] = 1
        return w
    sc = np.clip(s, ctr[0], ctr[-1])
    j = np.clip(np.searchsorted(ctr, sc) - 1, 0, len(chain) - 2)
    f = smoothstep(0, 1, (sc - ctr[j]) / (ctr[j + 1] - ctr[j]))
    r = np.arange(len(c))
    w[r, j] = 1 - f
    w[r, j + 1] += f
    return w


XE = float(INFO.get("torso_edge_at_armpit", SH.x - 0.008 * H))
PEL_Z = float(rig.data.bones["DEF-pelvis.L"].tail_local.z) + 0.01 * H if "DEF-pelvis.L" in rig.data.bones else J["hip_z"] + 0.05 * H


def masks(W, c):
    """finger bones let go behind the knuckles (the hand bone takes it); neck bones let go of the jaw and beard"""
    FINGER = np.array([n.startswith(("DEF-f_", "DEF-palm")) for n in names])
    for sd in ("L", "R"):
        hbn = rig.data.bones[f"DEF-hand.{sd}"]
        yhat = np.array(hbn.matrix_local.col[1][:3])
        knuck = float(np.dot(np.array(rig.data.bones[f"DEF-f_middle.01.{sd}"].head_local) - np.array(hbn.head_local), yhat))
        t = (c - np.array(hbn.head_local)) @ yhat
        fm = smoothstep(knuck - 0.011 * H, knuck + 0.003 * H, t)
        fidx = FINGER & np.array([n.endswith(sd) or f".{sd}." in n for n in names])
        lost = (W[:, fidx] * (1 - fm)[:, None]).sum(1)
        W[:, fidx] *= fm[:, None]
        W[:, col[f"DEF-hand.{sd}"]] += lost
    jaw = smoothstep(J["chin"] - 0.012 * H, J["chin"], c[:, 2]) * smoothstep(-J["neck_front_y"] - 0.0, -J["neck_front_y"] + 0.012 * H, -c[:, 1]) \
        * (np.abs(c[:, 0]) < 0.09 * H) if "neck_front_y" in J else np.zeros(len(c))
    for n in ("DEF-spine.004", "DEF-spine.005"):
        if n in col:
            moved = W[:, col[n]] * jaw
            W[:, col[n]] -= moved
            W[:, col["DEF-spine.006"]] += moved
    return W


def heat_weights(o):
    """Blender bone heat; returns (W, ok, why)"""
    select_only(o, rig)
    try:
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    except RuntimeError as ex:
        return None, False, f"bone heat raised {ex}"
    nv = len(o.data.vertices)
    W = np.zeros((nv, len(defs)), np.float32)
    gi = {g.index: col.get(g.name, -1) for g in o.vertex_groups}
    for v in o.data.vertices:
        for g in v.groups:
            j = gi.get(g.group, -1)
            if j >= 0:
                W[v.index, j] = g.weight
    for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
        o.modifiers.remove(m)
    o.parent = None
    o.vertex_groups.clear()
    tot = W.sum(1)
    c = verts(o)
    unw = float((tot < 1e-3).mean())
    sideL = np.array([n.endswith(".L") or ".L." in n for n in names])
    sideR = np.array([n.endswith(".R") or ".R." in n for n in names])
    leak = float(((W[:, sideL].sum(1) > 0.3) & (c[:, 0] < -0.06 * H)).mean() + ((W[:, sideR].sum(1) > 0.3) & (c[:, 0] > 0.06 * H)).mean())
    missing = [n for n in ("DEF-upper_arm.L", "DEF-forearm.L", "DEF-thigh.L", "DEF-shin.L", "DEF-spine.003", "DEF-spine.006")
               if W[:, col[n]].max() < 0.5]
    ok = unw < 0.002 and leak < 0.002 and not missing
    return W, ok, f"unweighted {unw:.4f}, left/right leak {leak:.4f}, weak bones {missing}"


def write_weights(o, W):
    nv = len(W)
    top = np.argpartition(-W, 3, axis=1)[:, :4]
    Kk = np.zeros_like(W)
    rows = np.arange(nv)[:, None]
    Kk[rows, top] = W[rows, top]
    Kk[Kk < 0.01] = 0
    Kk /= np.maximum(Kk.sum(1, keepdims=True), 1e-8)
    o.vertex_groups.clear()
    for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
        o.modifiers.remove(m)
    for b in defs:
        o.vertex_groups.new(name=b.name)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.verify()
    bm.verts.ensure_lookup_table()
    for v, g in zip(*np.nonzero(Kk > 0)):
        bm.verts[int(v)][dl][int(g)] = float(Kk[v, g])
    bm.to_mesh(o.data)
    bm.free()
    mod = o.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    mod.use_deform_preserve_volume = True                   # dual quaternion: no candy-wrapper collapse on twists
    o.parent = rig
    return int((Kk.sum(1) < 0.5).sum())


pb = rig.pose.bones


def reset_pose():
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)
    for side in "LR":
        for p in ("upper_arm_parent", "thigh_parent"):
            if f"{p}.{side}" in pb:
                pb[f"{p}.{side}"]["IK_FK"] = 1.0 if p == "upper_arm_parent" else 0.0
    bpy.context.view_layer.update()


def aim(n, d, roll=0.0):
    """point a control's Y axis along direction d (world), roll in degrees about it"""
    if n not in pb:
        return
    b = pb[n]
    b.rotation_mode = "QUATERNION"; b.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    M0 = b.matrix.copy()
    d = Vector(d).normalized()
    q = M0.to_3x3().col[1].normalized().rotation_difference(d)
    if roll:
        q = Quaternion(d, math.radians(roll)) @ q
    M = (q.to_matrix() @ M0.to_3x3()).to_4x4(); M.translation = M0.translation
    b.matrix = M
    bpy.context.view_layer.update()


def turn(n, axis, deg):
    if n not in pb:
        return
    b = pb[n]
    bpy.context.view_layer.update()
    M0 = b.matrix.copy()
    ax_ = Vector({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]) if isinstance(axis, str) else Vector(axis)
    M = (Quaternion(ax_, math.radians(deg)).to_matrix() @ M0.to_3x3()).to_4x4(); M.translation = M0.translation
    b.matrix = M
    bpy.context.view_layer.update()


def move(n, off):
    if n not in pb:
        return
    b = pb[n]
    M = b.matrix.copy(); M.translation = M.translation + Vector(off)
    b.matrix = M
    bpy.context.view_layer.update()


def fingers(side, curl, thumb):
    for f in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        for k in ("01", "02", "03"):
            n = f"{f}.{k}.{side}"
            if n in pb:
                pb[n].rotation_mode = "QUATERNION"
                pb[n].rotation_quaternion = Quaternion((1, 0, 0), math.radians(thumb if f == "thumb" else curl))
    bpy.context.view_layer.update()


def pose_arms_up():
    for sd, sx in (("L", 1), ("R", -1)):
        turn(f"shoulder.{sd}", (0, 1, 0), -22 * sx)        # the collarbone lifts with the arm, as an animator would
        aim(f"upper_arm_fk.{sd}", (0.28 * sx, -0.12, 1))
        aim(f"forearm_fk.{sd}", (0.12 * sx, -0.25, 1))


def pose_lunge():
    move("torso", (0, -0.06 * H, -0.24 * H))
    move("foot_ik.L", (0.02 * H, -0.24 * H, 0))
    move("foot_ik.R", (-0.02 * H, 0.20 * H, 0))
    turn("chest", "X", -12)
    for sd, sx in (("L", 1), ("R", -1)):
        aim(f"upper_arm_fk.{sd}", (0.35 * sx, -0.5, -0.6))


def pose_twist():
    turn("chest", "Z", 38)
    turn("hips", "Z", -12)
    turn("neck", "Z", 15)
    turn("head", "Z", 45)
    turn("head", "X", -12)
    aim("upper_arm_fk.L", (0.9, -0.3, -0.4))
    aim("upper_arm_fk.R", (-0.5, -0.8, -0.3))
    aim("forearm_fk.R", (0.3, -1, 0.1))


def pose_fists():
    for sd, sx in (("L", 1), ("R", -1)):
        aim(f"upper_arm_fk.{sd}", (0.25 * sx, -1, -0.35))
        aim(f"forearm_fk.{sd}", (0.05 * sx, -1, 0.35), roll=70 * sx)   # forearm twisted 70 degrees
        fingers(sd, 80, 45)
        turn(f"hand_fk.{sd}", (1, 0, 0), -25)


POSES = [("rest", lambda: None), ("arms_up", pose_arms_up), ("lunge", pose_lunge), ("twist_head", pose_twist), ("fists", pose_fists)]


def evaluated(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev_ = o.evaluated_get(dg)
    me = ev_.to_mesh()
    c = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", c)
    ev_.to_mesh_clear()
    return c.reshape(-1, 3)


ev = np.empty(len(body.data.edges) * 2, np.int32)
body.data.edges.foreach_get("vertices", ev)
ev = ev.reshape(-1, 2)
rest_len = np.linalg.norm(co[ev[:, 0]] - co[ev[:, 1]], axis=1)
okl = rest_len > 0.25 * np.median(rest_len)
w_inv = welded_graph(body, co)[0]


def stretch_stats(c):
    """edge stretch of the posed body against rest: share of edges squashed below 55 % or stretched over 180 %,
    and how far vertices merged across seams drift apart"""
    r = np.linalg.norm(c[ev[:, 0]] - c[ev[:, 1]], axis=1)[okl] / rest_len[okl]
    bad = (r < 0.55) | (r > 1.8)
    worst = {}
    if bad.any():
        bones_bad = np.argmax(W_CUR, 1)[ev[okl][bad][:, 0]]
        u, cnt = np.unique(bones_bad, return_counts=True)
        worst = {names[int(i)]: int(n) for i, n in sorted(zip(u, cnt), key=lambda x: -x[1])[:4]}
    cu = np.zeros((int(w_inv.max()) + 1, 3)); np.add.at(cu, w_inv, c); cu /= np.bincount(w_inv)[:, None]
    gap = np.linalg.norm(c - cu[w_inv], axis=1) * 2                 # how far merged seam vertices drift apart
    return dict(seam_gap_max_m=round(float(gap.max()), 4), seam_gaps_over_2mm=int((gap > 0.002).sum()),
                squashed=round(float((r < 0.55).mean()), 5), stretched=round(float((r > 1.8).mean()), 5),
                min_ratio=round(float(r.min()), 3), max_ratio=round(float(r.max()), 3), worst_bones=worst)




def pose_score(o):
    """sum over the stress poses of the squashed and stretched edge shares (lower is better)"""
    tot, per = 0.0, {}
    for pname, fn in POSES[1:]:
        reset_pose(); fn(); bpy.context.view_layer.update()
        st_ = stretch_stats(evaluated(o))
        per[pname] = round(st_["squashed"] + st_["stretched"], 5)
        tot += per[pname]
    reset_pose()
    return round(tot, 5), per


def save_blend(path):
    """save with image paths relative to the new file, worked out on the path as given: Blender's own relative remap
    goes through the /mnt/project-files symlink and writes //../../../attach/... paths"""
    path = common.no_overwrite(path)
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath and not im.packed_file:
            ab = IMG_ABS.get(im.name) or bpy.path.abspath(im.filepath)
            im.filepath = "//" + os.path.relpath(ab, str(path.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)
    print("saved", path)
    return path


WREP = {}
st = common.stats(body)
method = "distance"
if A.weights in ("auto", "heat"):
    inv_, nu_, e_, _ = welded_graph(body, co)
    ncomp_hint = len(body.data.vertices) - nu_               # split seams
    clean = st["quad_ratio"] > 0.85 and ncomp_hint < 0.01 * len(body.data.vertices)
    WREP["mesh_clean_quads"] = bool(clean)
    if clean or A.weights == "heat":
        log("trying bone heat")
        Wh, ok, why = heat_weights(body)
        WREP["bone_heat"] = why
        log("bone heat:", why, "->", "used" if ok else "rejected")
        if ok or A.weights == "heat":
            # bone heat is kept inside the body parts of the distance method (on a fused mesh it lets a hand that
            # touches the dhoti drag the dhoti, which the part split forbids)
            W = distance_weights(body, co, WREP, heat=Wh)
            method = "bone_heat_in_parts"
            if A.weights == "auto":                          # keep it only if it deforms better than the distance weights
                W_CUR = W; write_weights(body, W)
                s_heat = pose_score(body)
                Wd = distance_weights(body, co, {})
                W_CUR = Wd; write_weights(body, Wd)
                s_dist = pose_score(body)
                WREP["stress_score_heat_vs_distance"] = [s_heat, s_dist]
                log("stress score (lower is better) bone heat", s_heat[0], "distance", s_dist[0])
                if s_dist[0] < s_heat[0]:
                    W, method = Wd, "distance (bone heat tried, deformed worse)"
    else:
        WREP["bone_heat"] = f"skipped: quad ratio {st['quad_ratio']}, {ncomp_hint} split seam vertices (fused TRELLIS mesh)"
if method == "distance":
    log("distance weights")
    W = distance_weights(body, co, WREP)
WREP["method"] = method
W_CUR = W
unw = write_weights(body, W)
WREP["unweighted_verts"] = unw
log(f"skinned {body.name} by {method}; part split {WREP.get('part_counts')}")
# LODs: the same distance method (their own geometry), fast and consistent
for o in lods:
    c = verts(o)
    rep = {}
    write_weights(o, distance_weights(o, c, rep))
    log("skinned", o.name)

rig.data.pose_position = "POSE"
for side in "LR":                                           # arms in FK by default, as anim_lib.py expects
    if f"upper_arm_parent.{side}" in rig.pose.bones:
        rig.pose.bones[f"upper_arm_parent.{side}"]["IK_FK"] = 1.0
select_only(rig)
blend_path = save_blend(OUT / f"{name}_rigged.blend")
(OUT / "STAGE3_DONE").write_text(f"{blend_path.name}\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

# ==== 4. deformation check =====================================================================================================
QA = {}
if not A.no_checks:
    sc = scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.resolution_x, sc.render.resolution_y = 300, 450
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    w = bpy.data.worlds.new("chk_world"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.30, 0.33, 1)
    clay = bpy.data.materials.new("chk_clay"); clay.use_nodes = True
    bsdf = clay.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.62, 0.55, 0.48, 1); bsdf.inputs["Roughness"].default_value = 0.55
    sc.view_layers[0].material_override = clay
    hidden = []
    for o in sc.objects:                                     # only the body in the check renders
        if o.type == "MESH" and o is not body and not o.hide_render:
            o.hide_render = True; hidden.append(o)
    for nm_, e_, rot_ in (("chk_key", 3.0, (50, 0, -35)), ("chk_rim", 1.6, (60, 0, 150)), ("chk_fill", 0.8, (70, 0, 60))):
        ld = bpy.data.lights.new(nm_, "SUN"); ld.energy = e_
        lo_ = bpy.data.objects.new(nm_, ld); sc.collection.objects.link(lo_)
        lo_.rotation_euler = [math.radians(r) for r in rot_]
    cam = bpy.data.objects.new("chk_cam", bpy.data.cameras.new("chk_cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"
    from PIL import Image

    def shot(path, look, ang, scale, elev=0.0, res=(300, 450)):
        sc.render.resolution_x, sc.render.resolution_y = res
        cam.data.ortho_scale = scale
        a = math.radians(ang)
        cam.location = Vector(look) + Vector((math.sin(a) * 6, -math.cos(a) * 6, elev * 6))
        cam.rotation_euler = (Vector(look) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        return Image.open(path).convert("RGB")

    row_imgs, close_imgs = [], []
    tmp = CHK / f"_{name}_tmp.png"
    for pname, fn in POSES:
        reset_pose()
        fn()
        bpy.context.view_layer.update()
        QA[pname] = stretch_stats(evaluated(body)) if pname != "rest" else {}
        log(f"pose {pname}: {QA[pname]}")
        log("  knees", [tuple(round(x, 3) for x in pb[f"DEF-shin.{sd}"].head) for sd in "LR"],
            "feet", [tuple(round(x, 3) for x in pb[f"DEF-foot.{sd}"].head) for sd in "LR"])
        lookc = (0, 0, H * 0.48)
        ims = [shot(tmp, lookc, a, H * 1.18) for a in (0, 50)]
        row_imgs += ims
        if pname == "arms_up":
            close_imgs.append(shot(tmp, (SH.x, 0, SH.z), 35, 0.42 * H, 0.15, (400, 400)))
        if pname == "lunge":
            close_imgs.append(shot(tmp, (0.05 * H, -0.05 * H, J["hip_z"] * 0.7), 40, 0.5 * H, 0.1, (400, 400)))
        if pname == "twist_head":
            close_imgs.append(shot(tmp, (0, 0, J["neck"]), 20, 0.36 * H, 0.05, (400, 400)))
        if pname == "fists":
            hm = rig.matrix_world @ pb["DEF-hand.L"].matrix
            close_imgs.append(shot(tmp, hm.translation + hm.col[1].xyz * 0.05 * H, 60, 0.24 * H, 0.2, (400, 400)))
            hm = rig.matrix_world @ pb["DEF-hand.R"].matrix
            close_imgs.append(shot(tmp, hm.translation + hm.col[1].xyz * 0.05 * H, -60, 0.24 * H, 0.2, (400, 400)))
    reset_pose()
    tmp.unlink(missing_ok=True)
    W_, H_ = row_imgs[0].size
    sheet = Image.new("RGB", (W_ * 5, H_ * 2), "white")
    for i, im in enumerate(row_imgs):                       # top row: front views, bottom row: three-quarter views
        sheet.paste(im, ((i // 2) * W_, (i % 2) * H_))
    p1 = common.no_overwrite(CHK / f"{name}_rig_poses.jpg"); sheet.save(p1, quality=88)
    cs = Image.new("RGB", (400 * len(close_imgs), 400), "white")
    for i, im in enumerate(close_imgs):
        cs.paste(im, (400 * i, 0))
    p2 = common.no_overwrite(CHK / f"{name}_rig_closeups.jpg"); cs.save(p2, quality=88)
    log("check sheets", p1, p2)
    sc.view_layers[0].material_override = None
    for o in hidden:
        o.hide_render = False

# ==== 5. game skeleton export: DEF bones only ====================================================================================
reset_pose()
# the DEF bones' parent chain: up through the rig's own bones until a DEF bone, or an ORG/MCH bone whose DEF twin exists
rb = rig.data.bones
def_parent = {}
for b in defs:
    p = b.parent
    found = None
    while p is not None:
        if p.name.startswith("DEF-") and p.name != b.name:
            found = p.name
            break
        twin = "DEF-" + p.name.split("-", 1)[-1]
        if twin in rb and twin != b.name and not twin.startswith(b.name + "."):
            found = twin
            break
        p = p.parent
    def_parent[b.name] = found
game = bpy.data.objects.new(f"{NAME}_skeleton", bpy.data.armatures.new(f"{NAME}_skeleton"))
scene.collection.objects.link(game)
select_only(game)
bpy.ops.object.mode_set(mode="EDIT")
ge = game.data.edit_bones
for b in defs:
    e_ = ge.new(b.name)
    e_.head, e_.tail = b.head_local, b.tail_local
    e_.matrix = b.matrix_local.copy()
    e_.use_deform = True
for b in defs:
    if def_parent[b.name]:
        ge[b.name].parent = ge[def_parent[b.name]]
        ge[b.name].use_connect = (ge[b.name].head - ge[def_parent[b.name]].tail).length < 1e-5
bpy.ops.object.mode_set(mode="OBJECT")
gbody = body.copy(); gbody.data = body.data.copy(); scene.collection.objects.link(gbody)
for m in [m for m in gbody.modifiers if m.type != "ARMATURE"]:
    gbody.modifiers.remove(m)
gbody.parent = game
for m in gbody.modifiers:
    m.object = game
for o in [rig, body] + lods:                                  # the blend is saved: free the names for the export
    bpy.data.objects.remove(o)
gbody.name = f"{NAME}_body"; game.name = f"{NAME}_rig"
glb = common.export_glb(OUT / f"{name}_rigged.glb", [game, gbody])
roots = [b.name for b in game.data.bones if b.parent is None]
log(f"game skeleton: {len(game.data.bones)} DEF bones, roots {roots}")

common.report(common.no_overwrite(OUT / f"{name}_rigged.json"), dict(
    input=str(A.blend), blend=str(blend_path), glb=str(glb), joints_file=str(jpath), joints=jout, joint_source=SRC,
    detection=INFO, body=st, lods=LOD_NAMES, rig_bones=RIG_BONES,
    def_bones=len(defs), game_bones=len(game.data.bones), game_roots=roots, weights=WREP, deformation=QA, warnings=WARN,
    seconds=round(time.time() - T0, 1)))
log("done")
