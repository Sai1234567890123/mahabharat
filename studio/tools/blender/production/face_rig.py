"""Stage 4 of the production pipeline: a production face rig for a hero (cloud Blender 5.3, CPU only, free).

What it does, on the face mesh (<NAME>_head if the character has a separate head, else <NAME>_body):
  1. finds the face landmarks on its own: it ray-casts the face from the front into a depth map and an albedo map
     (the base colour texture seen from the front), then takes the nose tip from the depth map (the point that stands
     out most from its surroundings), the eyes from the painted eye whites, the brows from the dark paint above them,
     the mouth from the existing lip cut (or the dark lip seam in the paint), and the chin from the centre-line
     profile. A JSON file can override any of them (--landmarks); the found values are written next to the output so
     they can be corrected by hand and fed back;
  2. opens the mouth (cuts the lips if no older face rig did it), gives the lips an inner wall, and builds a mouth bag,
     upper and lower teeth and a tongue behind them, all inside the face mesh (one object, skinned to the same bones);
  3. builds eyelids that close over the painted eyes: thin shells that lie on the painted upper and lower lids at
     rest, carrying the same texture, and slide over the eye when the character blinks or squints, so the painted eye
     is covered instead of being smeared;
  4. adds the ARKit 52 blendshapes (jawOpen, eyeBlinkLeft, mouthSmileLeft, browInnerUp, ... tongueOut) built from
     smooth falloff fields around the landmarks. The painted eyes cannot turn, so the eyeLook* keys move the lids and
     the skin around the eye only (an approximation);
  5. rebuilds the older key names that anim_lib.py uses (jaw_open, mouth_wide, mouth_round, mouth_press, smile_L/R,
     frown, blink_L/R, brow_up, brow_angry, brow_sad) as plain keys mixed from the ARKit keys, replacing the weaker
     keys of the older face_rig.py (same names, so older scripts keep working);
  6. adds an emotion layer: one driven key emo_<name> per emotion (neutral, joy, anger, rage, grief, fear, surprise,
     disgust, contempt, resolve, pain, serenity, love, shame), driven by the custom property emotion_<name> (0 to 1)
     on the rig, so animators dial emotions from the rig while the ARKit and viseme keys stay free for lip sync;
     a small sidebar panel (View3D > Face) shows the sliders when the file's scripts are trusted;
  7. writes emotions.json (emotion -> ARKit key weights) and visemes.json (Rhubarb A-H, X -> ARKit key weights; every
     viseme lists the same keys, with zeros, so anim_lib's mixer never leaves a key hanging);
  8. QA: renders a face close-up contact sheet with every emotion, every viseme and a few single keys.

The older FACE_mouth_cavity / FACE_teeth_upper objects of face_rig.py are replaced by the new inner mouth. The input
file is never changed.

Usage:
  python3 -I face_rig.py IN.blend NAME [--landmarks lm.json] [--out DIR] [--tag PREFIX] [--no-render] [--landmarks-only]
  python3 -I face_rig.py - NAME --render-only OUT/<name>_face.blend [--tag PREFIX]      # only redo the QA sheet

  IN.blend   an existing hero (studio/cast/<hero>/model/rig/*_hero_v*.blend) or a stage 3 <name>_rigged.blend
  NAME       asset id, lower case (karna); objects are looked up as <NAME>_head, <NAME>_body, <NAME>_rig
  --tag      object prefix when it differs from NAME (arjuna_bare's objects are ARJUNA_*)
  --stem     output file stem when it should differ from NAME (karna_rigged -> karna_rigged_face.blend)
  --landmarks  JSON with any of the keys of <name>_face_landmarks.json (cx, nose, eye_L/R {x, z, hw, hh},
             brow_L/R {z, inner, outer}, mouth {z, hw, y}, chin {y, z, bottom}, jaw_pivot, jaw_deg); nested values
             are merged, so {"eye_L": {"hw": 0.012}} changes only that number
Outputs (default DIR /mnt/project-files/production_assets/<name>/, never overwritten, _v2 ... added instead):
  <name>_face.blend, <name>_face.visemes.json (next to the blend, as anim_lib expects), emotions.json, visemes.json,
  <name>_face_landmarks.json, <name>_face.json (report), checks/<name>_face_sheet.jpg, checks/<name>_face_landmarks.png
"""
import json, math, os, pathlib, sys, time

import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

ARKIT = [
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeSquintLeft", "eyeWideLeft",
    "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight", "eyeSquintRight",
    "eyeWideRight", "jawForward", "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel", "mouthPucker",
    "mouthLeft", "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut"]

# hand-measured fixes where the automatic landmarks miss (keyed by the input file stem). Krishna's painted eye whites
# are no brighter than his blue skin, so his eye size is taken from the front albedo map by hand; Shalya shares the head.
_KRISHNA_EYES = dict(eye_L=dict(x=0.0343, z=1.525, hw=0.0128, hh=0.0045), eye_R=dict(x=-0.0297, z=1.525, hw=0.0128, hh=0.0045))
# Arjuna's bare-headed variant is Arjuna's head cut just above the eyes (the hair cap covers the rest): the cut hides
# the top of the painted eyes from the detector, so it takes the landmarks measured on the full Arjuna head.
_ARJUNA_EYES = dict(eye_L=dict(x=0.0317, z=1.6042, hw=0.0133, hh=0.0059), eye_R=dict(x=-0.0305, z=1.6048, hw=0.0133, hh=0.0059),
                    brow_L=dict(z=1.6204, inner=0.0075, outer=0.0547), brow_R=dict(z=1.6208, inner=0.0097, outer=0.0549))
PRESETS = {"krishna_hero_v3": _KRISHNA_EYES, "shalya_hero_v1": _KRISHNA_EYES, "arjuna_bare_hero_v1": _ARJUNA_EYES}

# older names (anim_lib.py, face_test_render.py) as mixes of ARKit keys
ALIASES = {
    "jaw_open": {"jawOpen": 1.0},
    "mouth_wide": {"mouthStretchLeft": 0.7, "mouthStretchRight": 0.7, "mouthSmileLeft": 0.2, "mouthSmileRight": 0.2},
    "mouth_round": {"mouthFunnel": 0.6, "mouthPucker": 0.6},
    "mouth_press": {"mouthPressLeft": 1.0, "mouthPressRight": 1.0, "mouthRollLower": 0.3, "mouthRollUpper": 0.2},
    "smile_L": {"mouthSmileLeft": 1.0, "cheekSquintLeft": 0.4},
    "smile_R": {"mouthSmileRight": 1.0, "cheekSquintRight": 0.4},
    "frown": {"mouthFrownLeft": 1.0, "mouthFrownRight": 1.0},
    "blink_L": {"eyeBlinkLeft": 1.0},
    "blink_R": {"eyeBlinkRight": 1.0},
    "brow_up": {"browInnerUp": 1.0, "browOuterUpLeft": 1.0, "browOuterUpRight": 1.0},
    "brow_angry": {"browDownLeft": 1.0, "browDownRight": 1.0, "noseSneerLeft": 0.2, "noseSneerRight": 0.2},
    "brow_sad": {"browInnerUp": 1.0, "browOuterUpLeft": -0.3, "browOuterUpRight": -0.3},
}


def both(d):
    """{'mouthSmile': 0.5} -> Left and Right; names that already end in Left/Right or have no sides are kept"""
    out = {}
    for k, v in d.items():
        if k in ARKIT:
            out[k] = out.get(k, 0) + v
        else:
            for s in ("Left", "Right"):
                out[k + s] = out.get(k + s, 0) + v
    return out


