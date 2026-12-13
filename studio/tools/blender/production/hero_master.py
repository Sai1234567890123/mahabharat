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
   bones, the wrist blends into the forearm under the bracer (at most 4 influences). The thumb gets anatomical lengths
   and its rest joints and rolls are solved (solve_thumb) so that anim_library's thumb curl, the same angle about X at
   all three joints, wraps it across the front of the closed fingers (50 degrees in a fist or bow grip) and stays out
   of the fingers and palm on the way. The colour is painted procedurally in object space and baked to the new UVs
   (the forearm's tone and mottling, darker joints, lighter palm, warmer tips, nails; nothing is transferred from the
   old lump, whose seams and bracer paint came across as streaks), the metal/rough map is plain skin (no metal), and
   the hands join the body mesh with the body's own skin material (a copy using the hand maps).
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
   detail), a hands close-up sheet of the master (fist and bow grip from the front, the thumb side and the palm side),
   an MP4 of bow_draw plus emote_rage at 480 px, numbers in the report (fingertip and thumb-tip distances to the skin),
   and qa.py on the master.

  python3 -I hero_master.py FACE.blend NAME [--before HERO.blend] [--high GLB ...] [--out DIR]
                            [--stage all|geo|anim|checks|hands|glb] [--geo GEO.blend] [--master MASTER.blend] [--tag PREFIX]

  FACE.blend  the stage-4 face rig output, e.g. /mnt/project-files/production_assets/karna/karna_face.blend
  NAME        asset id (KARNA): objects <NAME>_body, <NAME>_head, <NAME>_rig; files in lower case
  --before    the hero file for the "before" row (default: cast/<name>/model/rig/<name>_hero_v4.blend, else FACE.blend)
  --high      TRELLIS mesh(es) to bake detail from (default: <name>_front_v3_1536_s2.glb then <name>_web_front_1536.glb
              from cast/<name>/model/trellis_out/; the first that lines up is used)
  --stage     run one part only (geo writes the scratch geo file, anim needs --geo, checks needs --master; hands renders
              a quick hand close-up sheet of --master, else of the geo file, into the scratch folder; glb exports --master again)

  --tag       object prefix when it differs from NAME (arjuna_bare's objects are ARJUNA_*); files keep NAME
  --stage closeups   both hands and both wrists of --master into OUT/checks/<name>_master_{hands_LR,wrists}.jpg
  --stage glbcheck   re-import --glb (default OUT/<name>_master.glb) and render it: OUT/checks/<name>_master_glb_reimport.jpg
                     (_glb_hair.jpg when the glb carries hair cards)

Per-hero overrides (optional): HERE/hero_master_<name>.json, keys
  tag              object prefix, as --tag (arjuna_bare: ARJUNA)
  high             list of TRELLIS meshes (repo-relative or absolute) used when --high is not given
  dhoti            true / false / "auto" (default: auto, the step runs only when cloth bridges the legs)
  wrist_keep_mm    old wrist skin kept up to this far past the bracer end (default 4; negative cuts inside the bracer)
  cut_stray_skin   also cut skin islands next to the wrist that the hand flood misses (default false)
  wrist_blend      draw the last 25 mm of a bare forearm onto the new wrist, no lip (default false)
  skin_match       render-based hand vs arm tone match (default true)
  palm_from_knuckles  palm normal square to the knuckle row: true / false / "auto" (default: when the row tilts > 15 deg)
  thumb_turn_deg   soft limit on how far the rest thumb turns away from the TRELLIS thumb (default 40)
  skin_gain_max    the most the tone match may lift a channel of the hand map in total (default 1.6)
  thumb_across_weight, thumb_turn_deg, thumb_rest_tip_mm   solve_thumb's weights (defaults 4, 40, 45); add _L or _R
                   for one side only (Arjuna's right thumb: thumb_across_weight_R 16, thumb_turn_deg_R 55)
  wrist_taper_slope  the palm's wrist sections may not flare out by more than this (mm per mm) toward the arm, with a
                   C1 continuation past the measured range and a 3 mm smoothing (default none: Karna's palm as before)
  wrist_match      run the hand map's colour and the material's subsurface into the arm's over 24 mm past the arm end
                   (default false); wrist_blend also gives the moved arm vertices the hand's normals (wrist_normals)
  wrist_skin_attr  the `skin` attribute wrist_match eases the hand toward at the seam (default: the median of the arm's
                   last 30 mm; Shalya 1.0, since there that median mixes bangle and skin and turned his wrist lavender)
Hair curves on the rig (arjuna_bare) are always turned into skinned mesh cards for the glTF (hair_cards).
The defaults are Karna's settings.

Outputs (OUT = /mnt/project-files/production_assets/<name>/, never over an existing file, never into git):
  OUT/<name>_master.blend   body + hands + dhoti helpers + normal map, Rigify rig, 77 face keys, every clip
  OUT/<name>_master.glb     DEF skeleton, body and head with PBR maps (base colour, metal/rough, normal), morph targets,
                            every clip as a glTF animation
  OUT/<name>_master.json    report: what changed, measured numbers, clip list, timings
  OUT/textures/<name>_master_{body_N,hands_BC,hands_MR}.png
  OUT/checks/<name>_master_before_after.jpg, OUT/checks/<name>_master_hands.jpg, OUT/checks/<name>_master_bow_rage.mp4,
  OUT/qa/<name>_master_qa.*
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
FAN = {"f_index": -3.0, "f_middle": -0.5, "f_ring": 1.5, "f_pinky": 4.5}          # degrees toward the pinky side
REST_CURL = (6.0, 9.0, 7.0)                                                          # relaxed bend per joint, degrees
KNUCKLE_SPAN = 0.80                                                                  # share of the knuckle row width kept
LEN_K = {"f_index": 0.93, "f_middle": 1.0, "f_ring": 0.96, "f_pinky": 0.76}        # finger length / middle finger
SEG_FR = (0.45, 0.30, 0.25)                                                          # proximal, middle, distal phalanx
HALF_W = {"f_index": 0.0098, "f_middle": 0.0101, "f_ring": 0.0094, "f_pinky": 0.0081}   # at the knuckle, 0.104 m palm
VOXEL = 0.0013
DHOTI_FIX = 0.01                                                                     # leg owns the cloth past its centre + this (m)
DHOTI_HELPER = 0.55                                                                  # skirt helper share at the middle of a bridge
THUMB_LEN = (0.47, 0.34, 0.25)                                                       # thumb metacarpal, proximal, distal / middle finger
THUMB_FIST = 50.0                                                                    # thumb curl per joint the clips use in a fist
FIST_POSES = ((90, 50, 1.0), (82, 50, 0.7), (92, 50, 0.5), (88, 45, 0.6))            # (finger curl, thumb curl, weight)
THUMB_SWEEP = ((65, 40), (75, 40), (30, 30), (28, 15), (45, 25), (10, 10), (20, 5), (90, 55), (0, 0), (60, 30))
HAND_DECIMATE = 0.4                                                                  # remeshed hand faces kept
THREADS = int(os.environ.get("MASTER_THREADS", "3"))
OVR = {}
FNAME = "hero"                                                                       # file-name id (lower case), set in main()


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


# ==== 1a. finger bones: re-fit and regenerate ================================================================================
def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _frames(pts, zhint):
    """bone frames (columns x, y, z) along a chain, z = zhint made perpendicular"""
    Ms = []
    for k in range(len(pts) - 1):
        y = pts[k + 1] - pts[k]; y = y / np.linalg.norm(y)
        z = zhint - y * (zhint @ y); z /= np.linalg.norm(z)
        Ms.append(np.stack([np.cross(y, z), y, z], 1))
    return Ms


def pose_chain(head, Ms, Ls, deg):
    """joint positions of a connected 3-bone chain whose bones each turn `deg` about their own X (as Poser.fingers does)"""
    pts = [np.asarray(head)]; P = None; R = _rx(math.radians(deg))
    for k in range(len(Ms)):
        P = Ms[k] @ R if k == 0 else P @ Ms[k - 1].T @ Ms[k] @ R
        pts.append(pts[-1] + P[:, 1] * Ls[k])
    return np.array(pts), P


def solve_thumb(F, scale, side="L"):
    """thumb rest joints and bone Z axes so that anim_library's thumb curl (the same angle at all three joints, about X)
    wraps the thumb across the front of the closed fingers: at 50 degrees with the fingers at 82-92 the IP joint sits on
    the index finger's middle phalanx and the distal phalanx lies across toward the middle finger; on the way there
    (the clips' other finger/thumb mixes) it stays out of the fingers and the palm. Lengths are anatomical (share of the
    middle finger), the CMC joint stays where TRELLIS put it, and the rest directions stay near the TRELLIS thumb."""
    w, hy, hx, palm = F["w"], F["hy"], F["hx"], F["palm"]
    old = F["old"]["thumb"]
    sv = lambda k, d: float(OVR.get(f"{k}_{side}", OVR.get(k, d)))   # per-hero override, optionally per side (key_R)
    W_ACROSS = sv("thumb_across_weight", 4.0)                         # weight of the distal phalanx lying across the fist
    W_REST_TIP = sv("thumb_rest_tip_mm", 45.0)                       # softness of the relaxed thumb tip position (mm)
    Lt = np.array(THUMB_LEN) * F["mid"]
    od = np.diff(old, axis=0); od /= np.linalg.norm(od, axis=1, keepdims=True)
    RF, RT = 0.0088 * scale, 0.0095 * scale
    fing = {}
    for f in FINGERS:
        pts = F["new"][f]; Ms = _frames(pts, palm); Ls = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        fing[f] = (pts, Ms, Ls)
    curls = sorted({c for c, _, _ in FIST_POSES} | {c for c, _ in THUMB_SWEEP})
    fists = {c: {f: pose_chain(v[0][0], v[1], v[2], c)[0] for f, v in fing.items()} for c in curls}
    pc = (w + F["new"]["f_middle"][0]) / 2
    tg = {}
    for c, _, _ in FIST_POSES:
        mids = []
        for f in ("f_index", "f_middle"):
            ch = fists[c][f]; m = (ch[1] + ch[2]) / 2; y = ch[2] - ch[1]; y /= np.linalg.norm(y)
            n = m - pc; n -= y * (n @ y); n /= np.linalg.norm(n)                  # the outer side of the middle phalanx
            mids.append(m + n * (RF + RT))
        T2 = mids[0] - hx * 0.004 * scale
        dT = mids[1] - T2; dT /= np.linalg.norm(dT)
        tg[c] = (T2, dT)
    # the thumb's MCP joint against the palm side of the index metacarpal (no hole between the thumb and the index)
    k_i = F["new"]["f_index"][0]
    T1 = k_i - hy * 0.030 * scale - hx * 0.012 * scale + palm * 0.014 * scale
    fseg = {c: np.concatenate([np.stack([fists[c][f][k], fists[c][f][k + 1]]) [None] for f in FINGERS for k in range(3)]) for c in curls}

    def rest(p):
        j = [old[0] + 0.01 * scale * p[9:12]]; Ms = []
        for k in range(3):
            a = np.cross(od[k], hy); a /= np.linalg.norm(a); b = np.cross(od[k], a)
            d = od[k] + a * p[3 * k] + b * p[3 * k + 1]; d /= np.linalg.norm(d)
            j.append(j[-1] + d * Lt[k])
            z0 = hx - d * (hx @ d); z0 /= np.linalg.norm(z0)
            ang = p[3 * k + 2]
            z = z0 * math.cos(ang) + np.cross(d, z0) * math.sin(ang)
            Ms.append(np.stack([np.cross(d, z), d, z], 1))
        return np.array(j), Ms

    def pen_fingers(P, c):
        S = fseg[c]; a = S[:, 0][None]; ab = (S[:, 1] - S[:, 0])[None]
        t = np.clip(np.einsum("ijk,ijk->ij", P[:, None] - a, ab) / np.einsum("ijk,ijk->ij", ab, ab), 0, 1)
        dd = np.linalg.norm(P[:, None] - (a + t[..., None] * ab), axis=2).min(1)
        return np.clip(RF + RT - 0.002 * scale - dd, 0, None)

    def pen_palm(P):
        rel = P - w; s_ = rel @ hy; v = rel @ palm
        lim = 0.016 * scale + RT
        return np.where((s_ > 0.02 * scale) & (s_ < F["plen"]) & (v < lim), lim - np.maximum(v, 0), 0)

    def cost(p, info=None):
        j, Ms = rest(p); cst = 0.0
        for c, th, wgt in FIST_POSES:
            tp, _ = pose_chain(j[0], Ms, Lt, th)
            T2, dT = tg[c]
            d3 = (tp[3] - tp[2]) / Lt[2]
            e2 = np.linalg.norm(tp[2] - T2); e1 = np.linalg.norm(tp[1] - T1)
            cst += wgt * ((e2 / (0.006 * scale)) ** 2 + W_ACROSS * (1 - d3 @ dT) + (e1 / (0.010 * scale)) ** 2)
            if info is not None:
                info[f"{c}/{th}"] = dict(ip_err_mm=round(float(e2) * 1000, 1), mcp_err_mm=round(float(e1) * 1000, 1), distal_vs_across_deg=round(math.degrees(math.acos(np.clip(d3 @ dT, -1, 1))), 1))
        for c, th in [(c, th) for c, th, _ in FIST_POSES] + list(THUMB_SWEEP):
            tp, _ = pose_chain(j[0], Ms, Lt, th)
            P = np.concatenate([tp[k] + (tp[k + 1] - tp[k]) * np.linspace(0.15, 1, 6)[:, None] for k in (1, 2)])
            pf = pen_fingers(P, c); pp = pen_palm(P)
            cst += 0.3 * (((pf / (0.002 * scale)) ** 2).sum() + ((pp / (0.002 * scale)) ** 2).sum())
            if info is not None:
                info.setdefault("worst_overlap_mm", 0.0)
                info["worst_overlap_mm"] = round(max(info["worst_overlap_mm"], float(max(pf.max(), pp.max())) * 1000), 1)
        ang = [math.degrees(math.acos(np.clip(((j[k + 1] - j[k]) / Lt[k]) @ od[k], -1, 1))) for k in range(3)]
        cst += sum((a / TURN) ** 2 for a in ang)
        cst += (np.linalg.norm(j[3] - rest_tip) / (W_REST_TIP / 1000 * scale)) ** 2          # a relaxed thumb lies along the index side
        cst += (np.linalg.norm(p[9:12]) / 1.2) ** 2                              # the CMC joint moves a little at most
        cst += (max(0.0, (j[1] - w) @ palm - 0.040 * scale) / (0.005 * scale)) ** 2   # rest MCP not far in front of the palm
        if info is not None:
            info["rest_turn_deg"] = [round(a, 1) for a in ang]
            info["rest_tip_off_mm"] = round(float(np.linalg.norm(j[3] - rest_tip)) * 1000, 1)
            info["cmc_moved_mm"] = round(float(np.linalg.norm(p[9:12]) * 10 * scale), 1)
        return cst

    def nelder(x0, step, iters):
        n = len(x0); S = [x0] + [x0 + step * np.eye(n)[i] for i in range(n)]; Fv = [cost(s) for s in S]
        for _ in range(iters):
            o = np.argsort(Fv); S = [S[i] for i in o]; Fv = [Fv[i] for i in o]
            cen = np.mean(S[:-1], 0); xr = 2 * cen - S[-1]; fr = cost(xr)
            if fr < Fv[0]:
                xe = 3 * cen - 2 * S[-1]; fe = cost(xe)
                S[-1], Fv[-1] = (xe, fe) if fe < fr else (xr, fr)
            elif fr < Fv[-2]:
                S[-1], Fv[-1] = xr, fr
            else:
                xc = 0.5 * (cen + S[-1]); fc = cost(xc)
                if fc < Fv[-1]:
                    S[-1], Fv[-1] = xc, fc
                else:
                    S = [S[0]] + [0.5 * (S[0] + s) for s in S[1:]]; Fv = [Fv[0]] + [cost(s) for s in S[1:]]
        i = int(np.argmin(Fv)); return S[i], Fv[i]
    rest_tip = w + hy * (F["plen"] + 0.010 * scale) - hx * 0.042 * scale + palm * 0.042 * scale
    TURN = sv("thumb_turn_deg", 40.0)     # how far the rest thumb may turn from TRELLIS's (soft limit)
    rng = np.random.default_rng(7)
    best = None
    for _ in range(16):
        x0 = np.zeros(12); x0[2:9:3] = rng.uniform(-math.pi, math.pi, 3); x0[0:9:3] = rng.normal(0, 0.25, 3); x0[1:9:3] = rng.normal(0, 0.25, 3)
        x, fx = nelder(x0, 0.4, 700)
        if best is None or fx < best[1]:
            best = (x, fx)
    x, fx = nelder(best[0], 0.08, 2000)
    info = {}; cost(x, info); info["cost"] = round(float(fx), 3)
    j, Ms = rest(x)
    return j, np.array([M[:, 2] for M in Ms]), info


def hand_frames(rig):
    """per side: old chains (fitted to the lump), new finger chains and the hand frame, from the rig's ORG bones
    (no thumb yet: refit_fingers adds solve_thumb's)"""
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
        # a hand turned about its own axis (Arjuna's TRELLIS hands are pronated ~25 degrees) tilts the knuckle row against
        # the body-side palm normal; then the palm normal is taken square to the knuckle row, else the fingers curl
        # sideways and the thumb cannot reach across the fist. Karna's row tilts 9 degrees and keeps the old frame.
        kl = K["f_pinky"] - K["f_index"]; kl -= hy * (kl @ hy); kl /= np.linalg.norm(kl)
        tilt = math.degrees(math.asin(min(1.0, abs(float(kl @ palm)))))
        pk = OVR.get("palm_from_knuckles", "auto")
        if pk is True or (pk == "auto" and tilt > 15.0):
            n_ = np.cross(hy, kl); palm = n_ * np.sign(n_ @ palm) / np.linalg.norm(n_)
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
        gaps = [float(min(np.linalg.norm(new[FINGERS[i]][j] - new[FINGERS[i + 1]][j]) for j in range(4))) for i in range(3)]
        old_gaps = [float(min(np.linalg.norm(old[FINGERS[i]][j] - old[FINGERS[i + 1]][j]) for j in range(4))) for i in range(3)]
        info[side] = dict(old=old, new=new, w=w, hy=hy, hx=hx, palm=palm, plen=plen, mid=mid, knuckle_tilt_deg=round(tilt, 1),
                          palm_from_knuckles=bool(pk is True or (pk == "auto" and tilt > 15.0)),
                          min_axis_gap_mm=[round(g * 1000, 1) for g in gaps], old_min_axis_gap_mm=[round(g * 1000, 1) for g in old_gaps])
        log(f"fingers {side}: knuckle row tilt {tilt:.1f} deg, middle length {mid:.3f} m, palm {plen:.3f} m, axis gaps old {info[side]['old_min_axis_gap_mm']} "
            f"new {info[side]['min_axis_gap_mm']} mm")
    return info


def refit_fingers(rig, meta):
    """re-fits the finger and thumb bones of the metarig and regenerates the rig; returns hand_frames' info plus the thumb"""
    addon_utils.enable("rigify", default_set=True)
    info = hand_frames(rig)
    for side in ("L", "R"):
        new = info[side]["new"]
        tj, tz, tinfo = solve_thumb(info[side], info[side]["plen"] / 0.104, side)
        new["thumb"] = tj
        info[side].update(thumb_zs=tz, thumb_fit=tinfo)
        log(f"thumb {side}: {tinfo}")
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
        # thumb: anatomical lengths, rest joints and rolls from solve_thumb, so that the clips' equal curl at its three
        # joints (about X, toward Z) swings it across the front of the closed fingers instead of beside the fist
        c = F["new"]["thumb"]
        for k in range(3):
            bn = eb[f"thumb.0{k + 1}.{side}"]
            bn.head, bn.tail = Vector(c[k]), Vector(c[k + 1])
            yv = (c[k + 1] - c[k]) / np.linalg.norm(c[k + 1] - c[k])
            zt = F["thumb_zs"][k] - yv * (F["thumb_zs"][k] @ yv)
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
    zdir = np.asarray(zdir, np.float64)
    if zdir.ndim == 1:
        zd = np.repeat(zdir[None], len(u), 0)
    else:                                       # one Z per bone (the thumb): blended across each joint
        j1 = smoothstep(sj[1] - 0.05, sj[1] + 0.05, u); j2 = smoothstep(sj[2] - 0.05, sj[2] + 0.05, u)
        wts = np.stack([1 - j1, j1 * (1 - j2), j2], 1)
        zd = wts @ zdir; zd /= np.linalg.norm(zd, axis=1, keepdims=True)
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
        keep_t = t_brace + float(OVR.get("wrist_keep_mm", 4.0)) / 1000      # old skin kept up to here (Karna: 4 mm past)
        body_cut[idx[t[idx] > keep_t]] = True
        strays = 0
        if OVR.get("cut_stray_skin", False):
            # skin islands the flood did not reach (cut off from the lump by bracer-coloured vertices) also poke out
            st_ = (skin > 0.5) & ~hand & (t > keep_t) & (t < t_brace + 0.05) & (radial < 0.06) & (co[:, 0] * sx > 0.2)
            body_cut[st_] = True; strays = int(st_.sum())
        # skin kept at the bracer's end must stay inside it: where the TRELLIS hand flares out (the thumb base, a wrist
        # bent against the forearm axis) the kept ring poked out of the bracer as thin flaps over the new hand (Arjuna)
        flaps = 0
        if brace.sum() > 20:
            e1 = np.cross(ax, [0.0, 0.0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
            ang = np.arctan2(rel @ e2, rel @ e1)
            nb = 24; bins = ((ang + np.pi) / (2 * np.pi) * nb).astype(int) % nb
            slab = brace & (t > t_brace - 0.03)
            rmax = np.array([np.percentile(radial[slab & (bins == b)], 90) if (slab & (bins == b)).sum() >= 3 else np.inf for b in range(nb)])
            near = idx[(t[idx] > t_brace - 0.03) & (t[idx] <= keep_t)]
            out_ = near[radial[near] > rmax[bins[near]] - 0.0015]
            body_cut[out_] = True; flaps = int(len(out_))
        sides[side] = dict(t_brace=t_brace, ax=ax, lump_verts=int(hand.sum()), body_verts_cut=int((t[idx] > keep_t).sum()),
                           flap_verts_cut=flaps, stray_skin_cut=strays)
        log(f"hand {side}: bracer ends at t={t_brace * 1000:.1f} mm, old lump {hand.sum()} verts, {flaps} flap verts outside the bracer cut, {strays} stray skin verts cut")
    hands = []
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]
        scale = F["plen"] / 0.104
        w, hy, hx, pz = F["w"], F["hy"], F["hx"], F["palm"]
        parts = []
        # palm: cross-sections measured on the old lump (thumb and fingers left out), easing into the knuckle row
        hand = lump & (co[:, 0] * sx > 0)
        P = co[hand]
        dth = np.minimum(poly_dist(P, F["new"]["thumb"]), poly_dist(P, F["old"]["thumb"]))   # TRELLIS thumb left out too
        sP = (P - w) @ hy; uP = (P - w) @ hx; vP = (P - w) @ pz
        kn = np.stack([F["new"][f][0] for f in FINGERS])
        sk = float(((kn - w) @ hy).mean())
        a0s = {f: HALF_W[f] * scale for f in FINGERS}
        ui = float((kn[0] - w) @ hx) - a0s["f_index"] * 1.08
        up_ = float((kn[3] - w) @ hx) + a0s["f_pinky"] * 1.08
        vk = float(((kn - w) @ pz).mean())
        s_start = sides[side]["t_brace"] - 0.014
        s = np.arange(s_start, sk + 0.0061, 0.002)
        taper = OVR.get("wrist_taper_slope")                              # None: Karna's and Arjuna's palms as before
        taper = None if taper is None else float(taper)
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
            # a cubic along the palm: the percentile of each 1 cm slab jumps from slab to slab, and a running mean left
            # those jumps as ridges across the back of the hand every few mm, which caught the light as bands
            if ok.sum() >= 6:
                pf = np.polyfit(s[ok], st[ok, k], 3)
                lo_s, hi_s = s[ok].min(), s[ok].max()
                st[:, k] = np.polyval(pf, np.clip(s, lo_s, hi_s))
                if taper is not None:
                    # past the measured range the cubic was held constant, a kink that showed as a crease and a
                    # cuff-like band at the wrist (Krishna, Shalya): continue it with the end slope, easing flat
                    dp = np.polyder(pf); Lx = 0.006
                    b_ = s < lo_s; d_ = lo_s - s[b_]
                    st[b_, k] = np.polyval(pf, lo_s) - np.polyval(dp, lo_s) * Lx * (1 - np.exp(-d_ / Lx))
                    a_ = s > hi_s; d_ = s[a_] - hi_s
                    st[a_, k] = np.polyval(pf, hi_s) + np.polyval(dp, hi_s) * Lx * (1 - np.exp(-d_ / Lx))
        if taper is not None:
            # the wrist may not flare out of the palm by more than `taper` mm per mm toward the arm (the TRELLIS wrist
            # bulged 8 mm on the palm side and stood out of the bangle as a band), then a 3 mm Gaussian smooths it
            ds_ = float(s[1] - s[0])
            for i in range(len(s) - 2, -1, -1):
                st[i, 0] = max(st[i, 0], st[i + 1, 0] - taper * ds_); st[i, 2] = max(st[i, 2], st[i + 1, 2] - taper * ds_)
                st[i, 1] = min(st[i, 1], st[i + 1, 1] + taper * ds_); st[i, 3] = min(st[i, 3], st[i + 1, 3] + taper * ds_)
            g_ = np.exp(-0.5 * (np.arange(-6, 7) * ds_ / 0.003) ** 2); g_ /= g_.sum()
            for k in range(4):
                st[:, k] = np.convolve(np.pad(st[:, k], 6, mode="edge"), g_, mode="valid")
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
        parts.append(finger_geometry(f"MASTER_thumb_{side}", th, F["thumb_zs"], 0.0118 * scale, back=0.012 * scale,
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
    # skin tone of the forearm next to the bracer (sRGB texels of the body map): the hands are painted to match it
    tn = {n.name: n for n in hand_mat_template.node_tree.nodes if n.type == "TEX_IMAGE"}
    img_bc = tn["Image Texture"].image
    lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
    luv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", luv); luv = luv.reshape(-1, 2)
    TW, TH = img_bc.size
    px = np.empty(TW * TH * 4, np.float32); img_bc.pixels.foreach_get(px); px = px.reshape(TH, TW, 4)
    arm = np.zeros(len(co), bool)
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]; ax = sides[side]["ax"]; t = (co - F["w"]) @ ax
        radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
        arm |= (t > -0.30) & (t < sides[side]["t_brace"] - 0.03) & (radial < 0.07) & (co[:, 0] * sx > 0.2) & (skin > 0.5)
    if arm.sum() < 400:                       # a long arm guard (Arjuna) leaves little forearm skin: take the upper arm too
        for side, sx in (("L", 1), ("R", -1)):
            F = fit[side]; ax = sides[side]["ax"]; t = (co - F["w"]) @ ax
            radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
            arm |= (t > -0.60) & (t < sides[side]["t_brace"] - 0.03) & (radial < 0.09) & (co[:, 0] * sx > 0.12) & (skin > 0.5)
        log(f"forearm skin sample widened to the upper arm: {int(arm.sum())} verts")

    def texels(mask):
        on = mask[lv]
        return px[np.clip((luv[on, 1] * TH).astype(int), 0, TH - 1), np.clip((luv[on, 0] * TW).astype(int), 0, TW - 1), :3]
    ta, th = texels(arm), texels(lump)
    # the median and the middle half of the forearm texels: bright speculars and dark creases painted by TRELLIS left out
    ma = np.median(ta, 0); lo_, hi_ = np.percentile(ta, 25, 0), np.percentile(ta, 75, 0); sa = (hi_ - lo_) / 1.35
    mh, sh = th.mean(0), th.std(0)
    del px
    log(f"skin sRGB: forearm {np.round(ma, 3)} +- {np.round(sa, 3)} ({len(ta)} texels), old hands {np.round(mh, 3)} +- {np.round(sh, 3)}")

    # The old lump's paint is not transferred any more: its UV seams, the bracer's gold and the dark gaps between the
    # fused fingers came across as brown streaks and stretched bands, and its metal/rough map made the hands shiny in
    # glTF. Instead the colour is painted procedurally in object space (so no UV stretch can show): the forearm tone,
    # two octaves of soft mottling as strong as the forearm's own spread, slightly darker and redder knuckles and
    # finger joints on the back, a lighter palm side, warmer finger tips and pale nails. It is baked to the hand UVs, so
    # the glTF carries plain maps.
    Pn = vco(hj, world=False)
    attrs = {k: np.zeros(len(Pn), np.float32) for k in ("nail", "knuckle", "palmar", "tip")}
    for side in "LR":
        F = fit[side]
        r0 = 0.0095 * F["plen"] / 0.104
        rel_w = Pn - F["w"]
        near_hand = np.linalg.norm(rel_w, axis=1) < 0.2
        pal = np.clip((rel_w @ F["palm"]) / (1.6 * r0), -1, 1)
        attrs["palmar"] = np.maximum(attrs["palmar"], np.where(near_hand, smoothstep(0.1, 0.9, pal), 0))
        for f in FINGERS + ["thumb"]:
            c = F["new"][f]
            zs = F["thumb_zs"] if f == "thumb" else [F["palm"]] * 3           # pad side of each bone of this digit
            zf = zs[2]
            d = (c[3] - c[2]) / np.linalg.norm(c[3] - c[2])
            zb = zf - d * (zf @ d); zb /= np.linalg.norm(zb)
            xb = np.cross(d, zb)
            rel = Pn - c[2]
            along = (rel @ d) / np.linalg.norm(c[3] - c[2])
            lat = np.abs(rel @ xb); up = -(rel @ zb)
            r = HALF_W.get(f, 0.0105) * F["plen"] / 0.104
            near = np.linalg.norm(rel - np.outer(rel @ d, d), axis=1) < r * 1.6
            m = near & (along > 0.4) & (along < 1.05) & (up > 0.25 * r) & (lat < 0.55 * r)
            soft = 0.85 * smoothstep(0.4, 0.55, along) * (1 - smoothstep(0.38, 0.55, lat / r)) * smoothstep(0.25, 0.5, up / r)
            attrs["nail"] = np.maximum(attrs["nail"], np.where(m, soft, 0))
            dt = np.linalg.norm(Pn - c[3], axis=1)
            attrs["tip"] = np.maximum(attrs["tip"], np.exp(-(dt / (1.6 * r)) ** 2))
            for k in range(3):                                               # joints, on the back of the digit
                jd = np.linalg.norm(Pn - c[k], axis=1)
                yk = (c[k + 1] - c[k]) / np.linalg.norm(c[k + 1] - c[k])
                zk = zs[k] - yk * (zs[k] @ yk); zk /= np.linalg.norm(zk)
                back = smoothstep(0.0, 0.8, -((Pn - c[k]) @ zk) / r)
                attrs["knuckle"] = np.maximum(attrs["knuckle"], np.exp(-(jd / (1.15 * r)) ** 2) * back * (1.0 if k else 0.8))
    for k, v in attrs.items():
        a_ = hj.data.attributes.new(k, "FLOAT", "POINT"); a_.data.foreach_set("value", v.astype(np.float32))

    def lin(c):
        c = np.asarray(c, np.float64); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    base = lin(ma)
    mott = float(np.clip(np.mean(sa / np.maximum(ma, 1e-3)), 0.03, 0.09))    # forearm's own relative spread

    def paint(label, size, colorspace, mr=False):
        img = bpy.data.images.new(f"{NAME}_master_hands_{label}", size, size, alpha=False)
        img.colorspace_settings.name = colorspace
        mat = bpy.data.materials.new(f"tmp_paint_{label}"); mat.use_nodes = True
        nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        tc = N("ShaderNodeTexCoord")
        ns = []
        for sc_, det in ((55.0, 3.0), (420.0, 2.0)):
            nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = det
            L(tc.outputs["Object"], nz.inputs["Vector"]); ns.append(nz)
        att = {}
        for k in attrs:
            an = N("ShaderNodeAttribute"); an.attribute_name = k; att[k] = an.outputs["Fac"]
        def mrange(src, a, b, c, d):
            m = N("ShaderNodeMapRange"); m.inputs[1].default_value, m.inputs[2].default_value = a, b
            m.inputs[3].default_value, m.inputs[4].default_value = c, d; L(src, m.inputs[0]); return m.outputs[0]
        def mul(a, b):
            m = N("ShaderNodeMath"); m.operation = "MULTIPLY"; L(a, m.inputs[0])
            if isinstance(b, float): m.inputs[1].default_value = b
            else: L(b, m.inputs[1])
            return m.outputs[0]
        v1 = mrange(ns[0].outputs["Fac"], 0.3, 0.7, 1 - 1.6 * mott, 1 + 1.6 * mott)
        v2 = mrange(ns[1].outputs["Fac"], 0.3, 0.7, 1 - 0.6 * mott, 1 + 0.6 * mott)
        es = N("ShaderNodeEmission"); out = N("ShaderNodeOutputMaterial"); L(es.outputs[0], out.inputs[0])
        if mr:
            rough = mrange(ns[1].outputs["Fac"], 0.3, 0.7, 0.50, 0.60)
            mx = N("ShaderNodeMix"); mx.data_type = "FLOAT"; L(att["nail"], mx.inputs[0]); L(rough, mx.inputs[2])
            mx.inputs[3].default_value = 0.34
            cc = N("ShaderNodeCombineColor"); cc.inputs[0].default_value = 1.0; cc.inputs[2].default_value = 0.0
            L(mx.outputs[0], cc.inputs[1]); L(cc.outputs[0], es.inputs["Color"])
        else:
            v = mul(v1, v2)
            col = N("ShaderNodeMix"); col.data_type = "RGBA"; col.blend_type = "MULTIPLY"; col.inputs[0].default_value = 1.0
            col.inputs[6].default_value = (*base, 1.0); cv = N("ShaderNodeCombineColor"); L(v, cv.inputs[0]); L(v, cv.inputs[1]); L(v, cv.inputs[2])
            L(cv.outputs[0], col.inputs[7]); cur = col.outputs[2]
            for k, fac, tint in (("palmar", 0.55, (1.16, 1.08, 1.02)), ("knuckle", 0.35, (0.84, 0.74, 0.70)),
                                 ("tip", 0.30, (1.06, 0.90, 0.86))):
                tm = N("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"; tm.inputs[0].default_value = 1.0
                L(cur, tm.inputs[6]); tm.inputs[7].default_value = (*tint, 1.0)
                mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(mul(att[k], fac), mx.inputs[0]); L(cur, mx.inputs[6])
                L(tm.outputs[2], mx.inputs[7]); cur = mx.outputs[2]
            nl = N("ShaderNodeMix"); nl.data_type = "RGBA"; nl.inputs[0].default_value = 0.4
            L(cur, nl.inputs[6]); nl.inputs[7].default_value = (*lin((0.78, 0.60, 0.54)), 1.0)
            mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(att["nail"], mx.inputs[0]); L(cur, mx.inputs[6])
            L(nl.outputs[2], mx.inputs[7]); L(mx.outputs[2], es.inputs["Color"])
        tt = N("ShaderNodeTexImage"); tt.image = img; nt.nodes.active = tt
        hj.data.materials.clear(); hj.data.materials.append(mat)
        select_only(hj)
        bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, margin=12, use_clear=True)
        bpy.data.materials.remove(mat)
        return img
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
    sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
    final_bc = paint("BC", 2048, "sRGB")
    hmr = paint("MR", 1024, "Non-Color", mr=True)
    final_bc.name = f"{NAME}_master_hands_BC"
    tex_dir.mkdir(parents=True, exist_ok=True)
    for img, fn in ((final_bc, f"{FNAME}_master_hands_BC.png"), (hmr, f"{FNAME}_master_hands_MR.png")):
        p = common.no_overwrite(tex_dir / fn)
        img.filepath_raw = str(p); img.file_format = "PNG"; img.save(); img.pack()
        R.setdefault("textures", []).append(str(p))
    for k in attrs:
        hj.data.attributes.remove(hj.data.attributes[k])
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
                      new_min_axis_gap_mm=fit[s]["min_axis_gap_mm"], middle_finger_m=round(fit[s]["mid"], 4),
                      knuckle_tilt_deg=fit[s]["knuckle_tilt_deg"], palm_from_knuckles=fit[s]["palm_from_knuckles"],
                      thumb_fit=fit[s]["thumb_fit"]) for s in fit},
                      body_verts_cut=int(body_cut.sum()),
                      skin_srgb_forearm=np.round(ma, 3).tolist(), skin_srgb_old_hands=np.round(mh, 3).tolist(),
                      hand_paint="procedural (forearm tone, mottling, joints, palm, tips, nails), no transfer from the old lump",
                      voxel_mm=VOXEL * 1000, material=hm.name, hand_faces_both=hand_faces)
    return hm


# ==== 1b2. wrist blend: bare forearms ========================================================================================
def wrist_blend(body, rig, fit, hand_mat, R, reach0=0.025):
    """Where the forearm is bare (Krishna: his bangles are thin and the TRELLIS skin mask calls his blue arm cloth), the
    open end of the old forearm showed as a lip around the new wrist. The last `reach` metres of forearm before the
    hand are drawn onto the new hand's surface (0.4 mm inside it at the very end, eased in), so the arm flows into the
    hand without a step. Only vertices of other materials within 6 cm of the forearm axis move."""
    B = rig.data.bones
    me = body.data
    co = vco(body, world=False)
    hslot = next(i for i, s_ in enumerate(body.material_slots) if s_.material is hand_mat)
    pm = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("material_index", pm)
    lt = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lt)
    ln = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", ln)
    is_hand = np.zeros(len(co), bool); is_hand[lt[np.repeat(pm == hslot, ln)]] = True
    hp = [p for p in me.polygons if p.material_index == hslot]
    hv = np.nonzero(is_hand)[0]; remap = -np.ones(len(co), np.int64); remap[hv] = np.arange(len(hv))
    bvh = BVHTree.FromPolygons([Vector(c) for c in co[hv]], [[int(remap[v]) for v in p.vertices] for p in hp])
    # custom normals: read now (they are stored relative to the surface, so moving vertices would turn them); the moved
    # arm vertices then take the hand's smooth normal at the spot they land on, eased in like the move itself, so the
    # shading runs on across the seam (a stale arm normal showed as a soft light or dark ring)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(hv))
    for j_, v_ in enumerate(hv):
        kd.insert(Vector(co[v_]), j_)
    kd.balance()
    vn = np.zeros((len(co), 3)); np.add.at(vn, lt[np.repeat(pm == hslot, ln)], cn[np.repeat(pm == hslot, ln)])
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)          # hand vertex normals (mean of corners)
    new_n = {}
    moved = {}
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]; reach = reach0
        ax = F["w"] - np.array(B[f"DEF-forearm.{side}"].head_local); ax /= np.linalg.norm(ax)
        t = (co - F["w"]) @ ax; radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
        hand_t = t[is_hand & (co[:, 0] * sx > 0)]
        t0 = float(np.percentile(hand_t, 1))                          # where the new hand starts inside the arm
        t_end = float(R["hands"]["per_side"][side]["t_brace"]) + max(float(OVR.get("wrist_keep_mm", 4.0)), 0.0) / 1000 + 0.006
        reach = min(reach, t_end - t0 - 0.004)                        # only where the new hand is under the arm
        # (t_end: the arm's open end, the bracer or sleeve end or the kept skin, whichever is further, plus 6 mm)
        if reach < 0.004:
            moved[side] = dict(verts=0, skipped="the new hand barely reaches under the arm"); continue
        sel = np.nonzero(~is_hand & (t > t_end - reach) & (t <= t_end) & (radial < 0.06) & (co[:, 0] * sx > 0.15))[0]
        n_ = 0
        for i in sel:
            loc, nrm, _, d = bvh.find_nearest(Vector(co[i]))
            if loc is None or d > 0.035:
                continue
            k = float(smoothstep(t_end - reach, t_end, np.array([t[i]]))[0])
            tgt = np.array(loc) - np.array(nrm) * 0.0004
            # never pull a vertex out to the hand: only inward moves (the arm end wider than the hand)
            if (co[i] - tgt) @ np.array(nrm) < 0:
                continue
            co[i] = co[i] * (1 - k) + tgt * k; n_ += 1
            if OVR.get("wrist_normals", True):
                hn = np.zeros(3)
                for (_, j_, dd) in kd.find_n(Vector(loc), 4):
                    hn += vn[hv[j_]] / max(dd, 1e-4)
                new_n[i] = (hn / max(np.linalg.norm(hn), 1e-9), k)
        moved[side] = dict(verts=n_, reach_mm=round(reach * 1000, 1), hand_starts_t_mm=round(t0 * 1000, 1), arm_end_t_mm=round(t_end * 1000, 1))
    me.vertices.foreach_set("co", co.ravel()); me.update()
    if new_n:
        idx_ = np.array(list(new_n.keys())); onv = np.zeros(len(co), bool); onv[idx_] = True
        tgt_n = np.zeros((len(co), 3)); kk = np.zeros(len(co))
        for i, (n3, k) in new_n.items():
            tgt_n[i] = n3; kk[i] = k
        sel_l = onv[lt]
        mixed = cn[sel_l] * (1 - kk[lt[sel_l]])[:, None] + tgt_n[lt[sel_l]] * kk[lt[sel_l]][:, None]
        cn[sel_l] = mixed / np.maximum(np.linalg.norm(mixed, axis=1, keepdims=True), 1e-9)
        me.normals_split_custom_set(cn.tolist()); me.update()
        for side in moved:
            moved[side]["normals_set"] = True
    R.setdefault("hands", {})["wrist_blend"] = moved
    log("wrist blend", moved)


