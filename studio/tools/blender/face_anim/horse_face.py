"""Creature facial shape keys for the white horse (hst_white_horse).

Usage:  python3 -I horse_face.py [in.blend] [out_dir]
Reads the rig blend (never saves over it), builds relative shape keys on
HORSE_body from smooth falloff fields around head landmarks, writes
horse_face.blend, horse_emotions.json, horse_face_report.json and a
landmark debug render.  Units metres, Z up, horse faces -Y, .L = +X.
"""
import bpy, sys, json, math, time, os
import numpy as np
from mathutils import Matrix, Vector

IN = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/mahabharat/studio/assets/hastinapur/hst_white_horse_rig.blend"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/mnt/project-files/face-anim/rigs/horse"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects["HORSE_body"]; rig = bpy.data.objects["HORSE_rig"]
me = body.data
assert np.allclose(np.array(body.matrix_world), np.eye(4)), "expects identity object transform"
N = len(me.vertices)
P = np.empty(N * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
NRM = np.empty(N * 3); me.vertices.foreach_get("normal", NRM); NRM = NRM.reshape(-1, 3)

# ---------------- helpers ----------------
def smooth(t):
    t = np.clip(t, 0.0, 1.0); return t * t * (3 - 2 * t)

def ball(c, r_in, r_out):
    d = np.linalg.norm(P - c, axis=1)
    return smooth((r_out - d) / (r_out - r_in))

def rotmat(axis, deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, Vector(axis)))

def rotate(R, pivot):
    return (P - pivot) @ R.T + pivot

def blend(w, target):
    return P + w[:, None] * (target - P)

def surface_apex(c, box, side):
    """vertex inside box around c that sticks out most laterally on `side`"""
    m = np.all(np.abs(P - c) < box, axis=1) & (side * P[:, 0] > 0)
    q = P[m]; return q[(side * q[:, 0]).argmax()]

# ---------------- landmarks ----------------
head_b = rig.data.bones["head"]
head_vec = np.array(rig.matrix_world @ head_b.tail_local) - np.array(rig.matrix_world @ head_b.head_local)
facing = "-Y" if head_vec[1] < 0 else "+Y"
assert facing == "-Y"
LM = {}
for s, tag in ((1, "L"), (-1, "R")):
    # ear: box seeded from the head-bone top, plume (|x|<0.045, z>2.12) and mane (y>-0.86) excluded
    e = P[(s * P[:, 0] > 0.055) & (s * P[:, 0] < 0.15) & (P[:, 2] > 2.02) & (P[:, 2] < 2.125) & (P[:, 1] < -0.88) & (P[:, 1] > -1.0)]
    tip = e[e[:, 2].argmax()]
    base = e[e[:, 2] < 2.04].mean(0); base[2] = 1.99
    LM["ear_tip_" + tag] = tip; LM["ear_base_" + tag] = base
    LM["eye_" + tag] = surface_apex(np.array([s * 0.12, -0.966, 1.822]), np.array([0.05, 0.008, 0.008]), s)  # painted iris centre (side view), not the brow apex
    LM["nostril_" + tag] = surface_apex(np.array([s * 0.07, -1.115, 1.55]), np.array([0.05, 0.012, 0.012]), s)
front = P[(np.abs(P[:, 0]) < 0.03) & (P[:, 1] < -1.0)]
LM["muzzle_front"] = front[front[:, 1].argmin()]
z_mouth = 1.475                                   # lip seam height read off the side view (crease in the muzzle profile)
LM["mouth_front"] = np.array([0.0, LM["muzzle_front"][1], z_mouth])
LM["jaw_hinge"] = np.array([0.0, -0.865, 1.775])  # TMJ: behind/below eye, in front of ear base
LM["lip_pivot"] = np.array([0.0, -1.075, 1.535])

keys = {}
def add(name, target):
    keys[name] = target