EMOTIONS = {
    "neutral": {},
    "joy": both({"mouthSmile": 1.0, "cheekSquint": 0.7, "eyeSquint": 0.3, "mouthUpperUp": 0.15, "jawOpen": 0.1,
                 "browInnerUp": 0.1, "mouthDimple": 0.2}),
    "anger": both({"browDown": 0.9, "noseSneer": 0.35, "eyeSquint": 0.35, "mouthPress": 0.5, "mouthFrown": 0.35,
                   "jawForward": 0.15, "mouthRollLower": 0.15}),
    "rage": both({"browDown": 1.0, "noseSneer": 0.8, "eyeWide": 0.35, "jawOpen": 0.4, "mouthUpperUp": 0.7,
                  "mouthLowerDown": 0.55, "mouthStretch": 0.5, "cheekSquint": 0.35, "jawForward": 0.2}),
    "grief": both({"browInnerUp": 1.0, "browOuterUp": -0.25, "mouthFrown": 0.85, "mouthShrugLower": 0.45,
                   "mouthStretch": 0.35, "eyeSquint": 0.35, "eyeLookDown": 0.35, "mouthLowerDown": 0.15,
                   "jawOpen": 0.08, "eyeBlink": 0.15}),
    "fear": both({"browInnerUp": 0.9, "browOuterUp": 0.55, "eyeWide": 0.9, "mouthStretch": 0.65, "jawOpen": 0.2,
                  "mouthLowerDown": 0.25, "mouthFrown": 0.2}),
    "surprise": both({"browInnerUp": 0.85, "browOuterUp": 0.95, "eyeWide": 1.0, "jawOpen": 0.5, "mouthFunnel": 0.25}),
    "disgust": dict(both({"noseSneer": 0.9, "browDown": 0.45, "mouthFrown": 0.3, "cheekSquint": 0.45,
                          "mouthShrugLower": 0.35, "eyeSquint": 0.3}), mouthUpperUpLeft=0.65, mouthUpperUpRight=0.3),
    "contempt": {"mouthSmileLeft": 0.75, "mouthDimpleLeft": 0.55, "cheekSquintLeft": 0.25, "browDownRight": 0.25,
                 "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2, "mouthPressRight": 0.25, "browOuterUpLeft": 0.2},
    "resolve": both({"browDown": 0.45, "mouthPress": 0.6, "mouthRollLower": 0.2, "eyeSquint": 0.35,
                     "jawForward": 0.1, "noseSneer": 0.1}),
    "pain": both({"browDown": 0.6, "browInnerUp": 0.6, "eyeSquint": 0.85, "eyeBlink": 0.4, "noseSneer": 0.55,
                  "mouthStretch": 0.7, "mouthUpperUp": 0.4, "jawOpen": 0.15, "cheekSquint": 0.6}),
    "serenity": both({"mouthSmile": 0.28, "eyeBlink": 0.35, "browInnerUp": 0.1, "eyeLookDown": 0.2}),
    "love": both({"mouthSmile": 0.5, "cheekSquint": 0.3, "eyeSquint": 0.2, "browInnerUp": 0.35, "eyeBlink": 0.15,
                  "mouthDimple": 0.15}),
    "shame": both({"eyeLookDown": 0.8, "eyeBlink": 0.3, "browInnerUp": 0.55, "mouthPress": 0.4, "mouthFrown": 0.3,
                   "mouthRollLower": 0.3}),
}

VISEMES = {   # Rhubarb Lip Sync mouth shapes
    "X": {},                                                                                     # rest
    "A": both({"mouthPress": 0.55, "mouthRollLower": 0.3, "mouthRollUpper": 0.25}),             # M, B, P
    "B": both({"jawOpen": 0.12, "mouthStretch": 0.3, "mouthLowerDown": 0.3, "mouthUpperUp": 0.15}),  # K, S, T, EE
    "C": both({"jawOpen": 0.35, "mouthStretch": 0.3, "mouthLowerDown": 0.35}),                   # EH, AE
    "D": both({"jawOpen": 0.75, "mouthLowerDown": 0.25, "mouthStretch": 0.1}),                   # AA
    "E": both({"jawOpen": 0.4, "mouthFunnel": 0.55, "mouthPucker": 0.15}),                       # AO, ER
    "F": both({"jawOpen": 0.12, "mouthPucker": 0.9, "mouthFunnel": 0.4}),                        # UW, OW, W
    "G": both({"mouthRollLower": 0.7, "mouthUpperUp": 0.35, "jawOpen": 0.05}),                   # F, V
    "H": both({"jawOpen": 0.35, "mouthLowerDown": 0.2, "tongueOut": 0.2}),                       # L
}
_vk = sorted({k for v in VISEMES.values() for k in v})
VISEMES = {s: {k: round(v.get(k, 0.0), 3) for k in _vk} for s, v in VISEMES.items()}


# ------------------------------------------------------------------------------------------------------------------
def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def blob(p, cx, cz, rx, rz):
    """smooth bump in the front (x, z) plane: 1 at (cx, cz), 0 outside the ellipse with radii rx, rz"""
    d = np.sqrt(((p[:, 0] - cx) / rx) ** 2 + ((p[:, 2] - cz) / rz) ** 2)
    return smooth(1 - d)


def hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    s = np.where(mx > 1e-6, (mx - mn) / (mx + 1e-6), 0)
    return s, mx


def components(mask):
    """4-connected components of a 2D bool array, largest first, as lists of (row, col) arrays"""
    lab = np.zeros(mask.shape, np.int32); comps = []
    H, W = mask.shape
    for r0, c0 in zip(*np.nonzero(mask)):
        if lab[r0, c0]:
            continue
        n = len(comps) + 1; stack = [(r0, c0)]; lab[r0, c0] = n; pts = []
        while stack:
            r, c = stack.pop(); pts.append((r, c))
            for rr, cc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= rr < H and 0 <= cc < W and mask[rr, cc] and not lab[rr, cc]:
                    lab[rr, cc] = n; stack.append((rr, cc))
        comps.append(np.array(pts))
    comps.sort(key=len, reverse=True)
    return comps


def box_blur(a, r):
    """mean over a (2r+1) square, edges clamped"""
    p = np.pad(a, r + 1, mode="edge").cumsum(0).cumsum(1)
    k = 2 * r + 1
    H, W = a.shape
    s = p[k:k + H, k:k + W] - p[:H, k:k + W] - p[k:k + H, :W] + p[:H, :W]
    return s / (k * k)


def base_colour_image(mat):
    """the image that feeds Base Color (followed upstream through colour sockets only)"""
    if not mat or not mat.use_nodes:
        return None
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return None
    todo, seen = [bsdf.inputs["Base Color"]], set()
    while todo:
        sock = todo.pop(0)
        for l in sock.links:
            n = l.from_node
            if n.name in seen:
                continue
            seen.add(n.name)
            if n.type == "TEX_IMAGE" and n.image:
                return n.image
            todo += [i for i in n.inputs if i.is_linked and i.name in ("Color", "A", "B", "Color1", "Color2", "Image")]
    imgs = [n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    return imgs[0] if imgs else None


def image_array(img, max_size=2048):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[..., :3]
    f = max(1, int(math.ceil(max(w, h) / max_size)))
    if f > 1:
        a = a[:h // f * f, :w // f * f].reshape(h // f, f, w // f, f, 3).mean((1, 3))
    return np.ascontiguousarray(a)


def save_png(rgb, path):
    """rgb: rows top to bottom, 0..1"""
    H, W = rgb.shape[:2]
    im = bpy.data.images.new("dbg", W, H)
    px = np.ones((H, W, 4), np.float32); px[..., :3] = np.clip(rgb[::-1], 0, 1)
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = str(path); im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


# ------------------------------------------------------------------------------------------------------------------
class Caster:
    """ray-casts the face mesh from the front (-Y looking +Y); returns hit points, normals, UVs and albedo"""

    def __init__(self, obj, zmin, tex):
        me = obj.data
        me.calc_loop_triangles()
        nv = len(me.vertices)
        co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co)
        mw = np.array(obj.matrix_world)
        co = co.reshape(nv, 3) @ mw[:3, :3].T + mw[:3, 3]
        nt = len(me.loop_triangles)
        tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tv); tv = tv.reshape(nt, 3)
        tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(nt, 3)
        keep = co[tv].max(1)[:, 2] > zmin
        self.tv, self.tl = tv[keep], tl[keep]
        self.co = co
        uv = np.zeros(len(me.loops) * 2, np.float32)
        if me.uv_layers.active:
            me.uv_layers.active.data.foreach_get("uv", uv)
        self.uv = uv.reshape(-1, 2)
        self.tex = tex
        self.bvh = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(t) for t in self.tv], all_triangles=True)

    def cast(self, xs, zs, y0=-5.0):
        """xs, zs: flat arrays. returns hit mask, points (n,3), normals (n,3), uvs (n,2), colours (n,3)"""
        n = len(xs)
        P = np.full((n, 3), np.nan, np.float32); Nn = np.zeros((n, 3), np.float32); T = np.full(n, -1, np.int64)
        d = Vector((0, 1, 0)); rc = self.bvh.ray_cast
        for i in range(n):
            loc, nor, idx, _ = rc(Vector((xs[i], y0, zs[i])), d, 20.0)
            if loc is not None:
                P[i] = loc; Nn[i] = nor; T[i] = idx
        hit = T >= 0
        self.last_T = T
        uv = np.zeros((n, 2), np.float32); col = np.zeros((n, 3), np.float32)
        if hit.any():
            ti = T[hit]; a, b, c = (self.co[self.tv[ti, k]] for k in range(3))
            p = P[hit]
            v0, v1, v2 = b - a, c - a, p - a
            d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1)
            d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
            den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
            wv = (d11 * d20 - d01 * d21) / den; ww = (d00 * d21 - d01 * d20) / den; wu = 1 - wv - ww
            u = (self.uv[self.tl[ti, 0]] * wu[:, None] + self.uv[self.tl[ti, 1]] * wv[:, None]
                 + self.uv[self.tl[ti, 2]] * ww[:, None])
            uv[hit] = u
            if self.tex is not None:
                H, W = self.tex.shape[:2]
                px = np.clip((u[:, 0] % 1.0 * W).astype(int), 0, W - 1)
                py = np.clip((u[:, 1] % 1.0 * H).astype(int), 0, H - 1)
                col[hit] = self.tex[py, px]
        return hit, P, Nn, uv, col

    def tri_uv(self, ti, pts):
        """UVs of points by the affine UV map of one triangle (barycentric, not clamped)"""
        a, b, c = (self.co[self.tv[ti, k]] for k in range(3))
        v0, v1 = b - a, c - a
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
        den = max(d00 * d11 - d01 * d01, 1e-20)
        out = []
        for p in np.atleast_2d(pts):
            v2 = p - a; d20, d21 = v2 @ v0, v2 @ v1
            wv = (d11 * d20 - d01 * d21) / den; ww = (d00 * d21 - d01 * d20) / den
            out.append(self.uv[self.tl[ti, 0]] * (1 - wv - ww) + self.uv[self.tl[ti, 1]] * wv + self.uv[self.tl[ti, 2]] * ww)
        return np.array(out)

    def grid(self, x0, x1, z0, z1, step):
        xs = np.arange(x0, x1, step); zs = np.arange(z1, z0, -step)          # rows top to bottom
        X, Z = np.meshgrid(xs, zs)
        hit, P, N, uv, col = self.cast(X.ravel(), Z.ravel())
        sh = X.shape
        D = np.where(hit, P[:, 1], np.nan).reshape(sh)
        return dict(xs=xs, zs=zs, D=D, hit=hit.reshape(sh), col=col.reshape(sh + (3,)), N=N.reshape(sh + (3,)))


# ------------------------------------------------------------------------------------------------------------------
def find_objects(tag):
    rig = bpy.data.objects.get(f"{tag}_rig")
    face = bpy.data.objects.get(f"{tag}_head") or bpy.data.objects.get(f"{tag}_body")
    if face is None:
        meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(tag)]
        if not meshes:
            raise SystemExit(f"no {tag}_head or {tag}_body in the file")
        face = max(meshes, key=lambda o: len(o.data.vertices))
    return face, rig


def head_zone(face, rig):
    """z range of the head, from the rig's head bone if there is one, else the top 14 % of the mesh"""
    co = np.array([face.matrix_world @ v.co for v in face.data.vertices])
    if rig and "DEF-spine.006" in rig.data.bones:
        b = rig.data.bones["DEF-spine.006"]
        h = rig.matrix_world @ b.head_local; t = rig.matrix_world @ b.tail_local
        return h.z - 0.07, max(t.z, co[:, 2].max()), h.x
    top, lo = co[:, 2].max(), co[:, 2].min()
    if top - lo < 0.6:                                  # a bare head
        return lo, top, float(np.median(co[:, 0]))
    return top - 0.14 * (top - lo), top, float(np.median(co[co[:, 2] > top - 0.1 * (top - lo), 0]))


def mouth_cut(face, cx, nose):
    """boundary edges of an existing lip cut below the nose: (verts xyz array, edge index list) or None"""
    me = face.data
    bm = bmesh.new(); bm.from_mesh(me)
    mw = face.matrix_world
    pts, idx = [], []
    for e in bm.edges:
        if not e.is_boundary:
            continue
        a, b = mw @ e.verts[0].co, mw @ e.verts[1].co
        c = (a + b) / 2
        if abs(c.x - cx) < 0.045 and nose[2] - 0.055 < c.z < nose[2] - 0.006 and c.y < nose[1] + 0.035:
            pts += [a, b]; idx.append(e.index)
    bm.free()
    if len(idx) < 6:
        return None
    P = np.array(pts)
    zmed = np.median(P[:, 2])
    keep = np.abs(P[:, 2] - zmed) < 0.006
    if keep.sum() < 8:
        return None
    return P[keep], idx