# ==== 1c. hand tone: match the rendered forearm ==============================================================================
def skin_match(body, rig, fit, hand_mat, R, tmp, AL, iters=3):
    """The hand colour is painted from the median forearm texel, but the hands then go through the skin material with
    weaker subsurface scatter (so the thin fingers do not glow) and some heroes saturate or recolour the skin in the
    material, so they can come out a little darker or more saturated than the arm. This poses both arms out to the side,
    palms down (no body next to the hands to shade them), renders each arm from above under an even white sky (no
    lights, Standard view) plus an ID pass (back of the hand red, bare forearm skin within 22 cm of the wrist green; skipped when an arm guard leaves too little of it), compares the median linear
    colour of the two and scales the hand base colour map to close the gap (all steps together at most -30 / +60 % per channel), up to
    `iters` times. The map is changed in place; the caller re-saves it."""
    sc = bpy.context.scene
    tn = {n.name: n for n in hand_mat.node_tree.nodes if n.type == "TEX_IMAGE"}
    img = tn["Image Texture"].image
    B = rig.data.bones
    me = body.data
    co = vco(body, world=False)
    skin = point_attr(body, "skin")
    hslot = next(i for i, s_ in enumerate(body.material_slots) if s_.material is hand_mat)
    pm = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("material_index", pm)
    lt = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lt)
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
    ln = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", ln)
    is_hand = np.zeros(len(co), bool)
    is_hand[lt[np.repeat(pm == hslot, ln)]] = True
    zone = np.zeros(len(co), np.float32); hz = np.zeros(len(co), np.float32)
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]
        ax = F["w"] - np.array(B[f"DEF-forearm.{side}"].head_local); ax /= np.linalg.norm(ax)
        t = (co - F["w"]) @ ax; radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
        zone = np.maximum(zone, ((t > -0.22) & (t < -0.01) & (radial < 0.085) & (co[:, 0] * sx > 0.12) & ~is_hand).astype(np.float32))
        s_ = (co - F["w"]) @ F["hy"]
        hz = np.maximum(hz, (is_hand & (co[:, 0] * sx > 0) & (s_ > 0.15 * F["plen"]) & (s_ < 0.8 * F["plen"])).astype(np.float32))
    zone *= (skin > 0.5)
    for nm, v in (("match_zone", zone), ("match_hand", hz)):
        a_ = me.attributes.new(nm, "FLOAT", "POINT"); a_.data.foreach_set("value", v)
    old = dict(world=sc.world, cam=sc.camera, engine=sc.render.engine, rx=sc.render.resolution_x, ry=sc.render.resolution_y,
               view=sc.view_settings.view_transform, look=sc.view_settings.look, fp=sc.render.filepath,
               ft=sc.render.film_transparent)
    hidden = []
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVES", "LIGHT") and o is not body and not o.hide_render:
            o.hide_render = True; hidden.append(o)
    subs = [(m, m.show_render) for m in body.modifiers if m.type == "SUBSURF"]
    for m, _ in subs:
        m.show_render = False
    w_sky = bpy.data.worlds.new("match_sky"); w_sky.use_nodes = True
    w_sky.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w_sky.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    w_blk = bpy.data.worlds.new("match_black"); w_blk.use_nodes = True
    w_blk.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    cd = bpy.data.cameras.new("match_cam"); cd.type = "ORTHO"; cam = bpy.data.objects.new("match_cam", cd)
    sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = THREADS
    sc.render.resolution_x = sc.render.resolution_y = 240; sc.render.resolution_percentage = 100; sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    idm = bpy.data.materials.new("match_id"); idm.use_nodes = True; nt = idm.node_tree; nt.nodes.clear()
    es = nt.nodes.new("ShaderNodeEmission"); out_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(es.outputs[0], out_.inputs[0])
    cc = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(cc.outputs[0], es.inputs[0])
    for k, nm in ((0, "match_hand"), (1, "match_zone")):
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = nm; nt.links.new(at.outputs["Fac"], cc.inputs[k])
    slots = [(i, s_.material) for i, s_ in enumerate(body.material_slots)]
    P = AL.Poser(rig, bpy.data.objects.get(rig.name[:-4] + "_head"))

    def lin(c):
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    def render(path, idpass):
        if idpass:
            sc.world = w_blk; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.filter_width = 0.01
            for i, _ in slots:
                body.material_slots[i].material = idm
        else:
            sc.world = w_sky; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.filter_width = 1.5
            for i, m in slots:
                body.material_slots[i].material = m
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(path)); n = im.size[0] * im.size[1]; a = np.empty(n * 4, np.float32); im.pixels.foreach_get(a)
        bpy.data.images.remove(im)
        return a.reshape(-1, 4)[:, :3]

    def measure(k):
        hp, ap = [], []
        P.begin()
        for sd in "LR":
            P.arm(sd, (1, 0, -0.25), (1, 0, -0.25), palm=(0, 0, -1))
        P.apply_face(); bpy.context.view_layer.update()
        for side in "LR":
            wst = np.array(P.wp(f"DEF-hand.{side}")); elb = np.array(P.wp(f"DEF-forearm.{side}")); sh_ = np.array(P.wp(f"DEF-upper_arm.{side}"))
            for scale in (0.34, 0.5):
                cd.ortho_scale = scale
                tgt = wst + (elb - wst) * (0.15 if scale < 0.4 else 0.4)
                cam.location = Vector(tgt + np.array([0, -0.15, 1.0]))
                cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
                ids = render(tmp / f"match_{side}_id.png", True)
                hm_ = (ids[:, 0] > 0.9) & (ids[:, 1] < 0.05); am_ = (ids[:, 1] > 0.9) & (ids[:, 0] < 0.05)
                if am_.sum() >= 400 or scale == 0.5:
                    break
            col = lin(render(tmp / f"match_{side}_{k}.png", False))
            hp.append(col[hm_]); ap.append(col[am_])
        H_, A_ = np.concatenate(hp), np.concatenate(ap)
        return np.median(H_, 0), np.median(A_, 0), len(H_), len(A_)

    steps = []
    total = np.ones(3)
    best = None                                     # (error, step, pixels): a material that recolours the skin (Shalya)
    try:                                            # can make the steps overshoot; the closest map is kept
        for k in range(iters + 1):
            mh, ma, nh, na = measure(k)
            gain = ma / np.maximum(mh, 1e-4)
            err = float(np.abs(np.log(np.maximum(gain, 1e-4))).max())
            if best is None or err < best[0]:
                cur = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(cur)
                best = (err, k, cur, total.copy())
            steps.append(dict(hand=np.round(mh, 4).tolist(), arm=np.round(ma, 4).tolist(), hand_px=int(nh), arm_px=int(na),
                              gain=np.round(gain, 3).tolist()))
            log(f"skin match {k}: hand {np.round(mh, 3)} arm {np.round(ma, 3)} ({nh}/{na} px) gain {np.round(gain, 3)}")
            if na < 300 or nh < 150:
                steps[-1]["skipped"] = "too little bare forearm next to the hands (an arm guard covers it)"
                log("skin match skipped: too little bare forearm in view"); break
            if k == iters or np.abs(gain - 1).max() < 0.02:
                break
            hi = float(OVR.get("skin_gain_max", 1.6))
            gain = np.clip(gain, 0.7 / total, hi / total)                   # all steps together: -30 % to +60 % (default)
            if np.abs(gain - 1).max() < 0.005:                               # at the limit: another render changes nothing
                steps[-1]["at_limit"] = True; break
            total = total * gain
            n = img.size[0] * img.size[1]
            px = np.empty(n * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(-1, 4)
            l_ = np.clip(lin(px[:, :3]) * gain, 0, 1)
            px[:, :3] = np.where(l_ <= 0.0031308, l_ * 12.92, 1.055 * np.power(l_, 1 / 2.4) - 0.055)
            img.pixels.foreach_set(px.ravel()); img.update()
        if best is not None and best[1] != len(steps) - 1:
            img.pixels.foreach_set(best[2]); img.update(); total = best[3]
            log(f"skin match: step {best[1]} was the closest, kept")
        R.setdefault("hands", {})["skin_match_kept_step"] = None if best is None else best[1]
    finally:
        P.begin(); bpy.context.view_layer.update()
        for i, m in slots:
            body.material_slots[i].material = m
        for o in hidden:
            o.hide_render = False
        for m, v in subs:
            m.show_render = v
        sc.world = old["world"]; sc.camera = old["cam"]; sc.render.engine = old["engine"]
        sc.render.resolution_x, sc.render.resolution_y = old["rx"], old["ry"]
        sc.view_settings.view_transform = old["view"]; sc.view_settings.look = old["look"]; sc.render.filepath = old["fp"]
        sc.render.film_transparent = old["ft"]; sc.cycles.filter_width = 1.5
        bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
        for w_ in (w_sky, w_blk):
            bpy.data.worlds.remove(w_)
        bpy.data.materials.remove(idm)
        for nm in ("match_zone", "match_hand"):
            me.attributes.remove(me.attributes[nm])
    R.setdefault("hands", {})["skin_match"] = dict(steps=steps, total_gain=np.round(total, 3).tolist())
    return img


# ==== 1d. wrist colour: the hand map and material run into the arm's at the seam ================================================
def wrist_match(body, rig, fit, hand_mat, R, span=0.024):
    """The hand material scatters less than the body's (thin fingers glowed) and skin_match then lifted the hand map by
    its gain (Krishna about 1.3x) so that the hand renders like the forearm. Both ends were right, but at the seam a
    lifted map with weak scatter met the arm's plain map with full scatter, which read as a soft colour ring. Over the
    first `span` m of hand past the arm's open end the hand now becomes the arm's material: its subsurface weight and
    scale ease to the body's (attribute wrist_mix, 1 at the seam, 0 at `span`) and its map eases back to the unlifted
    paint (the forearm's own median tone) in step, and its `skin` attribute (which drives the body material's skin or
    cloth look) runs from the arm's value to 1, so every point of the wrist renders like the forearm. Sampling the
    arm texels at the seam was tried and dropped: on Krishna they are the shadowed skin under the bangle. The map is
    changed in place; the caller saves it."""
    B = rig.data.bones
    me = body.data
    co = vco(body, world=False)
    hslot = next(i for i, s_ in enumerate(body.material_slots) if s_.material is hand_mat)
    pm = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("material_index", pm)
    lt = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lt)
    ln = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", ln)
    lm = np.repeat(pm, ln)
    is_hand = np.zeros(len(co), bool); is_hand[lt[lm == hslot]] = True
    luv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", luv); luv = luv.reshape(-1, 2)
    gain = np.array(R.get("hands", {}).get("skin_match", {}).get("total_gain", [1.0, 1.0, 1.0]), np.float32)
    skin = point_attr(body, "skin").astype(np.float32)

    def lin(c):
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    def srgb(c):
        c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    wm = np.zeros(len(co), np.float32)
    info = {}
    for side, sx in (("L", 1), ("R", -1)):
        F = fit[side]
        ax = F["w"] - np.array(B[f"DEF-forearm.{side}"].head_local); ax /= np.linalg.norm(ax)
        t = (co - F["w"]) @ ax
        t_end = float(R["hands"]["per_side"][side]["t_brace"]) + max(float(OVR.get("wrist_keep_mm", 4.0)), 0.0) / 1000 + 0.006
        hs = np.nonzero(is_hand & (co[:, 0] * sx > 0))[0]
        wm[hs] = (1 - smoothstep(t_end - 0.002, t_end + span, t[hs])).astype(np.float32)
        radial = np.linalg.norm((co - F["w"]) - t[:, None] * ax, axis=1)
        ring = ~is_hand & (t > t_end - 0.03) & (t <= t_end) & (radial < 0.06) & (co[:, 0] * sx > 0.15)
        s_arm = float(np.median(skin[ring])) if ring.sum() >= 12 else 1.0
        if "wrist_skin_attr" in OVR:                                   # Shalya: the ring mixes bangle (0) and skin (1)
            s_arm = float(OVR["wrist_skin_attr"])
        # the body material switches on the `skin` attribute (saturation, scatter, roughness, skin or cloth bump);
        # Krishna's forearm is marked cloth (skin 0) by the TRELLIS mask, the new hand skin 1: that switch was the ring.
        # The hand's skin value now runs from the arm's at the seam to 1 over the same span
        skin[hs] = s_arm + (1 - s_arm) * (1 - wm[hs])
        info[side] = dict(arm_end_t_mm=round(t_end * 1000, 1), hand_verts_blended=int((wm[hs] > 0.002).sum()),
                          arm_skin_attr=round(s_arm, 3))
    a_ = me.attributes.get("wrist_mix") or me.attributes.new("wrist_mix", "FLOAT", "POINT"); a_.data.foreach_set("value", wm)
    sa_ = me.attributes.get("skin")
    if sa_ is not None and sa_.domain == "POINT":
        sa_.data.foreach_set("value", skin.astype(np.float32))
    # (1) the map: rasterise the hand's UV triangles that carry any blend; texel scale = 1 - w + w / gain (linear)
    tn = {n.name: n for n in hand_mat.node_tree.nodes if n.type == "TEX_IMAGE"}
    img = tn["Image Texture"].image
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(img.size[1], img.size[0], 4)
    Hh, Wh = px.shape[:2]
    me.calc_loop_triangles()
    tri_l = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", tri_l); tri_l = tri_l.reshape(-1, 3)
    tri_p = np.empty(len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get("polygon_index", tri_p)
    sel_t = np.nonzero((pm[tri_p] == hslot) & (wm[lt[tri_l]].max(1) > 0.002))[0]
    wsum = np.zeros((Hh, Wh), np.float32); hits = np.zeros((Hh, Wh), np.float32)
    for ti in sel_t:
        L3 = tri_l[ti]; P2 = luv[L3] * np.array([Wh, Hh]) - 0.5; vv = lt[L3]
        x0, y0 = np.floor(P2.min(0) - 2).astype(int); x1, y1 = np.ceil(P2.max(0) + 2).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, Wh - 1), min(y1, Hh - 1)
        if x1 < x0 or y1 < y0:
            continue
        Tm = np.array([[P2[1, 0] - P2[0, 0], P2[2, 0] - P2[0, 0]], [P2[1, 1] - P2[0, 1], P2[2, 1] - P2[0, 1]]])
        det = np.linalg.det(Tm)
        if abs(det) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        b1, b2 = np.linalg.solve(Tm, np.stack([gx.ravel() - P2[0, 0], gy.ravel() - P2[0, 1]])); b0 = 1 - b1 - b2
        e_ = 1.5 / max(np.sqrt(abs(det)), 1.0)                            # about 1.5 px of bleed past each edge
        inside = (b0 > -e_) & (b1 > -e_) & (b2 > -e_)
        if not inside.any():
            continue
        B3 = np.clip(np.stack([b0, b1, b2], 1)[inside], 0, None); B3 /= B3.sum(1, keepdims=True)
        X = gx.ravel()[inside]; Y = gy.ravel()[inside]
        np.add.at(wsum, (Y, X), B3 @ wm[vv]); np.add.at(hits, (Y, X), 1)
    has = hits > 0
    w2 = np.where(has, wsum / np.maximum(hits, 1), 0)[..., None]                # mean over the triangles that hit a texel
    scale = 1 - w2 + w2 / np.maximum(gain, 1e-3)[None, None, :]
    px[..., :3] = np.where(has[..., None], srgb(lin(px[..., :3]) * scale), px[..., :3])
    img.pixels.foreach_set(px.ravel()); img.update()
    # (2) the material: subsurface weight and scale run from the hand's to the body's over the same span (build_hands
    # took the scale x0.4 and the weight's constants x0.6 for the hands; the body's values are those undone)
    nt = hand_mat.node_tree; hb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "wrist_mix"; at.name = at.label = "wrist_mix"
    for sock, undo in (("Subsurface Scale", 1 / 0.4), ("Subsurface Weight", 1 / 0.6)):
        si = hb.inputs[sock]
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "FLOAT"; mix.name = mix.label = f"wrist_mix {sock}"
        nt.links.new(at.outputs["Fac"], mix.inputs[0])
        if si.links:
            fn = si.links[0].from_node; fs = si.links[0].from_socket
            nt.links.new(fs, mix.inputs[2])
            if fn.type == "MATH":
                cp = nt.nodes.new("ShaderNodeMath"); cp.operation = fn.operation; cp.use_clamp = fn.use_clamp
                for k_, ii in enumerate(fn.inputs):
                    if ii.links:
                        nt.links.new(ii.links[0].from_socket, cp.inputs[k_])
                    else:
                        cp.inputs[k_].default_value = ii.default_value * undo
                nt.links.new(cp.outputs[0], mix.inputs[3])
            else:
                nt.links.new(fs, mix.inputs[3])
        else:
            mix.inputs[2].default_value = si.default_value; mix.inputs[3].default_value = si.default_value * undo
        nt.links.new(mix.outputs[0], si)
    R.setdefault("hands", {})["wrist_match"] = dict(span_mm=span * 1000, per_side=info, texels_changed=int(has.sum()),
                                                    gain_undone_at_seam=np.round(gain, 3).tolist(),
                                                    material="subsurface weight and scale ease to the body's (attribute wrist_mix)")
    log("wrist match", R["hands"]["wrist_match"])
    return img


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