# ---------------- ears ----------------
for s, tag in ((1, "L"), (-1, "R")):
    B, T = LM["ear_base_" + tag], LM["ear_tip_" + tag]
    ax = (T - B) / np.linalg.norm(T - B)
    rel = P - B; t = rel @ ax
    radial = np.linalg.norm(rel - np.outer(t, ax), axis=1)
    w = smooth((t + 0.035) / 0.05) * smooth((0.065 - radial) / 0.025)
    w *= smooth((2.135 - P[:, 2]) / 0.01) * smooth((-0.855 - P[:, 1]) / 0.015)
    LM["_earw_" + tag] = int((w > 0.5).sum())
    piv = B
    # forward: tip tips toward -Y (+deg about +X), openings swivel to the front
    R = rotmat((0, 0, 1), -s * 12) @ rotmat((1, 0, 0), 24)
    add("earForward" + tag, blend(w, rotate(R, piv)))
    # pinned back: tip rotates back, out and openings turn out/down (anger, fear)
    R = rotmat((0, 1, 0), s * 22) @ rotmat((0, 0, 1), s * 45) @ rotmat((1, 0, 0), -62)
    add("earBack" + tag, blend(w, rotate(R, piv)))
    # flick: sideways swivel + outward tilt, used as a fast 3-6 frame spike
    R = rotmat((0, 1, 0), s * 28) @ rotmat((0, 0, 1), s * 60)
    add("earFlick" + tag, blend(w, rotate(R, piv)))

# ---------------- eyes ----------------
for s, tag in ((1, "L"), (-1, "R")):
    c = LM["eye_" + tag]
    w = ball(c, 0.018, 0.04)
    dz = P[:, 2] - (c[2] - 0.004)
    tgt = P.copy()
    tgt[:, 2] = (c[2] - 0.004) + dz * np.where(dz > 0, 0.05, 0.35)   # upper lid travels most
    tgt[:, 0] -= s * 0.004 * smooth((0.022 - np.linalg.norm(P - c, axis=1)) / 0.022)  # flatten the bump
    add("eyeBlink" + tag, blend(w, tgt))
    w = ball(c, 0.015, 0.038)
    tgt = P.copy(); tgt[:, 2] = c[2] + (P[:, 2] - c[2]) * 1.7; tgt[:, 1] = c[1] + (P[:, 1] - c[1]) * 1.2
    tgt[:, 0] += s * 0.003
    brow = ball(c + np.array([0, 0.004, 0.03]), 0.0, 0.03)
    tgt[:, 2] += 0.006 * brow
    add("eyeWide" + tag, blend(np.maximum(w, brow), tgt))

# ---------------- nostrils ----------------
for s, tag in ((1, "L"), (-1, "R")):
    c = LM["nostril_" + tag]
    n = NRM[np.linalg.norm(P - c, axis=1).argmin()]; n = n / np.linalg.norm(n)
    w = ball(c, 0.016, 0.045)
    rel = P - c; tang = rel - np.outer(rel @ n, n)
    tgt = P + tang * 0.8 + n * 0.012 + np.array([s * 0.008, 0, 0.004])
    add("nostrilFlare" + tag, blend(w, tgt))

# ---------------- jaw / mouth ----------------
H, F = LM["jaw_hinge"], LM["mouth_front"]
# signed height below the line hinge->mouth front in the Y-Z plane
d = np.array([F[1] - H[1], F[2] - H[2]]); d /= np.linalg.norm(d)
nrm2 = np.array([-d[1], d[0]])
if nrm2[1] < 0: nrm2 = -nrm2           # points up
below = -((P[:, 1] - H[1]) * nrm2[0] + (P[:, 2] - H[2]) * nrm2[1])
wjaw = smooth((below + 0.004) / 0.018) * smooth((-0.84 - P[:, 1]) / 0.08) * smooth((0.2 - np.abs(P[:, 0])) / 0.05)
LM["_jaww"] = int((wjaw > 0.5).sum())
add("jawOpen", blend(wjaw, rotate(rotmat((1, 0, 0), 14), H)))

# flehmen: upper lip rolls up and forward about a pivot behind the nostrils
wl = smooth(((P[:, 2] - z_mouth) + 0.002) / 0.012) * smooth((1.60 - P[:, 2]) / 0.035) \
    * smooth((-1.06 - P[:, 1]) / 0.035) * smooth((0.13 - np.abs(P[:, 0])) / 0.04)
cand = {sg: rotate(rotmat((1, 0, 0), sg * 40), LM["lip_pivot"]) for sg in (1, -1)}
tipi = np.where(wl > 0.9)[0]; tipi = tipi[P[tipi, 1].argmin()]
sg = max(cand, key=lambda k: cand[k][tipi, 2])
add("lipCurlUpper", blend(wl, cand[sg]))