def detect(face, rig, tex, tag, dbg_png):
    z0, z1, bx = head_zone(face, rig)
    C = Caster(face, z0, tex)
    x0, x1 = bx - 0.11, bx + 0.11
    # coarse depth map of the whole head front: the nose tip stands out most from a ring 25 mm around it
    g = C.grid(x0, x1, z0, z1, 0.0015)
    D = g["D"]; xs, zs = g["xs"], g["zs"]
    valid = ~np.isnan(D)
    Df = np.where(valid, D, 0.0)
    r = int(0.025 / 0.0015)
    # sideways only (a chin is wide, a nose is not), and both sides must recede (the jaw edge recedes on one side)
    prom = np.zeros_like(Df); cnt = np.ones_like(Df) * 4
    for rr in (r, int(r * 0.6)):
        dl = np.roll(Df, rr, 1) - Df; drt = np.roll(Df, -rr, 1) - Df
        prom += np.minimum(np.clip(dl, 0, 0.04), np.clip(drt, 0, 0.04)) / 2
        cnt = np.minimum(cnt, np.roll(valid, rr, 1).astype(int) + np.roll(valid, -rr, 1).astype(int) + 2)
    X, Z = np.meshgrid(xs, zs)
    zh = z1 - z0
    # the nose sits above the jaw: above the head bone's root (z0 + 0.07) and in the lower part of the head
    zlo = z0 + 0.07 if rig else z0 + 0.15 * zh
    ok = (np.abs(X - bx) < 0.03) & (Z > zlo) & (Z < zlo + 0.4 * (z1 - zlo)) & valid & (cnt >= 4)
    prom_ok = np.where(ok, -Df + 0.5 * prom, -1)          # the most forward point, helped by standing out sideways
    i, j = np.unravel_index(np.argmax(prom_ok), prom.shape)
    nose = np.array([xs[j], D[i, j], zs[i]])
    # fine maps of the face around the nose
    fx0, fx1, fz0, fz1 = nose[0] - 0.075, nose[0] + 0.075, nose[2] - 0.11, nose[2] + 0.10
    step = 0.0004
    f = C.grid(fx0, fx1, fz0, fz1, step)
    D, col, xs, zs = f["D"], f["col"], f["xs"], f["zs"]
    X, Z = np.meshgrid(xs, zs)
    S, V = hsv(col)
    cx = nose[0]

    def px(x, z):
        return int(round((fz1 - z) / step)), int(round((x - fx0) / step))

    # skin reference: cheeks at nose height
    cheek = (np.abs(np.abs(X - cx) - 0.035) < 0.01) & (np.abs(Z - nose[2]) < 0.01) & f["hit"]
    skin_v, skin_s = float(np.median(V[cheek])), float(np.median(S[cheek]))
    if os.environ.get("FACE_DEBUG"):
        print("skin v s", skin_v, skin_s)
    eyes = {}
    Vloc = box_blur(np.where(f["hit"], V, skin_v), int(0.007 / step))
    for side, sg in (("L", 1), ("R", -1)):
        win = ((X - cx) * sg > 0.008) & ((X - cx) * sg < 0.06) & (Z > nose[2] + 0.012) & (Z < nose[2] + 0.07) & f["hit"]
        # painted eyes: an eye-sized dark shape (lashes, iris, kohl) with paint whiter than the skin inside it
        # eye whites: clearly brighter than their surroundings and not very saturated
        bright = win & (V > Vloc * 1.18) & (V > skin_v * 0.8) & (S < max(skin_s * 0.9, 0.3))
        best, best_sc, best_dark = None, 0.0, None
        # try several darkness levels: at a loose one an eye can merge with the brow or the hair
        cands = [(c, d_) for d_ in (win & (V < skin_v * f_) for f_ in (0.55, 0.45, 0.36, 0.28)) for c in components(d_)]
        for c, dk in cands:
            if len(c) < 30:
                continue
            r0, r1, c0, c1 = c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max()
            w_, h_ = (c1 - c0) * step, (r1 - r0) * step
            if not (0.008 < w_ < 0.045 and h_ < 0.022 and h_ < 0.9 * w_):
                if os.environ.get("FACE_DEBUG"):
                    print(f"  eye skip {side} n={len(c)} w={w_*1000:.1f} h={h_*1000:.1f}")
                continue
            ew = c1 - c0
            nb = bright[max(r0 - 3, 0):r1 + 4, max(c0 - ew, 0):c1 + ew + 1].sum()
            zc, xc = zs[c[:, 0]].mean(), xs[c[:, 1]].mean()
            prior = 1 / (1 + ((zc - nose[2] - 0.045) / 0.02) ** 2 + ((abs(xc - cx) - 0.032) / 0.02) ** 2)
            sc_ = (nb + 1) * prior
            if os.environ.get("FACE_DEBUG"):
                print(f"  eye cand {side} n={len(c)} w={w_*1000:.1f} h={h_*1000:.1f} bright={nb} prior={prior:.2f} z={zc:.3f} x={xc:.3f}")
            if sc_ > best_sc:
                best, best_sc, best_dark = c, sc_, dk
        if best is not None and best_sc > 20:
            c, dark = best, best_dark
            r0, r1, c0, c1 = c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max()
            pad = int(0.004 / step); ew = c1 - c0
            box_ = np.zeros_like(win); box_[max(r0 - pad, 0):r1 + pad + 1, max(c0 - ew, 0):c1 + ew + 1] = True
            parts_ = [c] + [d for d in components(dark & box_) if len(d) > 10 and d[:, 0].max() >= r0 - pad // 2
                            and d[:, 0].min() <= r1 + pad // 2]
            Ud = np.vstack(parts_)
            rows_ = np.zeros_like(win); rows_[max(Ud[:, 0].min() - 2, 0):Ud[:, 0].max() + 3, :] = True
            near_ = np.zeros_like(win)
            near_[max(Ud[:, 0].min() - 2, 0):Ud[:, 0].max() + 3, max(Ud[:, 1].min() - 3, 0):Ud[:, 1].max() + 4] = True
            br = [d for d in components(bright & box_ & rows_) if len(d) > 6 and near_[d[:, 0], d[:, 1]].any()]
            if os.environ.get("FACE_DEBUG"):
                for d in br:
                    print(f"  white {side} n={len(d)} x={xs[d[:, 1]].min():.3f}..{xs[d[:, 1]].max():.3f} z={zs[d[:, 0]].min():.3f}..{zs[d[:, 0]].max():.3f} V={V[d[:, 0], d[:, 1]].mean():.2f} S={S[d[:, 0], d[:, 1]].mean():.2f}")
            if br and sum(len(d) for d in br) > 25:
                # the opening is where the white shows (the iris sits between the white patches)
                B = np.vstack(br)
                ex = (xs[B[:, 1].min()] + xs[B[:, 1].max()]) / 2
                hw = (xs[B[:, 1].max()] - xs[B[:, 1].min()]) / 2 + 0.0008
                colh = {}
                for rr, cc in B:
                    lo_, hi_ = colh.get(cc, (rr, rr)); colh[cc] = (min(lo_, rr), max(hi_, rr))
                tall = sorted(((hi_ - lo_), lo_, hi_) for lo_, hi_ in colh.values())[-max(1, len(colh) // 4):]
                hh = float(np.clip(np.mean([t[0] for t in tall]) * step / 2 * 1.15 + 0.0004, 0.003, 0.0075))
                ez = float(np.mean([zs[(t[1] + t[2]) // 2] for t in tall]))
            else:
                opening = np.vstack(parts_)
                ex = (xs[opening[:, 1].min()] + xs[opening[:, 1].max()]) / 2
                hw = (xs[opening[:, 1].max()] - xs[opening[:, 1].min()]) / 2 * 0.85
                ez = float(zs[opening[:, 0]].mean()); hh = 0.0045
            hw = float(np.clip(hw, 0.008, 0.019))
            eyes[side] = dict(x=float(ex), z=float(ez), hw=hw, hh=hh, found=True)
        else:
            eyes[side] = dict(x=float(cx + sg * 0.032), z=float(nose[2] + 0.045), hw=0.013, hh=0.005, found=False)
    # symmetric where one side failed
    if eyes["L"]["found"] != eyes["R"]["found"]:
        a, b = ("L", "R") if eyes["L"]["found"] else ("R", "L")
        eyes[b].update(x=2 * cx - eyes[a]["x"], z=eyes[a]["z"], hw=eyes[a]["hw"], hh=eyes[a]["hh"])
    # refine the lash lines: from the eye centre walk up and down each middle column until the paint is skin again
    def hue(rgb):
        mx_, mn_ = rgb.max(-1), rgb.min(-1); d_ = mx_ - mn_ + 1e-6
        r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        return np.where(mx_ == r_, ((g_ - b_) / d_) % 6, np.where(mx_ == g_, (b_ - r_) / d_ + 2, (r_ - g_) / d_ + 4)) * 60
    Hh = hue(col); skin_h = float(np.median(Hh[cheek]))
    dh = np.abs((Hh - skin_h + 180) % 360 - 180)
    skin_like = (S > 0.55 * skin_s) & (dh < 30) & (V > 0.35 * skin_v) & (V < 1.6 * skin_v)
    for sd in "LR":
        e = eyes[sd]
        if not e["found"]:
            continue
        tops, bots = [], []
        # walk in the whites either side of the iris (the iris can be skin coloured)
        for x_ in np.r_[np.linspace(e["x"] - 0.65 * e["hw"], e["x"] - 0.45 * e["hw"], 4),
                        np.linspace(e["x"] + 0.45 * e["hw"], e["x"] + 0.65 * e["hw"], 4)]:
            r_c, c_ = px(x_, e["z"])
            col_ = skin_like[:, c_]
            def walk(dirn):
                r_ = r_c; run = 0
                while 0 < r_ < len(zs) - 1 and abs(r_ - r_c) * step < 0.012:
                    r_ += dirn; run = run + 1 if col_[r_] else 0
                    if run >= 3:
                        return zs[r_ - 2 * dirn]
                return None
            t_, b_ = walk(-1), walk(1)
            if t_ is not None and b_ is not None and t_ - b_ > e["hh"]:     # not a walk that stayed in the iris
                tops.append(t_); bots.append(b_)
        if os.environ.get("FACE_DEBUG"):
            print("  lash walk", sd, e["z"], e["hh"], np.round(tops, 4), np.round(bots, 4))
        if len(tops) >= 3:
            top, bot = float(np.median(tops)), float(np.median(bots))
            hh2 = (top - bot) / 2 / ((1 - (0.55 / 1.12) ** 3) ** (1 / 3))       # measured at 0.55 hw: the lid shape
            if 0.6 * e["hh"] < hh2 < 1.7 * e["hh"]:
                e["z"], e["hh"] = (top + bot) / 2, float(min(max(hh2, e["hh"]), 0.0085))
    if eyes["L"]["found"] and eyes["R"]["found"]:          # painted eyes are drawn symmetric: share the size
        for k in ("hw", "hh"):
            m_ = (eyes["L"][k] + eyes["R"][k]) / 2
            eyes["L"][k] = eyes["R"][k] = float(m_)
    for s in "LR":
        e = eyes[s]; e["y"] = float(D[px(e["x"], e["z"])]) if not np.isnan(D[px(e["x"], e["z"])]) else float(nose[1] + 0.02)
    cx = (eyes["L"]["x"] + eyes["R"]["x"]) / 2 if all(eyes[s]["found"] for s in "LR") else cx
    ez_guess = (eyes["L"]["z"] + eyes["R"]["z"]) / 2
    ez = (eyes["L"]["z"] + eyes["R"]["z"]) / 2
    # brows: dark paint (or a ridge) above each eye
    brows = {}
    for side, sg in (("L", 1), ("R", -1)):
        e = eyes[side]
        win = (np.abs(X - e["x"]) < e["hw"] * 1.8) & (Z > e["z"] + e["hh"] + 0.003) & (Z < e["z"] + 0.035) & f["hit"]
        dark = win & (V < skin_v * 0.55)
        comps = [c for c in components(dark) if len(c) > 40]
        if comps:
            c = comps[0]
            bxs = xs[c[:, 1]]
            brows[side] = dict(z=float(np.median(zs[c[:, 0]])), inner=float(np.min(np.abs(bxs - cx))),
                               outer=float(np.max(np.abs(bxs - cx))), found=True)
        else:
            brows[side] = dict(z=e["z"] + 0.016, inner=abs(e["x"] - cx) - e["hw"] * 0.9,
                               outer=abs(e["x"] - cx) + e["hw"] * 1.3, found=False)
    # mouth: the existing lip cut, else the dark lip seam
    cut = mouth_cut(face, cx, nose)
    if cut is not None:
        P = cut[0]
        mz = float(np.median(P[:, 2])); hwm = float(max(np.max(P[:, 0]) - cx, cx - np.min(P[:, 0])))
        mouth = dict(z=mz, hw=hwm, cut=True)
    else:
        # the lip seam is a thin dark line (a moustache is dark too, but broad): look for the row darker than the
        # rows 2.5 mm above and below, near where faces usually have it (0.6 of the eye-to-nose drop below the nose)
        col_c = (np.abs(X - cx) < 0.006) & f["hit"]
        rowv = np.array([np.median(V[r][col_c[r]]) if col_c[r].any() else np.nan for r in range(len(zs))])
        k_ = int(0.0025 / step)
        prior = nose[2] - 0.6 * (ez_guess - nose[2])
        best_r, best_s = None, -1.0
        for r in range(k_, len(zs) - k_):
            if not (nose[2] - 0.06 < zs[r] < nose[2] - 0.01) or np.isnan(rowv[r]):
                continue
            con = np.nanmean([rowv[r - k_], rowv[r + k_]]) - rowv[r]
            sc_ = max(con, 0) * math.exp(-((zs[r] - prior) / 0.007) ** 2)
            if sc_ > best_s:
                best_r, best_s = r, sc_
        r = best_r if best_r is not None else int(np.argmin(np.abs(zs - prior)))
        mz = float(zs[r])
        band = (np.abs(Z - mz) < 0.0012) & f["hit"]
        dk = band & (V < rowv[r] * 1.25)
        xsd = X[dk]
        ipd = abs(eyes["L"]["x"] - eyes["R"]["x"])
        hwm = float(np.percentile(np.abs(xsd - cx), 90)) if len(xsd) > 20 else 0.4 * ipd
        hwm = float(np.clip(hwm, 0.32 * ipd, 0.45 * ipd))
        mouth = dict(z=mz, hw=hwm, cut=False)
    i, j = px(cx, mouth["z"])
    mouth["y"] = float(np.nanmin(D[max(i - 8, 0):i + 8, max(j - 4, 0):j + 4]))
    # chin: most forward point of the centre line below the mouth, its bottom where the profile turns back
    cj = px(cx, 0)[1]
    prof = np.nanmin(D[:, max(cj - 3, 0):cj + 3], axis=1)
    below = np.nonzero(zs < mouth["z"] - 0.014)[0]                 # below the lower lip
    seg = [k for k in below if not np.isnan(prof[k]) and zs[k] > mouth["z"] - 0.06]
    k = min(seg, key=lambda k: prof[k]) if seg else below[0]
    chin = dict(y=float(prof[k]), z=float(zs[k]))
    kb = k
    while kb + 1 < len(zs) and (np.isnan(prof[kb + 1]) or prof[kb + 1] < chin["y"] + 0.012):
        kb += 1
    chin["bottom"] = float(zs[kb])
    s = ez - mouth["z"]
    L = dict(cx=float(cx), nose=[float(v) for v in nose], eye_L=eyes["L"], eye_R=eyes["R"], brow_L=brows["L"],
             brow_R=brows["R"], mouth=mouth, chin=chin, scale=float(s / 0.075),
             jaw_pivot=[float(cx), float(mouth["y"] + 1.2 * s), float(mouth["z"] + 0.55 * s)], jaw_deg=15.0,
             skin_v=skin_v, head_zmin=float(z0))
    # debug image: albedo with the landmarks
    img = col.copy()
    img[np.isnan(D)] = 0.15

    def mark(x, z, c, rad=3):
        r_, c_ = px(x, z)
        img[max(r_ - rad, 0):r_ + rad + 1, max(c_ - rad, 0):c_ + rad + 1] = c
    mark(nose[0], nose[2], (0, 1, 0))
    for sd in "LR":
        e = eyes[sd]; mark(e["x"], e["z"], (0, 1, 1))
        for xx in (e["x"] - e["hw"], e["x"] + e["hw"]):
            mark(xx, e["z"], (0, 0.6, 1), 2)
        for zz in (e["z"] - e["hh"], e["z"] + e["hh"]):
            mark(e["x"], zz, (0, 0.6, 1), 2)
        b = brows[sd]; sg = 1 if sd == "L" else -1
        for xx in (cx + sg * b["inner"], cx + sg * b["outer"]):
            mark(xx, b["z"], (1, 1, 0))
    for xx in (cx - mouth["hw"], cx, cx + mouth["hw"]):
        mark(xx, mouth["z"], (1, 0, 1))
    mark(cx, chin["z"], (1, 0.5, 0)); mark(cx, chin["bottom"], (1, 0.2, 0))
    save_png(img, dbg_png)
    return L, C


def merge_override(L, path):
    if not path:
        return L
    o = json.loads(pathlib.Path(path).read_text())
    for k, v in o.items():
        if isinstance(v, dict) and isinstance(L.get(k), dict):
            L[k].update(v)
        else:
            L[k] = v
    return L


# ------------------------------------------------------------------------------------------------------------------
def cut_mouth(face, L):
    """a face without a lip cut: subdivide the face if it is coarse, then cut the lips open along the mouth line"""
    me = face.data; mw = face.matrix_world; mwi = mw.inverted()
    cx, m = L["cx"], L["mouth"]
    bm = bmesh.new(); bm.from_mesh(me)
    nz = L["nose"][2]
    def cen(f): return mw @ f.calc_center_median()
    face_faces = [f for f in bm.faces if abs(cen(f).x - cx) < 0.07 and L["chin"]["bottom"] - 0.01 < cen(f).z < nz + 0.08
                  and cen(f).y < L["nose"][1] + 0.05]
    el = np.median([e.calc_length() for f in face_faces for e in f.edges]) if face_faces else 0
    cuts = 0 if el < 0.0025 else (1 if el < 0.005 else 2)
    if cuts:
        edges = list({e for f in face_faces for e in f.edges})
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True, smooth=0.0)
    lip = [f for f in bm.faces if abs(cen(f).x - cx) < m["hw"] + 0.006 and abs(cen(f).z - m["z"]) < 0.006
           and cen(f).y < m["y"] + 0.012]
    geom = list({g for f in lip for g in (list(f.verts) + list(f.edges))}) + lip
    zl = (mwi @ Vector((0, 0, m["z"]))).z
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zl), plane_no=(0, 0, 1), dist=1e-6)
    cut = [e for e in bm.edges if all(abs((mw @ v.co).z - m["z"]) < 3e-5 and abs((mw @ v.co).x - cx) < m["hw"]
                                      and (mw @ v.co).y < m["y"] + 0.01 for v in e.verts)]
    bmesh.ops.split_edges(bm, edges=cut)
    bm.to_mesh(me); bm.free(); me.update()
    print(f"mouth cut: face edge {el * 1000:.1f} mm, subdivided x{cuts}, {len(cut)} cut edges", flush=True)
    return cuts, len(cut)


def lip_walls(face, L, mat_index=None):
    """give the cut lips an inner wall (the boundary loop pushed 4 mm back): returns {new vertex: source vertex}"""
    me = face.data; mw = face.matrix_world
    cx, m, u = L["cx"], L["mouth"], L["scale"]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    edges = []
    for e in bm.edges:
        if not e.is_boundary:
            continue
        ws = [mw @ v.co for v in e.verts]
        if all(abs(w.x - cx) < m["hw"] + 0.004 and abs(w.z - m["z"]) < 0.004 and w.y < m["y"] + 0.012 for w in ws):
            edges.append(e)
    old_verts = {v for e in edges for v in e.verts}
    res = bmesh.ops.extrude_edge_only(bm, edges=edges)
    new = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
    if mat_index is not None:
        for g in res["geom"]:
            if isinstance(g, bmesh.types.BMFace):
                g.material_index = mat_index; g.smooth = True
    src = {}
    inv = mw.inverted().to_3x3()
    for v in new:
        o = next((e.other_vert(v) for e in v.link_edges if e.other_vert(v) in old_verts), None)
        if o is None:
            continue
        src[v] = o
        v.co = o.co + inv @ Vector((0, 0.004 * u, 0))
    bm.verts.index_update()
    mapping = {v.index: s.index for v, s in src.items()}
    bm.to_mesh(me); bm.free(); me.update()
    print(f"lip walls: {len(edges)} edges, {len(mapping)} wall verts", flush=True)
    return mapping


# ------------------------------------------------------------------------------------------------------------------
def ellipsoid(cx, cy, cz, rx, ry, rz, nu=24, nv=12):
    V, F = [], []
    for i in range(1, nv):
        th = math.pi * i / nv
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            V.append((cx + rx * math.sin(th) * math.cos(ph), cy + ry * math.sin(th) * math.sin(ph), cz + rz * math.cos(th)))
    top = len(V); V.append((cx, cy, cz + rz)); bot = len(V); V.append((cx, cy, cz - rz))
    for i in range(nv - 2):
        for j in range(nu):
            a, b = i * nu + j, i * nu + (j + 1) % nu
            F.append((a, b, b + nu, a + nu))
    for j in range(nu):
        F.append((top, (j + 1) % nu, j))
        F.append((bot, (nv - 2) * nu + j, (nv - 2) * nu + (j + 1) % nu))
    return np.array(V), F


def box(c, size):
    x, y, z = c; a, b, h = size[0] / 2, size[1] / 2, size[2] / 2
    V = [(x + sx * a, y + sy * b, z + sz * h) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array(V), F


class Parts:
    """collects the inner mouth and eyelid geometry before it is joined into the face mesh"""

    def __init__(self):
        self.V, self.F, self.part, self.mat, self.uv = [], [], [], [], []
        self.ids = {}

    def add(self, name, V, F, mat, uvs=None, face_uvs=None):
        pid = self.ids.setdefault(name, len(self.ids) + 1)
        o = len(self.V)
        self.V += [tuple(v) for v in V]
        self.part += [pid] * len(V)
        for j, f in enumerate(F):
            self.F.append(tuple(i + o for i in f)); self.mat.append(mat[j] if isinstance(mat, list) else mat)
            if face_uvs is not None:
                self.uv.append(face_uvs[j])
            else:
                self.uv.append([tuple(uvs[i]) for i in f] if uvs is not None else [(0.5, 0.5)] * len(f))
        return o


def build_shells(C, L, parts, face_mat_index=0, solid_mats=None):
    """eyelids: shells on the painted lids. upper: crease -> upper lash line at rest, crease -> meeting line closed;
    lower: lower lash line -> 5 mm below at rest, rises 45 % of the eye opening when fully squinted"""
    u = L["scale"]
    info = {}
    for side in "LR":
        e = L[f"eye_{side}"]; ex, ez, hw, hh = e["x"], e["z"], e["hw"], e["hh"]
        nu = 17
        xs = ex + np.linspace(-1.3, 1.3, nu) * hw
        # painted eyes are almond shaped with blunt corners: a superellipse a little wider than the measured whites
        t = np.clip(np.abs(xs - ex) / (hw * 1.12), 0, 1)
        ell = np.clip(1 - t ** 3, 0, 1) ** (1 / 3)
        zu = ez + (hh + 0.0002 * u) * ell          # upper lash line
        zl = ez - (hh + 0.0008 * u) * ell          # lower lash line (a little low, so the lid never carries eye white)
        zc = ez + hh * ell + 0.0035 * u * (0.35 + 0.65 * ell)    # upper crease
        zm = zl + 0.18 * (zu - zl)                 # where the lids meet when closed
        zq = zl + 0.45 * (zu - zl)                 # lower lid top when fully squinted
        zb = zl - 0.0045 * u * (0.4 + 0.6 * ell)   # lower shell bottom
        # a sculpted eye socket (the eye sits deeper than its lids) cannot take lids cast onto the eye surface:
        # there the closed lid is a smooth arc spanning the socket, hidden under the skin at rest, in a plain skin colour
        _, Pe, _, _, ce = C.cast(np.array([ex, ex, ex]), np.array([ez, zc[nu // 2], zl[nu // 2] - 0.002 * u]))
        socket = float(Pe[0, 1] - (Pe[1, 1] + Pe[2, 1]) / 2)
        concave = solid_mats is not None and socket > 0.0015 * u
        PU, NU = cast_safe(C, xs, zu, e["y"])
        PL, NL = cast_safe(C, xs, zl, e["y"])
        if concave:
            info.setdefault("_solid", []).append(side)
        for lid, nr in (("upper", 9), ("lower", 5)):
            if lid == "upper":
                rest_z = np.array([zc + (zu - zc) * (r / (nr - 1)) for r in range(nr)])          # row 0 at the crease
                closed_z = rest_z.copy()
                for r in range(nr):
                    if r >= nr - 2:
                        closed_z[r] = zm + (rest_z[r] - zu)
                    else:
                        f = r / (nr - 2)
                        closed_z[r] = zc + (zm + (rest_z[nr - 2] - zu) - zc) * f
            else:
                rest_z = np.array([zl + (zb - zl) * (r / (nr - 1)) for r in range(nr)])          # row 0 at the lash line
                closed_z = rest_z.copy()
                for r in range(nr):
                    if r <= 1:
                        closed_z[r] = zq + (rest_z[r] - zl)
                    else:
                        f = (r - 1) / (nr - 2)
                        closed_z[r] = (zq + rest_z[1] - zl) + (zb - (zq + rest_z[1] - zl)) * f
            X = np.tile(xs, nr); Zr = rest_z.ravel(); Zc = closed_z.ravel()
            hit, P, N, uv, _ = C.cast(X, Zr)
            hitc, Pc, Nc, _, _ = C.cast(X, Zc)
            if not hit.all() or not hitc.all():
                # a hole or a gap in the mesh: take the nearest surface point instead of the ray hit
                print(f"  eyelid {side} {lid}: {int((~hit).sum() + (~hitc).sum())} rays missed, nearest point used", flush=True)
                for arr_h, arr_P, arr_N, arr_Z in ((hit, P, N, Zr), (hitc, Pc, Nc, Zc)):
                    for i_ in np.nonzero(~arr_h)[0]:
                        loc, nor, _, _ = C.bvh.find_nearest(Vector((X[i_], e["y"], arr_Z[i_])))
                        if loc is not None:
                            arr_P[i_] = loc; arr_N[i_] = nor if nor.y < 0 else -nor
                miss_uv = ~hit
                if miss_uv.any():
                    uv[miss_uv] = uv[hit][np.argmin(np.abs(np.nonzero(hit)[0][None, :] - np.nonzero(miss_uv)[0][:, None]), 1)] if hit.any() else 0
            # the free (lash) edge floats just above the skin; the edges that stay on the skin are tucked under it,
            # so the shell has no visible outline at rest
            rr_ = np.repeat(np.arange(nr), nu); cc_ = np.tile(np.arange(nu), nr)
            far_row = 0 if lid == "upper" else nr - 1
            border = (rr_ == far_row) | (cc_ == 0) | (cc_ == nu - 1)
            near_b = ((np.abs(rr_ - far_row) == 1) | (cc_ == 1) | (cc_ == nu - 2)) & ~border
            off_r = np.where(border, -0.00008, np.where(near_b, 0.00008, 0.00018)) * u
            off_c = np.where(border, -0.00008, np.where(near_b, 0.0002, 0.0005)) * u
            rest = P + N * off_r[:, None]
            closed = Pc + Nc * off_c[:, None]
            if concave:
                rest = P - N * 0.0012 * u
                fr0 = (0 if lid == "upper" else nr - 1) * nu
                A = P[fr0:fr0 + nu] + N[fr0:fr0 + nu] * 0.0002 * u
                Ct = PL + (0.18 if lid == "upper" else 0.45) * (PU - PL)
                Bt = (A + Ct) / 2 + np.array([0, -1.0, 0]) * (0.28 * np.linalg.norm(A - Ct, axis=1) * ell)[:, None]
                closed = np.zeros_like(rest)
                for r in range(nr):
                    tt = r / (nr - 1) if lid == "upper" else 1 - r / (nr - 1)
                    closed[r * nu:(r + 1) * nu] = (1 - tt) ** 2 * A + 2 * tt * (1 - tt) * Bt + tt ** 2 * Ct
                Nc = np.tile(np.array([[0, -1.0, 0]]), (len(closed), 1))
            # keep the moving lid out of the eye bulge half way through (linear shape keys cut chords)
            for _ in range(3):
                mid = (rest + closed) / 2
                d = np.array([_signed(C, Vector(p)) for p in mid])
                push = np.clip(0.00035 * u - d, 0, None)
                if push.max() < 1e-5:
                    break
                closed += Nc * (2 * push)[:, None]
            F = []
            for r in range(nr - 1):
                for c in range(nu - 1):
                    a = r * nu + c
                    F.append((a, a + 1, a + nu + 1, a + nu) if lid == "upper" else (a, a + nu, a + nu + 1, a + 1))
            # UVs per face from one skin triangle (affine), so no lid face spans two UV islands of the texture
            fuv = []
            for f_ in F:
                cpt = rest[list(f_)].mean(0)
                h_, _, _, _, _ = C.cast(np.array([cpt[0]]), np.array([cpt[2]]))
                ti = C.last_T[0]
                if ti < 0:
                    fuv.append([tuple(uv[i]) for i in f_]); continue
                fuv.append([tuple(c_) for c_ in C.tri_uv(ti, P[list(f_)])])
            mat_ = face_mat_index
            if concave:
                # the face's own material, every corner on one skin texel below the eye (same shading, plain colour)
                _, _, _, uv_s, _ = C.cast(np.array([ex]), np.array([ez - hh - 0.009 * u]))
                fuv = [[tuple(uv_s[0])] * len(f_) for f_ in F]
                lash_band = nr - 2 if lid == "upper" else 0
                mat_ = [solid_mats["lash"] if (k_ // (nu - 1)) == lash_band else face_mat_index for k_ in range(len(F))]
            o = parts.add(f"lid_{lid}_{side}", rest, F, mat_, face_uvs=fuv)
            info[f"lid_{lid}_{side}"] = dict(rest=rest, closed=closed, rows=np.repeat(np.arange(nr), nu), nr=nr)
    return info


def cast_safe(C, xs, zs, y_guess):
    """front ray hits, or the nearest surface point where a ray misses (holes, gaps)"""
    hit, P, N, _, _ = C.cast(xs, zs)
    for i_ in np.nonzero(~hit)[0]:
        loc, nor, _, _ = C.bvh.find_nearest(Vector((xs[i_], y_guess, zs[i_])))
        if loc is not None:
            P[i_] = loc; N[i_] = nor if nor.y < 0 else -nor
    return P, N


def _signed(C, p):
    loc, nor, idx, dist = C.bvh.find_nearest(p)
    if loc is None:
        return 1.0
    return float((p - loc).dot(nor))


def build_mouth(C, L, parts, mats):
    u, cx, m = L["scale"], L["cx"], L["mouth"]
    hw, mz, ly = m["hw"], m["z"], m["y"]
    # depth of the face front at (x, z), for the fit tests
    def front(x, z):
        hit, P, _, _, _ = C.cast(np.atleast_1d(x), np.atleast_1d(z))
        return np.where(hit, P[:, 1], -9)
    # teeth follow the lip arc: each tooth sits just behind the deepest skin point in front of it
    info = {}; tbs = []
    n = 8
    xs = np.linspace(-0.8, 0.8, n) * hw
    w = (xs[1] - xs[0]) * 0.9
    # the upper teeth reach 2 mm below the lip line (they show when the jaw drops), the lower ones ride the jaw
    for row, zt, ht, back in (("upper", mz - 0.002 * u, 0.0062 * u, 0.0), ("lower", mz - 0.0026 * u, 0.0038 * u, 0.0016 * u)):
        Vr, Fr = [], []
        req = []
        for k, x in enumerate(xs):
            big = 1.0 if abs(k - (n - 1) / 2) < 1 else 0.85
            hz = ht * big
            z0_, z1_ = (zt, zt + hz) if row == "upper" else (zt - hz, zt)
            gx, gz = np.meshgrid(np.linspace(x - w / 2, x + w / 2, 4) + cx, np.linspace(z0_, z1_, 4))
            fy = front(gx.ravel(), gz.ravel())
            req.append(float(fy.max()) + 0.0016 * u + 0.0013 * u)       # + half the tooth's depth
        req = np.array(req)
        y0 = req[np.abs(xs) < hw * 0.3].max()
        yk = np.maximum(req, y0 + 0.007 * u * (xs / hw) ** 2) + back
        for k, x in enumerate(xs):
            big = 1.0 if abs(k - (n - 1) / 2) < 1 else 0.85
            hz = ht * big
            zc = zt + hz / 2 if row == "upper" else zt - hz / 2
            v, f = box((cx + x, yk[k], zc), (w * big, 0.0026 * u, hz))
            o = len(Vr); Vr += list(v); Fr += [tuple(i + o for i in ff) for ff in f]
        info[row] = (np.array(Vr), Fr)
        tbs.append(float(yk.min() - ly))
    tb = min(tbs)
    parts.add("teeth_upper", *info["upper"], mats["teeth"])
    parts.add("teeth_lower", *info["lower"], mats["teeth"])
    # mouth bag: an ellipsoid behind the lips, pressed flat against the inside of the face, front cap removed
    cy = ly + tb + 0.008 * u
    rx, ry, rz = hw * 0.98, 0.02 * u, 0.0145 * u
    V, F = ellipsoid(cx, cy + 0.004 * u, mz - 0.002 * u, rx, ry, rz, 28, 14)
    fy = front(V[:, 0], V[:, 2])
    pressed = V[:, 1] < fy + 0.0018 * u
    V[:, 1] = np.maximum(V[:, 1], np.where(fy > -9, fy + 0.0018 * u, V[:, 1]))
    open_front = pressed & (np.abs(V[:, 0] - cx) < hw * 1.02) & (np.abs(V[:, 2] - mz) < rz * 0.9)
    F = [f for f in F if not all(open_front[i] for i in f)]
    parts.add("mouth_bag", V, F, mats["mouth"])
    # tongue
    # tongue: behind the lower teeth, on the floor of the mouth
    ty = float(info["lower"][0][:, 1].min()) + 0.0026 * u + 0.0125 * u
    V, F = ellipsoid(cx, ty, mz - 0.0062 * u, hw * 0.68, 0.0125 * u, 0.0042 * u, 20, 10)
    V[:, 2] = np.where(V[:, 2] > mz - 0.0062 * u, mz - 0.0062 * u + (V[:, 2] - (mz - 0.0062 * u)) * 0.6, V[:, 2])
    parts.add("tongue", V, F, mats["tongue"])
    return dict(teeth_back=float(tb))


def make_material(name, rgb, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m


def join_parts(face, parts):
    me = bpy.data.meshes.new("face_parts")
    me.from_pydata(parts.V, [], parts.F)
    me.update()
    me.polygons.foreach_set("material_index", parts.mat)
    me.polygons.foreach_set("use_smooth", [True] * len(parts.F))
    uvl = me.uv_layers.new(name=face.data.uv_layers.active.name if face.data.uv_layers.active else "UVMap")
    uvs = [c for f in parts.uv for c in f]
    uvl.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    a = me.attributes.new("fr_part", "INT", "POINT"); a.data.foreach_set("value", parts.part)
    b = me.attributes.new("fr_idx", "INT", "POINT"); b.data.foreach_set("value", list(range(len(parts.V))))
    for m in face.data.materials:
        me.materials.append(m)
    ob = bpy.data.objects.new("face_parts", me)
    for c in face.users_collection:
        c.objects.link(ob)
    ob.matrix_world = face.matrix_world.copy()
    # parts were built in world space: bring them into the face's space
    inv = face.matrix_world.inverted()
    co = np.array(parts.V)
    co = co @ np.array(inv)[:3, :3].T + np.array(inv)[:3, 3]
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    for vg in face.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    with bpy.context.temp_override(active_object=face, object=face, selected_objects=[face, ob],
                                   selected_editable_objects=[face, ob]):
        bpy.ops.object.join()
    return face


def copy_skin_data(face, n_skin, new_ix, src_ix):
    """vertex groups and point attributes of each new vertex from a skin vertex"""
    me = face.data
    if face.vertex_groups:
        gw = {}
        for i in set(src_ix.tolist()):
            gw[i] = [(g.group, g.weight) for g in me.vertices[int(i)].groups]
        vgs = face.vertex_groups
        for v, s in zip(new_ix.tolist(), src_ix.tolist()):
            for g, w in gw[s]:
                vgs[g].add([int(v)], w, "REPLACE")
    for a in me.attributes:
        if a.domain != "POINT" or a.name.startswith((".", "fr_")) or a.name == "position" or a.data_type not in ("FLOAT", "FLOAT_COLOR", "BYTE_COLOR", "INT"):
            continue
        n = len(me.vertices)
        width = 4 if "COLOR" in a.data_type else 1
        field = "color" if "COLOR" in a.data_type else "value"
        buf = np.empty(n * width, np.float32 if a.data_type != "INT" else np.int32)
        a.data.foreach_get(field, buf); buf = buf.reshape(n, width)
        buf[new_ix] = buf[src_ix]
        a.data.foreach_set(field, buf.ravel())


# ------------------------------------------------------------------------------------------------------------------
def smooth_on_mesh(w, edges, iters, movable):
    """average a per-vertex field along mesh edges (only `movable` vertices change); removes speckle and steps"""
    n = len(w)
    deg = np.maximum(np.bincount(edges.ravel(), minlength=n), 1).astype(np.float64)
    for _ in range(iters):
        acc = np.zeros(n); np.add.at(acc, edges[:, 0], w[edges[:, 1]]); np.add.at(acc, edges[:, 1], w[edges[:, 0]])
        w = np.where(movable, 0.5 * w + 0.5 * acc / deg, w)
    return w


def key_fields(P, L, part, lidinfo, part_ids, fr_idx, wall_src, Dmap, bag_src=None, edges=None):
    """all ARKit deltas (world metres) for the face mesh points P (N,3)"""
    u, cx = L["scale"], L["cx"]
    m, ch, nose = L["mouth"], L["chin"], L["nose"]
    hw, mz, ly = m["hw"], m["z"], m["y"]
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    xr = x - cx
    n = len(P)
    skin = part == 0
    shell = np.zeros(n, bool)
    for nm, pid in part_ids.items():
        if nm.startswith("lid_"):
            shell |= part == pid
    surf = skin | shell
    # front: the point lies on the first surface seen from the front at its (x, z)
    fd = Dmap(x, z)
    F = smooth((fd + 0.010 * u - y) / (0.006 * u)) * surf
    F[np.isnan(fd)] = 0
    F[shell] = 1
    zmin = L["head_zmin"]
    pin = smooth((z - (L.get("mesh_zmin", zmin) + 0.004)) / 0.012) if L.get("pin_bottom") else np.ones(n)
    F = F * pin
    if edges is not None:                    # the front test flickers on grazing surfaces (jaw sides): smooth it
        F = smooth_on_mesh(F, edges, 8, skin)
    # side of the mouth line, cut twins told apart by their faces (side_hint)
    side = L["_side"]
    lower = side < 0
    piv = np.array(L["jaw_pivot"]); a = math.radians(L["jaw_deg"])
    # lower jaw weight
    rw = np.where(np.abs(xr) < hw - 0.002, 0.0006, 0.0006 + np.clip((np.abs(xr) - (hw - 0.002)) / 0.008, 0, 1) * 0.009 * u)
    tz = (mz - z) / rw
    outer_w = smooth(tz)                                             # beyond the corners: a soft ramp, the cheek stretches
    # inside the cut the lower lip goes and the upper stays; the lip opening is lens shaped (the corners stay
    # closer together), the chin below moves fully with the jaw
    lens = 0.06 + 0.94 * np.clip(1 - (xr / hw) ** 2, 0, 1) ** 0.85
    lens = lens + (1 - lens) * smooth((mz - z) / (0.014 * u))
    inner_w = np.where(lower, 1.0, 0.0) * (z < mz + 0.003) * lens
    cblend = smooth((np.abs(xr) - (hw - 0.004 * u)) / (0.006 * u))
    wv = inner_w * (1 - cblend) + outer_w * cblend
    neck = smooth((z - (ch["bottom"] - 0.03 * u)) / (0.03 * u))
    lat = smooth((0.07 * u - np.abs(xr)) / (0.03 * u))
    WJ = wv * neck * lat * F
    if edges is not None:                    # no steps in the jaw weight (the mouth cut has no edges across it)
        WJ = smooth_on_mesh(WJ, edges, 6, skin & (np.abs(z - mz) > 0.0015 * u))
    lipU = blob(P, cx, mz + 0.004 * u, hw * 1.3, 0.010 * u) * (~lower) * F
    lipL = blob(P, cx, mz - 0.005 * u, hw * 1.3, 0.011 * u) * lower * F
    lips = lipU + lipL
    lipsW = blob(P, cx, mz, hw * 1.7, 0.02 * u) * F
    inner = smooth((hw - np.abs(xr)) / (0.5 * hw))
    sideL = smooth(0.5 + xr / (0.6 * hw)); sideR = 1 - sideL

    def rot_jaw(ang, w):
        rel = P - piv
        ry = rel[:, 1] * math.cos(ang) - rel[:, 2] * math.sin(ang)
        rz = rel[:, 1] * math.sin(ang) + rel[:, 2] * math.cos(ang)
        d = np.zeros_like(P); d[:, 1] = (ry - rel[:, 1]) * w; d[:, 2] = (rz - rel[:, 2]) * w
        return d

    # rigid parts
    lower_part = np.zeros(n)
    for nm in ("teeth_lower", "tongue"):
        if nm in part_ids:
            lower_part[part == part_ids[nm]] = 1
    if "mouth_bag" in part_ids:
        # the bag's lower half rides the jaw, but never further than the skin nearest to it (no poking out)
        b = part == part_ids["mouth_bag"]
        lower_part[b] = smooth((mz + 0.002 * u - z[b]) / (0.006 * u))
        if bag_src is not None:
            lower_part[b] *= np.clip(WJ[bag_src] * 1.15, 0, 1)
    Wjaw = WJ + lower_part
    K = {}
    K["jawOpen"] = rot_jaw(a, Wjaw)
    lensU = np.clip(1 - (xr / hw) ** 2, 0, 1) ** 0.7
    K["jawOpen"][:, 2] += 0.0024 * u * lipU * lensU
    K["jawForward"] = np.outer(Wjaw, [0, -0.0045 * u, 0])
    K["jawLeft"] = np.outer(Wjaw, [0.005 * u, 0, 0])
    K["jawRight"] = np.outer(Wjaw, [-0.005 * u, 0, 0])
    band = lower * smooth((z - (mz - 0.016 * u)) / (0.012 * u)) * F
    K["mouthClose"] = -rot_jaw(a, Wjaw) * band[:, None]
    K["mouthClose"][:, 2] -= 0.0008 * u * lipU
    d = np.zeros_like(P)
    d[:, 1] -= 0.004 * u * lips; d[:, 0] -= 0.28 * xr * lips * inner
    d[:, 2] += 0.0016 * u * lipU * inner - 0.0022 * u * lipL * inner
    K["mouthFunnel"] = d
    d = np.zeros_like(P)
    d[:, 0] -= 0.42 * xr * lipsW; d[:, 1] -= 0.0055 * u * lips + 0.002 * u * lipsW
    d[:, 2] -= 0.0004 * u * lipU
    K["mouthPucker"] = d
    K["mouthLeft"] = np.outer(lipsW, [0.0055 * u, 0, 0]); K["mouthRight"] = np.outer(lipsW, [-0.0055 * u, 0, 0])
    for s, sg in (("Left", 1), ("Right", -1)):
        corner = blob(P, cx + sg * hw, mz, 0.017 * u, 0.015 * u) * F
        cheek = blob(P, cx + sg * (hw + 0.010 * u), mz + 0.026 * u, 0.026 * u, 0.024 * u) * F
        sl = sideL if sg > 0 else sideR
        d = np.zeros_like(P)
        d[:, 2] += 0.0068 * u * corner + 0.0048 * u * cheek; d[:, 0] += sg * 0.0042 * u * corner
        d[:, 1] += 0.0012 * u * corner - 0.0012 * u * cheek
        K[f"mouthSmile{s}"] = d
        d = np.zeros_like(P); d[:, 2] -= 0.0055 * u * corner; d[:, 1] += 0.0006 * u * corner
        K[f"mouthFrown{s}"] = d
        d = np.zeros_like(P); d[:, 0] += sg * 0.0022 * u * corner; d[:, 1] += 0.003 * u * corner
        K[f"mouthDimple{s}"] = d
        d = np.zeros_like(P); d[:, 0] += sg * 0.005 * u * corner; d[:, 2] -= 0.0016 * u * corner; d[:, 1] += 0.001 * u * corner
        K[f"mouthStretch{s}"] = d
        d = np.zeros_like(P)
        d[:, 2] += (-0.0008 * u * lipU + 0.0009 * u * lipL) * sl; d[:, 1] += 0.0012 * u * lips * sl
        d[:, 0] += sg * 0.0012 * u * corner
        K[f"mouthPress{s}"] = d
        d = np.zeros_like(P); d[:, 2] -= 0.0036 * u * lipL * inner * sl; d[:, 1] += 0.0006 * u * lipL * inner * sl
        K[f"mouthLowerDown{s}"] = d
        d = np.zeros_like(P); d[:, 2] += 0.003 * u * lipU * inner * sl; d[:, 1] += 0.0004 * u * lipU * inner * sl
        K[f"mouthUpperUp{s}"] = d
    thinL = lipL * smooth((z - (mz - 0.008 * u)) / (0.004 * u))
    thinU = lipU * smooth(((mz + 0.008 * u) - z) / (0.004 * u))
    d = np.zeros_like(P); d[:, 1] += 0.003 * u * thinL; d[:, 2] += 0.0014 * u * thinL
    K["mouthRollLower"] = d
    d = np.zeros_like(P); d[:, 1] += 0.003 * u * thinU; d[:, 2] -= 0.0014 * u * thinU
    K["mouthRollUpper"] = d
    chinb = blob(P, cx, ch["z"], hw * 1.2, 0.014 * u) * F
    d = np.zeros_like(P); d[:, 2] += 0.002 * u * (lipL + chinb * 0.7); d[:, 1] -= 0.0012 * u * (lipL + chinb)
    K["mouthShrugLower"] = d
    d = np.zeros_like(P); d[:, 2] += 0.0016 * u * lipU
    K["mouthShrugUpper"] = d
    # cheeks and nose
    d = np.zeros_like(P)
    for sg in (1, -1):
        c = blob(P, cx + sg * (hw + 0.016 * u), mz + 0.008 * u, 0.024 * u, 0.024 * u) * F
        d[:, 0] += sg * 0.0055 * u * c; d[:, 1] -= 0.0022 * u * c
    K["cheekPuff"] = d
    # eyes and brows
    for s, sg, sd in (("Left", 1, "L"), ("Right", -1, "R")):
        e = L[f"eye_{sd}"]; ex, ez, ehw, ehh = e["x"], e["z"], e["hw"], e["hh"]
        t = np.clip(np.abs(x - ex) / ehw, 0, 1)
        zu = ez + ehh * np.sqrt(1 - t ** 2)
        above = smooth((z - (zu + 0.0015 * u)) / (0.004 * u))         # zero on the painted eye and its lash line
        b = L[f"brow_{sd}"]
        bin_, bout, bz = cx + sg * b["inner"], cx + sg * b["outer"], b["z"]
        bmid = (bin_ + bout) / 2; bhw = abs(bout - bin_) / 2 + 0.008 * u
        band = blob(P, bmid, bz, bhw, 0.016 * u) * F * above
        binn = blob(P, bin_ + sg * 0.004 * u, bz, 0.016 * u, 0.016 * u) * F * above
        bo = blob(P, bout - sg * 0.004 * u, bz, 0.018 * u, 0.016 * u) * F * above
        d = np.zeros_like(P)
        d[:, 2] -= 0.0042 * u * band + 0.0022 * u * binn; d[:, 0] -= sg * 0.0025 * u * binn; d[:, 1] -= 0.0012 * u * binn
        K[f"browDown{s}"] = d
        K.setdefault("browInnerUp", np.zeros_like(P))
        K["browInnerUp"][:, 2] += 0.0058 * u * binn; K["browInnerUp"][:, 0] += sg * 0.0006 * u * binn
        d = np.zeros_like(P); d[:, 2] += 0.005 * u * bo
        K[f"browOuterUp{s}"] = d
        lid = blob(P, ex, zu.mean() + 0.003 * u, ehw * 1.35, 0.0065 * u) * F * above
        d = np.zeros_like(P); d[:, 2] += 0.0016 * u * lid
        K[f"eyeWide{s}"] = d
        cheekq = blob(P, ex + sg * 0.003 * u, ez - ehh - 0.011 * u, 0.02 * u, 0.012 * u) * F * (z < ez - ehh * 0.9)
        d = np.zeros_like(P); d[:, 2] += 0.0038 * u * cheekq; d[:, 1] -= 0.0012 * u * cheekq
        K[f"cheekSquint{s}"] = d
        sq = blob(P, ex, ez - ehh - 0.004 * u, ehw * 1.3, 0.006 * u) * F * (z < ez - ehh * 0.8)
        nw = blob(P, cx + sg * 0.011 * u, nose[2] + 0.005 * u, 0.01 * u, 0.013 * u) * F
        d = np.zeros_like(P); d[:, 2] += 0.003 * u * nw - 0.0012 * u * binn; d[:, 1] -= 0.0004 * u * nw
        K[f"noseSneer{s}"] = d
        ring = blob(P, ex, ez, ehw * 1.7, ehh * 2.6 + 0.004 * u) * F
        # lid shells
        up_ix = part == part_ids[f"lid_upper_{sd}"]; lo_ix = part == part_ids[f"lid_lower_{sd}"]
        li_u, li_l = lidinfo[f"lid_upper_{sd}"], lidinfo[f"lid_lower_{sd}"]
        du = np.zeros_like(P); dl = np.zeros_like(P)
        du[up_ix] = (li_u["closed"] - li_u["rest"])[fr_idx[up_ix]]
        dl[lo_ix] = (li_l["closed"] - li_l["rest"])[fr_idx[lo_ix]]
        K[f"eyeBlink{s}"] = du + 0.5 * dl
        d = 0.15 * du + 1.0 * dl; d[:, 2] += 0.0012 * u * sq
        K[f"eyeSquint{s}"] = d
        K[f"eyeLookDown{s}"] = 0.3 * du + np.outer(ring * 0.0, [0, 0, 1])
        d = 0.1 * dl; d[:, 2] += 0.0009 * u * lid
        K[f"eyeLookUp{s}"] = d
        K[f"eyeLookIn{s}"] = np.outer(ring, [-sg * 0.0007 * u, 0, 0])
        K[f"eyeLookOut{s}"] = np.outer(ring, [sg * 0.0007 * u, 0, 0])
    d = np.zeros_like(P)
    if "tongue" in part_ids:
        tg = part == part_ids["tongue"]
        front_w = smooth((L["mouth"]["y"] + 0.03 * u - y) / (0.025 * u))
        d[tg, 1] -= 0.012 * u * front_w[tg]; d[tg, 2] += 0.004 * u * front_w[tg]
    K["tongueOut"] = d
    # lip walls follow their source vertex
    if wall_src:
        dst = np.array(list(wall_src.keys())); srcv = np.array(list(wall_src.values()))
        for k in K:
            K[k][dst] = K[k][srcv]
    # the front of the mouth bag follows the lips and cheeks around it (so a smile never uncovers it)
    if bag_src is not None and "mouth_bag" in part_ids:
        b = np.nonzero(part == part_ids["mouth_bag"])[0]
        wf = smooth((L["mouth"]["y"] + 0.03 * u - y[b]) / (0.02 * u))
        for k in K:
            if not k.startswith(("jaw", "tongue", "mouthClose")):
                K[k][b] += K[k][bag_src] * wf[:, None]
    for k in K:                     # strength pass, tuned on the hero close-ups (stylised faces read better a bit stronger)
        g = next((v for p_, v in GAIN.items() if k.startswith(p_)), 1.0)
        K[k] *= g
    missing = [k for k in ARKIT if k not in K]
    assert not missing, missing
    return K


GAIN = {"brow": 1.5, "mouthSmile": 1.35, "mouthFrown": 1.4, "noseSneer": 1.4, "cheekSquint": 1.3, "mouthStretch": 1.3,
        "mouthPress": 1.6, "eyeWide": 1.8, "mouthDimple": 1.3, "mouthUpperUp": 1.3, "mouthLowerDown": 1.2}


# ------------------------------------------------------------------------------------------------------------------
PANEL = '''import bpy
class FACE_PT_emotions(bpy.types.Panel):
    bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "Face"; bl_label = "Face emotions"
    @classmethod
    def poll(cls, ctx):
        return ctx.active_object is not None and any(k.startswith("emotion_") for k in ctx.active_object.keys())
    def draw(self, ctx):
        o = ctx.active_object
        for k in sorted(k for k in o.keys() if k.startswith("emotion_")):
            self.layout.prop(o, '["%s"]' % k, text=k[8:].title(), slider=True)
try:
    bpy.utils.register_class(FACE_PT_emotions)
except Exception:
    pass
'''


def build(args):
    t0 = time.time()
    src = pathlib.Path(args.inp).resolve()
    name = args.name.lower(); tag = (args.tag or name).upper()
    out = pathlib.Path(args.out) if args.out else common.out_dir(name)
    name = args.stem or name                                   # file names (the folder stays <name>/)
    out.mkdir(parents=True, exist_ok=True); (out / "checks").mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(src))
    face, rig = find_objects(tag)
    if "fr_part" in face.data.attributes:
        raise SystemExit(f"{face.name} already has a production face rig")
    print("face mesh", face.name, len(face.data.vertices), "verts; rig", rig.name if rig else None, flush=True)
    warnings = []
    # drop the older inner mouth objects and the older keys that are rebuilt
    old_objs = [o.name for o in bpy.data.objects if o.name.startswith(("FACE_mouth_cavity", "FACE_teeth"))]
    for nm in old_objs:
        bpy.data.objects.remove(bpy.data.objects[nm])
    sk = face.data.shape_keys
    old_keys = [k.name for k in sk.key_blocks[1:]] if sk else []
    if sk:
        for nm in old_keys:
            if nm in ALIASES or nm in ARKIT or nm.startswith("emo_"):
                face.shape_key_remove(face.data.shape_keys.key_blocks[nm])
    if face.data.shape_keys and len(face.data.shape_keys.key_blocks) == 1:
        face.shape_key_remove(face.data.shape_keys.key_blocks[0])
    kept_keys = [k.name for k in face.data.shape_keys.key_blocks[1:]] if face.data.shape_keys else []
    # texture and landmarks
    img = base_colour_image(face.data.materials[0] if face.data.materials else None)
    tex = image_array(img) if img else None
    if tex is None:
        warnings.append("no base colour texture found: eyes and brows placed by proportion")
    L, C = detect(face, rig, tex, tag, out / "checks" / f"{name}_face_landmarks.png")
    preset = PRESETS.get(src.stem)
    if preset and not args.landmarks:
        for k, v in preset.items():
            L[k].update(v) if isinstance(v, dict) else L.__setitem__(k, v)
        warnings.append(f"built-in landmark fixes for {src.stem}: {sorted(preset)}")
    L = merge_override(L, args.landmarks)
    for s in "LR":
        if not L[f"eye_{s}"].get("found", True):
            warnings.append(f"eye {s} not found in the texture, placed by proportion")
        if not L[f"brow_{s}"].get("found", True):
            warnings.append(f"brow {s} not found in the texture, placed by proportion")
    co = C.co
    L["mesh_zmin"] = float(co[:, 2].min())
    L["pin_bottom"] = bool(co[:, 2].max() - co[:, 2].min() < 0.7)          # a separate head: keep its neck seam still
    lm_path = common.no_overwrite(out / f"{name}_face_landmarks.json")
    lm_path.write_text(json.dumps({k: v for k, v in L.items() if not k.startswith("_")}, indent=1))
    print("landmarks", json.dumps({k: L[k] for k in ("cx", "nose", "mouth", "chin", "scale")}), flush=True)
    print("  eyes", L["eye_L"], L["eye_R"], flush=True)
    print("  brows", L["brow_L"], L["brow_R"], flush=True)
    if args.landmarks_only:
        return
    # mouth cut, lip walls
    cut_info = None
    if not L["mouth"].get("cut"):
        cut_info = cut_mouth(face, L)
    mats = dict(mouth=make_material("FACE_mouth_inside", (0.15, 0.04, 0.035), 0.6),
                teeth=make_material("FACE_teeth", (0.80, 0.75, 0.64), 0.3),
                tongue=make_material("FACE_tongue", (0.42, 0.12, 0.11), 0.45),
                lip=make_material("FACE_lip_inside", (0.22, 0.06, 0.05), 0.35))
    base = len(face.data.materials)
    for k in ("mouth", "teeth", "tongue", "lip"):
        face.data.materials.append(mats[k])
    mat_ix = dict(mouth=base, teeth=base + 1, tongue=base + 2, lip=base + 3)
    wall_src = lip_walls(face, L, mat_ix["lip"])
    n_skin = len(face.data.vertices)
    # side of the mouth line for every skin vertex
    me = face.data
    mw = np.array(face.matrix_world)
    nv = len(me.vertices)
    c = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", c)
    P = c.reshape(nv, 3) @ mw[:3, :3].T + mw[:3, 3]
    side = P[:, 2] - L["mouth"]["z"]
    pc = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("center", pc)
    pc = pc.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt)
    lp = np.repeat(np.arange(len(me.polygons)), lt)
    acc = np.zeros(nv); cnt = np.zeros(nv)
    np.add.at(acc, lv, pc[lp, 2] - L["mouth"]["z"]); np.add.at(cnt, lv, 1)
    on = np.abs(side) < 2e-4
    side[on] = (acc / np.maximum(cnt, 1))[on]
    for dst, s_ in wall_src.items():
        side[dst] = side[s_] if abs(side[s_]) > 1e-9 else side[dst]
    # inner mouth and eyelids
    C = Caster(face, L["head_zmin"], tex)
    parts = Parts()
    face.data.materials.append(make_material("FACE_lash", (0.03, 0.025, 0.025), 0.6))
    mat_ix["lash"] = len(face.data.materials) - 1
    lidinfo = build_shells(C, L, parts, 0, dict(lash=mat_ix["lash"]))
    if lidinfo.get("_solid"):
        warnings.append(f"sculpted eye sockets ({lidinfo['_solid']}): plain skin lids, hidden under the skin at rest")
    lidinfo = {k: v for k, v in lidinfo.items() if not k.startswith("_")}
    mouth_info = build_mouth(C, L, parts, mat_ix)
    # nearest skin vertex for skinning the new parts
    kd = KDTree(n_skin)
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    Vp = np.array(parts.V)
    pid_name = {v: k for k, v in parts.ids.items()}
    anchor_up = Vector((L["cx"], L["mouth"]["y"], L["mouth"]["z"] + 0.006 * L["scale"]))
    anchor_lo = Vector((L["cx"], L["chin"]["y"], L["chin"]["z"]))
    src_for = []
    for i, p in enumerate(Vp):
        nm = pid_name[parts.part[i]]
        if nm.startswith("lid_"):
            src_for.append(kd.find(Vector(p))[1])
        elif nm in ("teeth_lower", "tongue") or (nm == "mouth_bag" and p[2] < L["mouth"]["z"]):
            src_for.append(kd.find(anchor_lo)[1])
        else:
            src_for.append(kd.find(anchor_up)[1])
    join_parts(face, parts)
    me = face.data
    nv = len(me.vertices)
    part = np.zeros(nv, np.int32); me.attributes["fr_part"].data.foreach_get("value", part)
    fr_idx = np.zeros(nv, np.int32); me.attributes["fr_idx"].data.foreach_get("value", fr_idx)
    new_ix = np.nonzero(part > 0)[0]
    copy_skin_data(face, n_skin, new_ix, np.array(src_for)[fr_idx[new_ix]])
    # parts' own index inside their part (fr_idx is the global parts index)
    starts = {}
    for i, pid in enumerate(parts.part):
        starts.setdefault(pid, i)
    local_idx = fr_idx - np.array([starts.get(p, 0) for p in part])
    local_idx[part == 0] = 0
    if not me.shape_keys:
        face.shape_key_add(name="Basis", from_mix=False)
    kb = me.shape_keys.key_blocks
    basis = np.empty(nv * 3, np.float32); kb[0].data.foreach_get("co", basis); basis = basis.reshape(nv, 3)
    Pw = basis @ mw[:3, :3].T + mw[:3, 3]
    side_all = np.concatenate([side, np.where(Vp[:, 2] < L["mouth"]["z"], -1.0, 1.0)[fr_idx[new_ix]]]) \
        if len(side) == n_skin else side
    L["_side"] = side_all
    # depth of the front surface (from the face's own front map) at any (x, z)
    gx0, gx1 = L["cx"] - 0.12, L["cx"] + 0.12
    gz0, gz1 = L["head_zmin"], float(C.co[:, 2].max()) + 0.01
    G = C.grid(gx0, gx1, gz0, gz1, 0.0012)

    def Dmap(xq, zq):
        j = np.clip(np.round((xq - gx0) / 0.0012).astype(int), 0, len(G["xs"]) - 1)
        i = np.clip(np.round((gz1 - zq) / 0.0012).astype(int), 0, len(G["zs"]) - 1)
        out_ = np.full(len(xq), np.nan)
        # minimum over a 3x3 neighbourhood, so points right at a depth step count as front
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                v = G["D"][np.clip(i + di, 0, len(G["zs"]) - 1), np.clip(j + dj, 0, len(G["xs"]) - 1)]
                out_ = np.fmin(out_, v)
        return out_
    bag_ix = np.nonzero(part == parts.ids["mouth_bag"])[0]
    bag_src = np.array([kd.find(Vector(Pw[i]))[1] for i in bag_ix])
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ed)
    K = key_fields(Pw, L, part, lidinfo, parts.ids, local_idx, wall_src, Dmap, bag_src, ed.reshape(-1, 2))
    R = np.linalg.inv(mw[:3, :3])

    def add_key(nm, delta):
        k = face.shape_key_add(name=nm, from_mix=False)
        k.data.foreach_set("co", (basis + delta @ R.T).astype(np.float32).ravel())
        k.slider_min = -1.0 if nm in ("browOuterUpLeft", "browOuterUpRight") else 0.0
        return k
    stats = {}
    for nm in ARKIT:
        add_key(nm, K[nm])
        mv = np.linalg.norm(K[nm], axis=1)
        stats[nm] = dict(verts=int((mv > 1e-5).sum()), max_mm=round(float(mv.max()) * 1000, 2))
    for nm, mix in ALIASES.items():
        add_key(nm, sum(K[k] * w for k, w in mix.items()))
    # emotion layer
    holder = rig if rig else face
    for emo, mix in EMOTIONS.items():
        prop = f"emotion_{emo}"
        holder[prop] = 0.0
        holder.id_properties_ui(prop).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0,
                                             description=f"{emo} expression (drives the emo_{emo} face key)")
        if not mix:
            continue
        k = add_key(f"emo_{emo}", sum(K[kk] * w for kk, w in mix.items()))
        fc = k.driver_add("value"); dr = fc.driver; dr.type = "SUM"
        v = dr.variables.new(); v.name = "e"; v.type = "SINGLE_PROP"
        v.targets[0].id_type = "OBJECT"; v.targets[0].id = holder; v.targets[0].data_path = f'["{prop}"]'
    txt = bpy.data.texts.get("face_panel.py") or bpy.data.texts.new("face_panel.py")
    txt.clear(); txt.write(PANEL); txt.use_module = True
    face["face_rig"] = json.dumps(dict(mouth=[L["cx"], L["mouth"]["y"], L["mouth"]["z"]],
                                       eyes_z=(L["eye_L"]["z"] + L["eye_R"]["z"]) / 2, scale=1.0, world=True,
                                       production=True))
    face["face_landmarks"] = json.dumps({k: v for k, v in L.items() if not k.startswith("_")})
    # remove the helper attributes' influence on export: keep them (they mark the parts) but hide from the UI
    blend = common.save(out / f"{name}_face.blend")
    vj = blend.with_suffix(".visemes.json"); vj.write_text(json.dumps(VISEMES, indent=1))
    def write_shared(fn, data):                   # the same presets for every run: write once, new name only if changed
        txt_ = json.dumps(data, indent=1); pth = out / fn
        if pth.exists() and pth.read_text() == txt_:
            return pth
        pth = common.no_overwrite(pth); pth.write_text(txt_)
        return pth
    ej = write_shared("emotions.json", EMOTIONS)
    vv = write_shared("visemes.json", VISEMES)
    rep = dict(input=str(src), output=str(blend), face_mesh=face.name, rig=rig.name if rig else None,
               verts_before=int(n_skin - len(wall_src)), verts_after=int(nv), parts={k: int((part == v).sum()) for k, v in parts.ids.items()},
               lip_wall_verts=len(wall_src), mouth_cut=("existing" if cut_info is None else dict(subdiv=cut_info[0], edges=cut_info[1])),
               teeth_back_mm=round(mouth_info["teeth_back"] * 1000, 1), removed_objects=old_objs,
               replaced_keys=[k for k in old_keys if k in ALIASES], kept_keys=kept_keys,
               arkit_keys=len(ARKIT), alias_keys=list(ALIASES), emotion_keys=[f"emo_{e}" for e in EMOTIONS if EMOTIONS[e]],
               emotion_props=[f"emotion_{e}" for e in EMOTIONS], total_keys=len(me.shape_keys.key_blocks) - 1,
               key_stats=stats, landmarks={k: v for k, v in L.items() if not k.startswith("_")},
               emotions_json=str(ej), visemes_json=str(vv), warnings=warnings, seconds=round(time.time() - t0))
    rp = common.no_overwrite(out / f"{name}_face.json")
    common.report(rp, rep)
    if not args.no_render:
        sheet = render_sheet(blend, name, L, out / "checks", tag=tag)
        rep["sheet"] = str(sheet); rep["seconds"] = round(time.time() - t0)
        common.report(rp, rep)


# ------------------------------------------------------------------------------------------------------------------
def render_sheet(blend, name, L, checks, size=300, samples=10, tag=None):
    """face close-ups: the 14 emotions (through the rig's emotion_* properties), the 9 visemes, and single keys"""
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    face, rig = find_objects(tag or name.upper())
    sc = bpy.context.scene
    for o in sc.objects:
        if o.name.startswith("WGT") or o.type == "ARMATURE" or o.name == "metarig":
            o.hide_render = True
    if rig:
        for pb in rig.pose.bones:
            pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
            pb.scale = (1, 1, 1)
    holder = rig if rig else face
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    # keep memory low (the machine is shared): no render subdivision, 2K textures
    sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 0
    sc.cycles.texture_limit_render = "2048"
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("face_w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.2, 0.22, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    u = L["scale"]
    tgt = Vector((L["cx"], L["nose"][1], (L["eye_L"]["z"] + L["mouth"]["z"]) / 2 + 0.004))
    cam_d = bpy.data.cameras.new("face_cam"); cam_d.lens = 85
    cam = bpy.data.objects.new("face_cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    ang = math.radians(16); dist = 0.40 * u
    cam.location = tgt + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 0.02 * u))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    for nm, loc, e, sz in (("fk", (0.35, -0.5, 0.35), 9, 0.3), ("ff", (-0.45, -0.4, 0.05), 3, 0.5), ("fr", (-0.2, 0.5, 0.35), 8, 0.3)):
        d = bpy.data.lights.new(nm, "AREA"); d.energy = e * u * u; d.size = sz * u
        o = bpy.data.objects.new(nm, d); sc.collection.objects.link(o)
        o.location = tgt + Vector(loc) * u
        o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler()
    # a label in front of the camera
    tc = bpy.data.curves.new("label", "FONT"); tc.size = 0.0042; tc.align_x = "LEFT"
    to = bpy.data.objects.new("label", tc); sc.collection.objects.link(to)
    lm = bpy.data.materials.new("label"); lm.use_nodes = True
    nt = lm.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 1, 0.6, 1); em.inputs[1].default_value = 3
    ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], ou.inputs[0])
    tc.materials.append(lm)
    to.parent = cam; to.location = (-0.0305, -0.0295, -0.15)
    kb = face.data.shape_keys.key_blocks
    cells = [(f"emotion {e}", "emo", e) for e in EMOTIONS]
    cells += [(f"viseme {v}", "key", VISEMES[v]) for v in "XABCDEFGH"]
    only = os.environ.get("FACE_TILES")                     # testing: render only these cell numbers
    sel = [int(i) for i in only.split(",")] if only else None
    cells += [("eyeBlink", "key", {"eyeBlinkLeft": 1, "eyeBlinkRight": 1}),
              ("blink half", "key", {"eyeBlinkLeft": 0.5, "eyeBlinkRight": 0.5}),
              ("eyeSquint", "key", {"eyeSquintLeft": 1, "eyeSquintRight": 1}),
              ("jawOpen", "key", {"jawOpen": 1}),
              ("tongueOut", "key", {"jawOpen": 0.6, "tongueOut": 1}),
              ("smile_L (old)", "key", {"smile_L": 1, "smile_R": 1}),
              ("look down", "key", {"eyeLookDownLeft": 1, "eyeLookDownRight": 1})]
    pngs = []
    tmp = pathlib.Path("/tmp/prod/face_rig") / name; tmp.mkdir(parents=True, exist_ok=True)
    for i, (label, kind, val) in enumerate(cells):
        if sel is not None and i not in sel:
            continue
        for k in kb[1:]:
            if not k.name.startswith("emo_"):
                k.value = 0.0
        for e in EMOTIONS:
            holder[f"emotion_{e}"] = 0.0
        if kind == "emo":
            holder[f"emotion_{val}"] = 1.0
        else:
            for k, v in val.items():
                if k in kb:
                    kb[k].value = v
        tc.body = label
        holder.update_tag(); face.update_tag()
        bpy.context.view_layer.update()
        p = str(tmp / f"tile_{i:02d}.png"); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); pngs.append(p)
        print("tile", i, label, flush=True)
    sheet = common.no_overwrite(checks / f"{name}_face_sheet.jpg")
    common.contact_sheet(pngs, sheet, cols=6)
    return sheet


def main():
    a = common.argv()
    import argparse
    ap = argparse.ArgumentParser(description="production face rig (stage 4)")
    ap.add_argument("inp"); ap.add_argument("name")
    ap.add_argument("--landmarks"); ap.add_argument("--out")
    ap.add_argument("--tag", help="object prefix in the file if it differs from NAME (arjuna_bare uses ARJUNA)")
    ap.add_argument("--stem", help="output file stem instead of NAME (karna_rigged -> karna_rigged_face.blend)")
    ap.add_argument("--no-render", action="store_true"); ap.add_argument("--landmarks-only", action="store_true")
    ap.add_argument("--render-only", help="render the QA sheet of an existing <name>_face.blend")
    args = ap.parse_args(a)
    if args.render_only:
        bpy.ops.wm.open_mainfile(filepath=args.render_only)
        face, _ = find_objects((args.tag or args.name).upper())
        L = json.loads(face["face_landmarks"])
        out = pathlib.Path(args.out) if args.out else common.out_dir(args.name.lower())
        (out / "checks").mkdir(parents=True, exist_ok=True)
        print("sheet", render_sheet(args.render_only, args.name.lower(), L, out / "checks", tag=(args.tag or args.name).upper()))
        return
    build(args)


if __name__ == "__main__":
    main()