def dhoti_present(body, rig, stretch):
    """True if cloth bridges the legs (a dhoti, a skirt, wide trousers sewn from one TRELLIS shell): cloth vertices
    (skin < 0.5) between the knees and the hips that sit between the two leg centres and carry weights of both legs,
    or a lunge that already tears the cloth below the waist. Bare legs or separate fitted trousers return False."""
    B = rig.data.bones
    co = vco(body, world=False)
    skin = point_attr(body, "skin")
    xl, xr = float(B["DEF-thigh.L"].head_local.x), float(B["DEF-thigh.R"].head_local.x)
    zk = float(B["DEF-shin.L"].head_local.z); zh = float(B["DEF-thigh.L"].head_local.z)
    W = get_weights(body, [f"DEF-thigh.L", "DEF-thigh.L.001", "DEF-shin.L", "DEF-shin.L.001",
                           "DEF-thigh.R", "DEF-thigh.R.001", "DEF-shin.R", "DEF-shin.R.001"])
    wl, wr = W[:, :4].sum(1), W[:, 4:].sum(1)
    mid = (co[:, 2] > zk) & (co[:, 2] < zh) & (np.abs(co[:, 0] - (xl + xr) / 2) < 0.3 * abs(xl - xr)) & (skin < 0.5)
    both = mid & (wl > 0.05) & (wr > 0.05)
    tears = max((v["edges_over_4x"] for v in stretch.values()), default=0)
    found = bool(both.sum() >= 200 or tears >= 100)
    return found, dict(cloth_between_legs_verts=int(mid.sum()), with_both_legs=int(both.sum()), lunge_edges_over_4x=int(tears))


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
    p = common.no_overwrite(tex_dir / f"{FNAME}_master_body_N.png")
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