# tense mouth: lips pressed toward the seam and corners drawn back
wm = smooth((0.03 - np.abs(P[:, 2] - z_mouth)) / 0.02) * smooth((-1.0 - P[:, 1]) / 0.04) * smooth((0.14 - np.abs(P[:, 0])) / 0.04)
tgt = P.copy(); tgt[:, 2] = z_mouth + (P[:, 2] - z_mouth) * 0.6
tgt[:, 1] += 0.008 * smooth((P[:, 1] + 1.13) / 0.06)       # corners back more than the front
tgt[:, 0] *= 0.97
add("mouthTense", blend(wm, tgt))

# ---------------- write shape keys ----------------
if me.shape_keys is None:
    body.shape_key_add(name="Basis", from_mix=False)
report_keys = {}
for name, tgt in keys.items():
    kb = body.shape_key_add(name=name, from_mix=False)
    kb.data.foreach_set("co", tgt.astype(np.float32).ravel())
    kb.slider_min, kb.slider_max = 0.0, 1.0
    disp = np.linalg.norm(tgt - P, axis=1)
    report_keys[name] = {"verts_moved": int((disp > 1e-5).sum()), "max_disp_m": round(float(disp.max()), 4)}

EMO = {
 "neutral":    {},
 "calm":       {"eyeBlinkL": 0.35, "eyeBlinkR": 0.35, "earBackL": 0.15, "earBackR": 0.15},
 "alert":      {"earForwardL": 1.0, "earForwardR": 1.0, "eyeWideL": 0.8, "eyeWideR": 0.8, "nostrilFlareL": 0.3, "nostrilFlareR": 0.3},
 "fear":       {"earBackL": 0.65, "earBackR": 0.65, "eyeWideL": 1.0, "eyeWideR": 1.0, "nostrilFlareL": 1.0, "nostrilFlareR": 1.0, "mouthTense": 0.5},
 "anger":      {"earBackL": 1.0, "earBackR": 1.0, "mouthTense": 1.0, "nostrilFlareL": 0.5, "nostrilFlareR": 0.5, "eyeBlinkL": 0.25, "eyeBlinkR": 0.25},
 "excitement": {"earForwardL": 0.7, "earForwardR": 0.7, "nostrilFlareL": 0.9, "nostrilFlareR": 0.9, "jawOpen": 0.6, "eyeWideL": 0.5, "eyeWideR": 0.5},
 "pain":       {"earBackL": 0.5, "earBackR": 0.5, "eyeBlinkL": 0.55, "eyeBlinkR": 0.55, "mouthTense": 0.8, "nostrilFlareL": 0.4, "nostrilFlareR": 0.4},
 "curiosity":  {"earForwardL": 0.9, "earFlickR": 0.8, "nostrilFlareL": 0.6, "nostrilFlareR": 0.6, "eyeWideL": 0.3, "eyeWideR": 0.3, "lipCurlUpper": 0.25},
}
json.dump({"asset": "hst_white_horse", "mesh": "HORSE_body", "keys": list(keys), "emotions": EMO,
           "notes": "Weights for relative shape keys on HORSE_body; earFlick and eyeBlink are meant to be animated as short spikes on top of a preset."},
          open(os.path.join(OUT, "horse_emotions.json"), "w"), indent=1)

lm_out = {k: [round(float(x), 4) for x in v] for k, v in LM.items() if not k.startswith("_")}
rep = {"source": IN, "facing": facing, "verts": N, "polys": len(me.polygons),
       "landmarks_m": lm_out, "landmark_method": {
           "ears": "highest vertices in a box beside the plume, base = mean of low ear verts",
           "eyes": "most lateral vertex near seed point (eyes are modelled bumps with painted iris; blink is a lid-like squash, no separate lid geometry)",
           "nostrils": "most lateral vertex near seed point", "mouth": "seam height read from side view; no mouth cavity in mesh",
           "jaw_hinge": "placed by horse anatomy relative to eye and ear base"},
       "mask_counts_w_gt_0.5": {k[1:]: v for k, v in LM.items() if k.startswith("_")},
       "keys": report_keys}
json.dump(rep, open(os.path.join(OUT, "horse_face_report.json"), "w"), indent=1)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "horse_face.blend"), relative_remap=True, compress=True)
print(json.dumps(rep, indent=1))