# ==== 3b. hair curves to mesh cards (glTF carries no curves) ====================================================================
HAIR_CLUMP = 6                                                                       # strands per card (mean)


def hair_cards(rig, NAME, tex_dir, R):
    """Hair curves (a CURVES object, e.g. arjuna_bare's 9500 strands) do not export to glTF: only the hair cap did. Here
    the strands are grouped into clumps of about HAIR_CLUMP neighbouring roots (k-means on the roots), each clump becomes
    one card: a ribbon along the clump's mean strand (resampled to the strand's point count), as wide as the clump's
    spread (4 to 12 mm, narrowing to 45 % at the tip), lying flat on the head (its width is square to the strand and to
    the direction out from the skull centre). UV: V root to tip, U one of four strand-texture columns. The strand map
    (512 x 1024, base colour + alpha) is painted here: thin strands of the hair's own dark brown with random tone, alpha
    fading at the card edges and the tips. The material is a Principled BSDF with an alpha clip (glTF MASK, cut 0.5),
    double sided. The cards are skinned 100 % to the bone the curves ride (DEF-spine.006, the head) with an Armature
    modifier, so they export as a skinned mesh. The curves stay in the .blend for Cycles; the cards are hidden in
    renders there (export_meshes takes them by name)."""
    out = {}
    for hc in [o for o in bpy.data.objects if o.type == "CURVES" and o.parent == rig]:
        cv = hc.data
        n = len(cv.curves)
        off = np.empty(n + 1, np.int64); cv.curve_offset_data.foreach_get("value", off)
        pts = np.empty(len(cv.points) * 3, np.float64); cv.attributes["position"].data.foreach_get("vector", pts)
        pts = pts.reshape(-1, 3)
        M = np.array(hc.matrix_world); pts = pts @ M[:3, :3].T + M[:3, 3]
        npt = int(np.median(np.diff(off)))
        strands = []
        for i in range(n):                                     # every strand resampled to npt points by arc length
            sp = pts[off[i]:off[i + 1]]
            if len(sp) < 2:
                continue
            seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]
            u = np.linspace(0, seg[-1], npt)
            strands.append(np.stack([np.interp(u, seg, sp[:, k]) for k in range(3)], 1))
        S = np.array(strands); roots = S[:, 0]
        bone = hc.parent_bone or "DEF-spine.006"
        hb = rig.data.bones[bone]
        centre = (np.array(rig.matrix_world @ hb.head_local) + np.array(rig.matrix_world @ hb.tail_local)) / 2
        # k-means on the roots (plus a little of the tip, so strands that part ways stay apart)
        feat = np.c_[roots, S[:, -1] * 0.3]
        k = max(n // HAIR_CLUMP, 1)
        rng = np.random.default_rng(3)
        C = feat[rng.choice(len(feat), k, replace=False)]
        for _ in range(12):
            lab = np.empty(len(feat), np.int64)
            for a0 in range(0, len(feat), 2000):
                d = ((feat[a0:a0 + 2000, None, :] - C[None]) ** 2).sum(2); lab[a0:a0 + 2000] = d.argmin(1)
            cnt = np.bincount(lab, minlength=k)
            sums = np.zeros_like(C); np.add.at(sums, lab, feat)
            ok = cnt > 0; C[ok] = sums[ok] / cnt[ok, None]
        cards = [np.nonzero(lab == j)[0] for j in range(k) if (lab == j).any()]
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        nquads = 0
        for ci, mem in enumerate(cards):
            Cs = S[mem].mean(0)                                         # mean strand of the clump
            spread = np.sqrt(((S[mem] - Cs[None]) ** 2).sum(2).mean(0)) if len(mem) > 1 else np.zeros(npt)
            half = np.clip(spread * 1.6, 0.002, 0.006)
            half *= 1 - 0.55 * np.linspace(0, 1, npt) ** 1.5
            T = np.gradient(Cs, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
            out_ = Cs - centre; out_ /= np.maximum(np.linalg.norm(out_, axis=1, keepdims=True), 1e-9)
            W = np.cross(T, out_); W /= np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-9)
            col = ci % 4; u0, u1 = col * 0.25 + 0.01, col * 0.25 + 0.24
            left = [bm.verts.new(Cs[i] - W[i] * half[i]) for i in range(npt)]
            right = [bm.verts.new(Cs[i] + W[i] * half[i]) for i in range(npt)]
            for i in range(npt - 1):
                f = bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
                v_a, v_b = i / (npt - 1), (i + 1) / (npt - 1)
                for lp, uv in zip(f.loops, ((u0, v_a), (u1, v_a), (u1, v_b), (u0, v_b))):
                    lp[uvl].uv = uv
                nquads += 1
        me = bpy.data.meshes.new(f"{NAME}_hair_cards"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"{NAME}_hair_cards", me); bpy.context.scene.collection.objects.link(o)
        for p_ in me.polygons:
            p_.use_smooth = True
        o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
        g = o.vertex_groups.new(name=bone); g.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig
        # strand texture: 4 columns, each a card's width; thin strands of random tone, alpha fades at the edges and tips
        TWd, THd = 512, 1024
        hm_ = next((m for m in cv.materials if m), None)
        base = np.array([0.055, 0.032, 0.020])                     # sRGB of melanin 0.93 hair in the check renders
        img = np.zeros((THd, TWd, 4), np.float32)
        x = np.arange(TWd); vv = np.linspace(0, 1, THd)[:, None]
        rng = np.random.default_rng(11)
        a = np.zeros((THd, TWd)); tone = np.ones((THd, TWd))
        for _ in range(420):
            cx = rng.uniform(0, TWd); w_ = rng.uniform(0.6, 1.6); tl = rng.uniform(0.75, 1.0)
            wav = rng.uniform(-1.5, 1.5) * np.sin(vv[:, 0] * rng.uniform(3, 8) + rng.uniform(0, 6))
            prof = np.exp(-((x[None, :] - cx - wav[:, None]) / w_) ** 2) * (vv < tl)
            a = np.maximum(a, prof * rng.uniform(0.7, 1.0))
            tone = np.where(prof > 0.3, rng.uniform(0.6, 1.7), tone)
        colx = (x % 128) / 127.0
        edge = smoothstep(0.0, 0.18, colx) * smoothstep(0.0, 0.18, 1 - colx)
        a = np.clip(a * 1.25, 0, 1) * edge[None, :] * (1 - smoothstep(0.82, 1.0, vv))
        a = np.maximum(a, (smoothstep(0.0, 0.25, colx) * smoothstep(0.0, 0.25, 1 - colx))[None, :] * (1 - smoothstep(0.0, 0.25, vv)) * 0.9)
        rgb = np.clip(base[None, None, :] * tone[..., None] * (0.85 + 0.3 * vv[..., None]), 0, 1)
        img[..., :3] = rgb; img[..., 3] = a
        im = bpy.data.images.new(f"{NAME}_hair_cards_BC", TWd, THd, alpha=True)
        im.pixels.foreach_set(img.ravel())                          # row 0 = V 0 = the roots
        tex_dir.mkdir(parents=True, exist_ok=True)
        pth = common.no_overwrite(tex_dir / f"{FNAME}_master_hair_cards_BC.png")
        im.filepath_raw = str(pth); im.file_format = "PNG"; im.save(); im.pack()
        mat = bpy.data.materials.new(f"{NAME}_hair_cards"); mat.use_nodes = True
        nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.name = tx.label = "hair_strands_tex"; tx.image = im
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        rd = nt.nodes.new("ShaderNodeMath"); rd.operation = "ROUND"
        nt.links.new(tx.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], bs.inputs["Alpha"])
        bs.inputs["Roughness"].default_value = 0.5
        bs.inputs["Specular IOR Level"].default_value = 0.4
        mat.use_backface_culling = False
        try:
            mat.surface_render_method = "DITHERED"
        except Exception:                                           # noqa: BLE001
            pass
        me.materials.append(mat)
        o.hide_render = True                                        # Cycles keeps the curves; the cards are for glTF
        out[o.name] = dict(source=hc.name, strands=int(n), points_per_strand=npt, cards=len(cards), quads=nquads,
                           tris=2 * nquads, verts=len(me.vertices), bone=bone, texture=str(pth),
                           hair_material_source=hm_.name if hm_ else None)
        log(f"hair cards: {n} strands -> {len(cards)} cards, {nquads} quads, skinned to {bone}")
    R["hair_cards"] = out or dict(skipped="no hair curves on the rig")


# ==== glTF export with plain PBR materials ===================================================================================
def gltf_export(path, rig, meshes):
    swaps = []
    for o in meshes:
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            imgs = {n.name: n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
            if "Image Texture" not in imgs and o.name.endswith("_hair_cap"):
                # the hair cap's colour is procedural (object space), which glTF exported as plain white and which
                # showed between the hair cards: it goes out as the cap's own dark hair colour and roughness
                bsd = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                bl = bsd.inputs["Base Color"].links if bsd else ()
                if bl and bl[0].from_node.type == "MIX":
                    s = bpy.data.materials.new(m.name + "_gltf"); s.use_nodes = True; bs = s.node_tree.nodes["Principled BSDF"]
                    bs.inputs["Base Color"].default_value = tuple(bl[0].from_node.inputs[6].default_value)
                    rl = bsd.inputs["Roughness"].links
                    bs.inputs["Roughness"].default_value = rl[0].from_node.inputs[2].default_value if rl and rl[0].from_node.type == "MIX" \
                        else bsd.inputs["Roughness"].default_value
                    swaps.append((o, i, m, s)); slot.material = s
                continue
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


FIST = (90, 50)                       # Poser.fingers(side, curl, thumb=...) of the fist the clips use (punch, sword, mace)
GRIP = (82, 50)                       # and of the bow hand in bow_draw


def hand_metrics(P, NAME, side):
    """posed-hand numbers: fingertips to the palm centre (bone axes, as before), fingertips and thumb tip to the skin
    of the palm / of the index and middle fingers (the evaluated body mesh), in mm"""
    body = bpy.data.objects[f"{NAME}_body"]
    out = {}
    tips = [P.wp(f"DEF-{f}.03.{side}", tail=True) for f in FINGERS]
    pc = (P.wp(f"DEF-hand.{side}") + P.wp(f"DEF-f_middle.01.{side}")) / 2
    out["fist_tip_to_palm_mm"] = round(sum((t - pc).length for t in tips) / 4 * 1000, 1)
    names = [f"DEF-hand.{side}"] + [f"DEF-palm.0{k}.{side}" for k in range(1, 5)]
    fn = [f"DEF-{f}.0{k}.{side}" for f in ("f_index", "f_middle") for k in (2, 3)]
    W = get_weights(body, names + fn)
    palm_v = W[:, :len(names)].sum(1) > 0.6
    fing_v = W[:, len(names):].sum(1) > 0.6
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m = ev.to_mesh()
    X = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", X); ev.to_mesh_clear()
    X = X.reshape(-1, 3) @ np.array(body.matrix_world)[:3, :3].T + np.array(body.matrix_world)[:3, 3]
    if len(X) == len(palm_v) and palm_v.any():
        Pv = X[palm_v]
        out["fist_tip_to_palm_skin_mm"] = round(float(np.mean([np.linalg.norm(Pv - np.array(t), axis=1).min() for t in tips])) * 1000, 1)
        tt = np.array(P.wp(f"DEF-thumb.03.{side}", tail=True))
        if fing_v.any():
            out["thumb_tip_to_index_middle_skin_mm"] = round(float(np.linalg.norm(X[fing_v] - tt, axis=1).min()) * 1000, 1)
    return out


def hands_cells(file_label, NAME, tmp, AL, size=400, samples=16):
    """close-ups of the left hand: fist and bow grip, each from the front, the side and the top"""
    rig = bpy.data.objects[f"{NAME}_rig"]
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    P = AL.Poser(rig, bpy.data.objects.get(f"{NAME}_head"))
    sh = Shooter(size, samples)
    bow = grip_bow(P, AL)
    cells, nums = [], {}
    # views in the hand's own frame (the rest hand turned with the posed hand bone): front looks at the knuckles of the
    # fist, side at its thumb side, top at its palm side (the top of a vertical fist, where the thumb crosses the fingers)
    B = rig.data.bones
    palm_r = B["ORG-f_middle.01.L"].matrix_local.col[2].xyz.normalized()
    thumb_r = (B["ORG-f_index.01.L"].head_local - B["ORG-f_pinky.01.L"].head_local).normalized()
    for pose, fv, show_bow in (("fist", FIST, False), ("bow grip", GRIP, True)):
        P.begin(); P.fingers("L", fv[0], thumb=fv[1]); P.apply_face(); bow.hide_render = not show_bow; bpy.context.view_layer.update()
        nums[pose] = hand_metrics(P, NAME, "L")
        pb = rig.pose.bones["DEF-hand.L"]
        Rw = (rig.matrix_world @ pb.matrix).to_3x3().normalized() @ pb.bone.matrix_local.to_3x3().normalized().inverted()
        hy_w = (P.wp("DEF-f_middle.01.L") - P.wp("DEF-hand.L")).normalized()
        palm_w = (Rw @ palm_r).normalized(); thumb_w = (Rw @ thumb_r).normalized()
        t = P.wp("DEF-hand.L") + (P.wp("DEF-f_middle.01.L") - P.wp("DEF-hand.L")) * 0.8 + palm_w * 0.02 * P.s
        views = (("front", hy_w + 0.25 * thumb_w + 0.2 * palm_w), ("side", thumb_w + 0.15 * palm_w + 0.1 * hy_w),
                 ("top", palm_w + 0.35 * thumb_w + 0.25 * hy_w))
        for vn, frm in views:
            cells.append(sh.shot(tmp / f"{file_label}_hand_{pose.replace(' ', '_')}_{vn}.png", t, frm, 0.36, 85,
                                 f"{file_label}: {pose}, {vn}"))
    bpy.data.objects.remove(bow)
    return cells, nums


def hands_cells_lr(file_label, NAME, tmp, AL, size=360, samples=16):
    """close-ups of BOTH hands: fist and bow grip from the front (knuckles), the thumb side and the top (where the
    thumb crosses the fingers); one row per hand and pose. Returns png paths (rows of 3) and the measured numbers."""
    rig = bpy.data.objects[f"{NAME}_rig"]
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    P = AL.Poser(rig, bpy.data.objects.get(f"{NAME}_head"))
    sh = Shooter(size, samples)
    sh.sc.render.resolution_x = sh.sc.render.resolution_y = size
    B = rig.data.bones
    cells, nums = [], {}
    for side in ("L", "R"):
        palm_r = B[f"ORG-f_middle.01.{side}"].matrix_local.col[2].xyz.normalized()
        thumb_r = (B[f"ORG-f_index.01.{side}"].head_local - B[f"ORG-f_pinky.01.{side}"].head_local).normalized()
        for pose, fv in (("fist", FIST), ("bow grip", GRIP)):
            P.begin(); P.fingers(side, fv[0], thumb=fv[1]); P.apply_face(); bpy.context.view_layer.update()
            nums[f"{side} {pose}"] = hand_metrics(P, NAME, side)
            pb = rig.pose.bones[f"DEF-hand.{side}"]
            Rw = (rig.matrix_world @ pb.matrix).to_3x3().normalized() @ pb.bone.matrix_local.to_3x3().normalized().inverted()
            hy_w = (P.wp(f"DEF-f_middle.01.{side}") - P.wp(f"DEF-hand.{side}")).normalized()
            palm_w = (Rw @ palm_r).normalized(); thumb_w = (Rw @ thumb_r).normalized()
            t = P.wp(f"DEF-hand.{side}") + (P.wp(f"DEF-f_middle.01.{side}") - P.wp(f"DEF-hand.{side}")) * 0.8 + palm_w * 0.02 * P.s
            views = (("front", hy_w + 0.25 * thumb_w + 0.2 * palm_w), ("thumb side", thumb_w + 0.15 * palm_w + 0.1 * hy_w),
                     ("top", palm_w + 0.35 * thumb_w + 0.25 * hy_w))
            for vn, frm in views:
                cells.append(sh.shot(tmp / f"{file_label}_hand{side}_{pose.replace(' ', '_')}_{vn.replace(' ', '_')}.png", t, frm, 0.30, 85,
                                     f"{side} {pose}, {vn}"))
    return cells, nums


def wrist_cells(file_label, NAME, tmp, AL, size=360, samples=24):
    """close-ups of both wrists, where the forearm meets the new hand: rest pose and a fist bent at the wrist, from the
    back of the hand, the thumb side, the palm side and the little-finger side"""
    rig = bpy.data.objects[f"{NAME}_rig"]
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    P = AL.Poser(rig, bpy.data.objects.get(f"{NAME}_head"))
    sh = Shooter(size, samples)
    sh.sc.render.resolution_x = sh.sc.render.resolution_y = size
    B = rig.data.bones
    cells = []
    for side in ("L", "R"):
        palm_r = B[f"ORG-f_middle.01.{side}"].matrix_local.col[2].xyz.normalized()
        thumb_r = (B[f"ORG-f_index.01.{side}"].head_local - B[f"ORG-f_pinky.01.{side}"].head_local).normalized()
        for pose in ("rest", "fist"):
            P.begin()
            if pose == "fist":
                P.fingers(side, FIST[0], thumb=FIST[1])
            P.apply_face(); bpy.context.view_layer.update()
            pb = rig.pose.bones[f"DEF-hand.{side}"]
            Rw = (rig.matrix_world @ pb.matrix).to_3x3().normalized() @ pb.bone.matrix_local.to_3x3().normalized().inverted()
            palm_w = (Rw @ palm_r).normalized(); thumb_w = (Rw @ thumb_r).normalized()
            ax = (P.wp(f"DEF-hand.{side}") - P.wp(f"DEF-forearm.{side}")).normalized()
            t = P.wp(f"DEF-hand.{side}") + ax * 0.012 * P.s
            views = (("back", -palm_w + 0.3 * ax), ("thumb side", thumb_w + 0.3 * ax), ("palm", palm_w + 0.3 * ax),
                     ("pinky side", -thumb_w + 0.3 * ax))
            for vn, frm in views:
                cells.append(sh.shot(tmp / f"{file_label}_wrist{side}_{pose}_{vn.replace(' ', '_')}.png", t, frm, 0.36, 85,
                                     f"{side} wrist {pose}, {vn}"))
    return cells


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
    # fist (the clips' own fist: 90 degrees per finger joint, 50 per thumb joint)
    P.begin(); P.fingers("L", FIST[0], thumb=FIST[1]); P.apply_face(); bpy.context.view_layer.update()
    nums.update(hand_metrics(P, NAME, "L"))
    t = P.wp("DEF-hand.L", tail=True)
    cells.append(sh.shot(tmp / f"{file_label}_fist.png", t, (1, -0.55, 0.15), 0.42, 85, f"{file_label}: fist"))
    cells.append(sh.shot(tmp / f"{file_label}_fist_front.png", t, (0.15, -1, -0.1), 0.42, 85, f"{file_label}: fist, front"))
    # bow grip
    P.begin(); P.fingers("L", GRIP[0], thumb=GRIP[1]); P.apply_face(); bow.hide_render = False; bpy.context.view_layer.update()
    nums.update({f"grip_{k}": v for k, v in hand_metrics(P, NAME, "L").items()})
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
            sh.shot(d / f"{i:04d}.png", tgt, frm, dist, lens, f"{FNAME}_master  {clip}  f{f}")
            i += 1
    bpy.data.objects.remove(bow)
    path = common.no_overwrite(out / "checks" / f"{FNAME}_master_bow_rage.mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(d / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", str(path)], check=False)
    return path, i


def closeups(name, NAME, master, out, tmp, AL):
    """both hands (fist, bow grip) and both wrists of the open master, as two sheets in OUT/checks"""
    cdir = tmp / "cells_close"; shutil.rmtree(cdir, ignore_errors=True); cdir.mkdir(parents=True)
    res = {}
    which = OVR.get("closeups", ["hands", "wrists"])                  # per hero: what the fix was about
    if "hands" in which:
        h_cells, h_nums = hands_cells_lr("master", NAME, cdir, AL)
        hs = common.no_overwrite(out / "checks" / f"{name}_master_hands_LR.jpg"); hs.parent.mkdir(parents=True, exist_ok=True)
        common.contact_sheet(h_cells, hs, cols=3)
        res["hands_LR_sheet"] = str(hs); res["hands_LR"] = h_nums
        common.load(master)
    if "wrists" in which:
        w_cells = wrist_cells("master", NAME, cdir, AL, size=320, samples=16)
        ws = common.no_overwrite(out / "checks" / f"{name}_master_wrists.jpg"); ws.parent.mkdir(parents=True, exist_ok=True)
        common.contact_sheet(w_cells, ws, cols=4)
        res["wrists_sheet"] = str(ws)
    return dict(closeups=res)


def glb_check(name, glb, out, tmp, size=420, samples=16):
    """re-import the exported .glb into an empty scene (what a game engine gets: no curves, only meshes) and render
    the head from the front, the side, the back and three-quarter above, plus the whole figure; reports the imported
    meshes (vertex and triangle counts, skinned or not, material alpha mode)"""
    common.load(glb)
    for o in list(bpy.data.objects):
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    info = {}
    for o in meshes:
        o.data.calc_loop_triangles()
        info[o.name] = dict(verts=len(o.data.vertices), tris=len(o.data.loop_triangles),
                            skinned=any(m.type == "ARMATURE" for m in o.modifiers), groups=len(o.vertex_groups),
                            materials=[m.name for m in o.data.materials if m])
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if arm and arm.animation_data:
        arm.animation_data.action = None
    for o in bpy.data.objects:                                      # morph targets at rest
        if o.type == "MESH" and o.data.shape_keys:
            if o.data.shape_keys.animation_data:
                o.data.shape_keys.animation_data.action = None
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 0.0
    bpy.context.scene.frame_set(1)
    lo, hi = common.bbox(meshes)
    Hh = hi.z - lo.z
    sh = Shooter(size, samples); sh.sc.render.resolution_x = sh.sc.render.resolution_y = size
    head_c = None
    if arm is not None:
        hb = next((b for b in arm.data.bones if b.name.startswith("DEF-spine.006") or b.name == "head"), None)
        if hb is not None:
            head_c = arm.matrix_world @ ((hb.head_local + hb.tail_local) / 2)
    if head_c is None:
        head_c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - 0.11 * Hh))
    head_c = head_c + Vector((0, 0.01, 0.0))
    cdir = tmp / "cells_glb"; shutil.rmtree(cdir, ignore_errors=True); cdir.mkdir(parents=True)
    cells = []
    for vn, frm in (("front", (0.0, -1, 0.05)), ("side", (1, 0.0, 0.05)), ("back", (0.25, 1, 0.1)), ("above, 3/4 back", (-0.7, 0.7, 0.8))):
        cells.append(sh.shot(cdir / f"glb_head_{vn.split(',')[0].replace('/', '')}.png", head_c, frm, 0.75 * Hh / 1.9, 85, f"glb re-import: head, {vn}"))
    for vn, frm in (("figure, back", (0.3, 1, 0.15)), ("figure, 3/4", (0.8, -1, 0.15))):
        cells.append(sh.shot(cdir / f"glb_{vn.split(',')[1].strip().replace('/', '')}.png", Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.5 * Hh)),
                             frm, 3.3 * Hh / 1.9, 50, f"glb re-import: {vn}"))
    kind = "glb_hair" if any(n_.endswith("_hair_cards") for n_ in info) else "glb_reimport"   # arjuna_bare: the hair check
    p_ = common.no_overwrite(out / "checks" / f"{name}_master_{kind}.jpg"); p_.parent.mkdir(parents=True, exist_ok=True)
    common.contact_sheet(cells, p_, cols=3)
    return dict(glb_reimport_sheet=str(p_), glb_checked=str(glb), glb_meshes=info)


def mesh_numbers(NAME):
    out = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(NAME + "_") and not o.name.startswith("WGT"):
            out[o.name] = dict(common.stats(o), shape_keys=len(o.data.shape_keys.key_blocks) - 1 if o.data.shape_keys else 0)
    rig = bpy.data.objects[f"{NAME}_rig"]
    out["rig"] = dict(bones=len(rig.data.bones), deform=sum(b.use_deform for b in rig.data.bones),
                      emotion_props=sorted(k for k in rig.keys() if k.startswith("emotion_")))
    return out


def export_meshes(NAME, rig):
    """body and head first, then every other mesh the rig carries (Shalya's beard, moustache and turban, a hair cap);
    widgets and hidden helpers are left out"""
    out = [bpy.data.objects[n] for n in (f"{NAME}_body", f"{NAME}_head") if n in bpy.data.objects]
    out += sorted((o for o in bpy.data.objects if o.type == "MESH" and o not in out and o.parent == rig
                   and not o.name.startswith("WGT-") and (not o.hide_render or o.name.endswith("_hair_cards"))),
                  key=lambda o: o.name)
    return out


# ==== main ====================================================================================================================
def main():
    a = common.argv()
    opts = {"--before": None, "--out": None, "--stage": "all", "--geo": None, "--master": None, "--tag": None, "--glb": None}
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
    global FNAME, OVR
    src, name = pathlib.Path(pos[0]).resolve(), pos[1].lower()
    FNAME = name
    ovr_path = HERE / f"hero_master_{name}.json"                         # optional per-hero overrides (see the docstring)
    OVR = json.loads(ovr_path.read_text()) if ovr_path.exists() else {}
    NAME = (opts["--tag"] or OVR.get("tag") or name).upper()              # object prefix (ARJUNA for arjuna_bare)
    out = pathlib.Path(opts["--out"]) if opts["--out"] else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/prod/master") / name; tmp.mkdir(parents=True, exist_ok=True)
    cast = REPO / "studio" / "cast" / name
    if not highs and OVR.get("high"):
        highs = [p_ if p_.startswith("/") else str(REPO / p_) for p_ in OVR["high"]]
    if not highs:
        highs = [cast / "model" / "trellis_out" / f"{name}_front_v3_1536_s2.glb", cast / "model" / "trellis_out" / f"{name}_web_front_1536.glb"]
    vers = sorted((cast / "model" / "rig").glob(f"{name}_hero_v*.blend"),
                  key=lambda p: int("".join(ch for ch in p.stem.rsplit("_v", 1)[-1] if ch.isdigit()) or 0))
    before = pathlib.Path(opts["--before"]) if opts["--before"] else (vers[-1] if vers else src)
    stage = opts["--stage"]
    import anim_library as AL
    R = dict(input=str(src), name=name, tag=NAME, before=str(before))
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
        dh = OVR.get("dhoti", "auto")
        dh_why = dict(override=dh)
        if dh == "auto":
            dh, dh_why = dhoti_present(body, rig, R["dhoti_stretch_before"])
        log(f"dhoti step: {'yes' if dh else 'skipped'} {dh_why}")
        if dh:
            dhoti_fix(body, rig, R); R["dhoti"]["detected"] = dh_why
        else:
            R["dhoti"] = dict(skipped="no cloth bridges the legs", detected=dh_why)
        hm = build_hands(body, rig, fit, hand_tpl, NAME, out / "textures", R)
        if OVR.get("wrist_blend", False):
            wrist_blend(body, rig, fit, hm, R)
        bc = None
        if OVR.get("skin_match", True):
            bc = skin_match(body, rig, fit, hm, R, tmp, AL)
        if OVR.get("wrist_match", False):
            bc = wrist_match(body, rig, fit, hm, R)
        if bc is not None:
            bc.filepath_raw = next(t_ for t_ in R["textures"] if "_hands_BC" in t_); bc.file_format = "PNG"
            bc.save(); bc.pack()
        hair_cards(rig, NAME, out / "textures", R)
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
        sys.argv = ["anim_library.py", str(geo), name.upper(), "--out", str(anim_out)]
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
        meshes = export_meshes(NAME, rig)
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
    # ---- glb: export the glb of an existing --master again (e.g. after a change to the mesh list) ---------------------------
    if stage == "glb":
        common.load(master)
        rig = bpy.data.objects[f"{NAME}_rig"]
        glb = gltf_export(out / f"{name}_master.glb", rig, export_meshes(NAME, rig))
        log(f"glb {glb} {glb.stat().st_size / 1e6:.1f} MB, meshes {[o.name for o in export_meshes(NAME, rig)]}")
        return
    # ---- closeups: both hands and both wrists of --master into OUT/checks (also run by the checks stage) ---------------------
    if stage == "closeups":
        common.load(master)
        R.update(closeups(name, NAME, master, out, tmp, AL))
        log("closeups", R.get("closeups"))
        return
    # ---- glbcheck: re-import a master .glb (--glb, else OUT/<name>_master.glb) and render it ----------------------------
    if stage == "glbcheck":
        g_ = pathlib.Path(opts["--glb"]) if opts.get("--glb") else out / f"{name}_master.glb"
        log("glb check", glb_check(name, g_, out, tmp))
        return
    # ---- hands: quick close-up sheet of a geo or master file, into scratch (for tuning) --------------------------------------
    if stage == "hands":
        f_ = pathlib.Path(opts["--master"]) if opts["--master"] else geo
        common.load(f_)
        cdir = tmp / "cells_hands"; cdir.mkdir(exist_ok=True)
        h_cells, h_nums = hands_cells(f_.stem, NAME, cdir, AL)
        common.contact_sheet(h_cells, tmp / f"{f_.stem}_hands.jpg", cols=3)
        log("hands", h_nums, tmp / f"{f_.stem}_hands.jpg")
        return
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
        h_cells, h_nums = hands_cells("master", NAME, cdir, AL)
        hs = common.no_overwrite(out / "checks" / f"{name}_master_hands.jpg")
        common.contact_sheet(h_cells, hs, cols=3)
        R["checks"].update(hands_sheet=str(hs), hands=h_nums)
        common.load(master)
        R["checks"].update(closeups(name, NAME, master, out, tmp, AL)["closeups"])
        if R.get("glb") and isinstance(R.get("hair_cards"), dict) and "skipped" not in R["hair_cards"]:
            R["checks"].update(glb_check(name, pathlib.Path(R["glb"]), out, tmp))
        common.load(master)
        reel = {c["name"]: (c["reel"][0], c["frames"][1]) for c in R["anim"]["clip_list"]}
        H = float(bpy.data.objects[f"{NAME}_rig"].data.bones["DEF-spine.006"].tail_local.z)
        mp, nfr = mp4(NAME, out, tmp, AL, reel, s=H / 1.9)
        R["checks"].update(mp4=str(mp), mp4_frames=nfr)
        R["checks_seconds"] = round(time.time() - tc, 1)
        # qa.py on the master (its own process)
        pin = ["taskset", "-c", "0,1"] if shutil.which("taskset") else []         # qa.py renders on every core otherwise
        qa = subprocess.run(pin + ["nice", "-n", "10", sys.executable, "-I", str(HERE / "qa.py"), str(master), f"{name}_master", "--out", str(out),
                             "--tag", NAME, "--views", "4", "--size", "280"], capture_output=True, text=True)
        R["qa"] = dict(exit=qa.returncode, tail=qa.stdout.strip().splitlines()[-12:])
        rep_path.write_text(json.dumps(R, indent=1, default=str))
    if stage == "all" or stage == "checks":
        R["seconds_total"] = round(time.time() - T0, 1)
        R = json.loads(json.dumps(R, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)))   # numpy values
        common.report(common.no_overwrite(out / f"{name}_master.json"), R)


if __name__ == "__main__":
    main()
