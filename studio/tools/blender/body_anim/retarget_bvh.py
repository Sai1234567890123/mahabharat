"""retarget_bvh.py -- mocap retarget + studio cleanup onto a Rigify hero rig (body only).

Pipeline (what a film mocap department does, in order):
  1. Import BVH (bpy.ops.import_anim.bvh), sample the source skeleton in world space at capture rate.
     Bone names: CMU (Hips, LowerBack, Spine, Spine1, Neck, Neck1, Head, LeftShoulder, LeftArm, LeftForeArm,
     LeftHand, LeftUpLeg, LeftLeg, LeftFoot, LeftToeBase, ...) and Mixamo (mixamorig:Hips, Spine, Spine1, Spine2,
     ...; any 'prefix:' is stripped) are both accepted.
  2. Retarget onto the Rigify FK controls + torso. Per bone, world-space "swing then delta":
        R_target(t) = D(t) * C * R_target_rest,  D(t) = A R_src(t) R_src_rest^-1 A^-1
     C swings the target bone's rest direction onto the source rest direction (fixes A-pose vs T-pose), A is
     one yaw that makes the actor face/travel along -Y (production contract). The torso is placed so the
     hero's hip centre follows the source hip centre scaled by the leg-length ratio (hero height scaling).
  3. Bake to a new Action per clip (rotation_quaternion on FK controls, location on torso, IK_FK=1 keyed).
  Cleanup passes (the "cleaned" action; the "raw" action skips them):
  4. Zero-phase 2nd-order Butterworth low-pass (forward-backward biquad, default 7 Hz) on the source world
     quaternions and hip trajectory at capture rate, before resampling to 24 fps.
  5. Ground-plane fix: detect contacts, shift the body so the median contact clearance is 0; no penetration.
  6. Foot lock: contacts from foot height + speed, separately for heel (ankle) and ball (toe joint); the
     planted pivot is pinned (heel pin, then ball pin through heel-off), blended in/out with smoothstep, and the
     FK leg is re-solved with an analytic 2-bone IK that keeps the knee plane. Foot orientation is kept.
  7. Animator layer (--animator-layer): the cleaned mocap goes to an NLA base track and a COMBINE-blend
     active action is created on top, so animators key offsets without touching the mocap bake.
Measurements: foot slide (horizontal travel of the planted pivot during contact frames), penetration, and
hand jitter (mean |second difference|), raw vs cleaned, written to <out>/<asset>_metrics.json.

Run (Blender 5.x as a python module):
  python3 -I retarget_bvh.py --rig /path/arjuna_hero_v4.blend --rig-name ARJUNA_rig \
      --clip walk=/home/claude/mocap_dl/02_01.bvh --clip fight=/home/claude/mocap_dl/14_01.bvh@auto:4 \
      --out /mnt/project-files/body-anim/mocap/ARJUNA_mocap --asset ARJUNA_mocap --render --animator-layer
  A clip spec is name=path[@start_seconds|auto:duration_seconds]; 'auto' picks the most active window.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

FPS = 24

# ---------------------------------------------------------------- name mapping
SRC_CANDIDATES = {
    'hips': ['Hips', 'Pelvis', 'hip', 'pelvis', 'Root'],
    'chest': ['Spine2', 'Spine1', 'Chest', 'chest', 'Spine'],
    'neck': ['Neck', 'neck', 'Neck1'],
    'head': ['Head', 'head'],
}
for _s, _n in (('L', 'Left'), ('R', 'Right')):
    SRC_CANDIDATES.update({
        f'shoulder.{_s}': [f'{_n}Shoulder', f'{_n}Collar'],
        f'upper_arm.{_s}': [f'{_n}Arm', f'{_n}UpArm', f'{_n}Shoulder1'],
        f'forearm.{_s}': [f'{_n}ForeArm', f'{_n}LowArm', f'{_n}Elbow'],
        f'hand.{_s}': [f'{_n}Hand', f'{_n}Wrist'],
        f'thigh.{_s}': [f'{_n}UpLeg', f'{_n}Thigh', f'{_n}Hip'],
        f'shin.{_s}': [f'{_n}Leg', f'{_n}LowLeg', f'{_n}Knee', f'{_n}Shin'],
        f'foot.{_s}': [f'{_n}Foot', f'{_n}Ankle'],
        f'toe.{_s}': [f'{_n}ToeBase', f'{_n}Toe', f'{_n}Toes'],
    })

# target control per logical bone; 'swing' = align rest directions (limbs), else delta only (spine)
TGT = {'hips': ('torso', False), 'chest': ('chest', False), 'neck': ('neck', False), 'head': ('head', False)}
for _s in 'LR':
    TGT.update({f'shoulder.{_s}': (f'shoulder.{_s}', True), f'upper_arm.{_s}': (f'upper_arm_fk.{_s}', True),
                f'forearm.{_s}': (f'forearm_fk.{_s}', True), f'hand.{_s}': (f'hand_fk.{_s}', True),
                f'thigh.{_s}': (f'thigh_fk.{_s}', True), f'shin.{_s}': (f'shin_fk.{_s}', True),
                f'foot.{_s}': (f'foot_fk.{_s}', True), f'toe.{_s}': (f'toe_fk.{_s}', True)})
# evaluation levels: every bone's parent chain only depends on earlier levels -> one depsgraph update per level
LEVELS = [['hips'], ['chest', 'thigh.L', 'thigh.R'],
          ['neck', 'shoulder.L', 'shoulder.R', 'shin.L', 'shin.R'],
          ['head', 'upper_arm.L', 'upper_arm.R', 'foot.L', 'foot.R'],
          ['forearm.L', 'forearm.R', 'toe.L', 'toe.R'], ['hand.L', 'hand.R']]


def norm_name(n):
    n = n.split(':')[-1]
    for p in ('mixamorig_', 'mixamorig1_', 'mixamorig'):
        if n.startswith(p) and len(n) > len(p):
            n = n[len(p):]
    return n


def log(*a):
    print('[retarget]', *a, flush=True)


# ---------------------------------------------------------------- filters
def butter2(fc, fs):
    k = math.tan(math.pi * fc / fs)
    q = math.sqrt(2.0)
    nrm = 1.0 / (1.0 + q * k + k * k)
    b = np.array([k * k * nrm, 2 * k * k * nrm, k * k * nrm])
    a = np.array([1.0, 2 * (k * k - 1) * nrm, (1 - q * k + k * k) * nrm])
    return b, a


def _lfilter(b, a, x):
    y = np.zeros_like(x)
    x1 = x2 = x[0]
    y1 = y2 = x[0]           # start in steady state
    for i in range(len(x)):
        xi = x[i]
        yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        y[i] = yi
        x2, x1, y2, y1 = x1, xi, y1, yi
    return y


def filtfilt(x, fc, fs):
    """Zero-phase Butterworth low-pass along axis 0 (x: [N, ...]); odd-reflection padding at both ends."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    if n < 8 or fc >= fs * 0.45:
        return x.copy()
    b, a = butter2(fc, fs)
    pad = min(n - 1, int(3 * fs / fc))
    head = 2 * x[0] - x[pad:0:-1]
    tail = 2 * x[-1] - x[-2:-pad - 2:-1]
    xp = np.concatenate([head, x, tail], axis=0)
    flat = xp.reshape(xp.shape[0], -1)
    out = np.empty_like(flat)
    for c in range(flat.shape[1]):
        f = _lfilter(b, a, flat[:, c])
        f = _lfilter(b, a, f[::-1])[::-1]
        out[:, c] = f
    return out.reshape(xp.shape)[pad:pad + n]


def quat_continuous(q):
    q = np.array(q, dtype=np.float64)
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    return q


def smoothstep(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- source
class Source:
    def __init__(self, path, scene):
        before = set(bpy.data.objects)
        bpy.ops.import_anim.bvh(filepath=path, axis_forward='-Z', axis_up='Y', rotate_mode='NATIVE',
                                global_scale=1.0, frame_start=1, use_fps_scale=False,
                                update_scene_fps=False, update_scene_duration=False, use_cyclic=False)
        self.obj = [o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE'][0]
        self.path = path
        with open(path) as fh:
            txt = fh.read()
        ft = float(txt.split('Frame Time:')[1].split()[0])
        self.fps = 1.0 / ft
        act = self.obj.animation_data.action
        self.nframes = int(round(act.frame_range[1] - act.frame_range[0])) + 1
        names = {norm_name(b.name): b.name for b in self.obj.pose.bones}
        self.map = {}
        for logical, cands in SRC_CANDIDATES.items():
            for c in cands:
                if c in names:
                    self.map[logical] = names[c]
                    break
        missing = [k for k in TGT if k not in self.map]
        log(f'{os.path.basename(path)}: {self.nframes} frames @ {self.fps:.1f} fps, mapped {len(self.map)}/'
            f'{len(TGT)} bones, missing {missing}')
        mw = self.obj.matrix_world
        self.rest_q, self.rest_dir = {}, {}
        for k, bn in self.map.items():
            b = self.obj.data.bones[bn]
            self.rest_q[k] = (mw @ b.matrix_local).to_quaternion()
            d = mw.to_3x3() @ (b.tail_local - b.head_local)
            self.rest_dir[k] = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
        # sampling is lazy (frame_set on a long BVH is the slow part): sample_range() fills what is needed
        N = self.nframes
        self.q = {k: np.zeros((N, 4)) for k in self.map}
        self.p = {k: np.zeros((N, 3)) for k in self.map}
        self.done = np.zeros(N, bool)
        self.scene = scene
        self.sample_range(0, min(N, 2))
        # T-pose frame 0 (cgspeed CMU conversion) -> skip it
        # (at capture rate consecutive frames are nearly identical, so a big 0->1 jump marks an added T-pose)
        ang = max(abs(Quaternion(self.q[k][1]).rotation_difference(Quaternion(self.q[k][0])).angle - math.pi)
                  for k in self.map)
        ang = math.pi - ang                              # angle mod q/-q sign
        self.first = 1 if ang > math.radians(10) and N > 2 else 0
        log(f'  frame0->1 max joint jump {math.degrees(ang):.1f} deg -> skip T-pose frame: {bool(self.first)}')
        # leg-length based scale source units
        L, R = 'thigh.L', 'foot.L'
        hb = self.obj.data.bones
        self.leg_len = ((mw @ hb[self.map[L]].head_local) - (mw @ hb[self.map[R]].head_local)).length
        self.obj.hide_render = True

    def sample_range(self, lo, hi, step=1):
        t0 = time.time()
        mw = self.obj.matrix_world
        pbs = {k: self.obj.pose.bones[bn] for k, bn in self.map.items()}
        cnt = 0
        for i in range(lo, hi, step):
            if self.done[i]:
                continue
            self.scene.frame_set(1 + i)
            for k, pb in pbs.items():
                M = mw @ pb.matrix
                self.q[k][i] = M.to_quaternion()
                self.p[k][i] = M.translation
            self.done[i] = True
            cnt += 1
        if cnt > 2:
            log(f'  sampled {cnt} source frames in {time.time() - t0:.1f}s')

    def hipc(self):
        return 0.5 * (self.p['thigh.L'] + self.p['thigh.R'])

    def activity_window(self, dur):
        """start frame of the most active `dur`-second window (hand + foot speed), after the T-pose."""
        n = int(dur * self.fps)
        st = max(1, int(self.fps / 12))                 # coarse pass at ~12 Hz is enough to rank windows
        self.sample_range(0, self.nframes, st)
        idx = np.arange(0, self.nframes, st)
        sp = np.zeros(len(idx))
        for k in ('hand.L', 'hand.R', 'foot.L', 'foot.R'):
            if k in self.p:
                sp[1:] += np.linalg.norm(np.diff(self.p[k][idx], axis=0), axis=1)
        sp[idx < self.first + self.fps] = 0
        c = np.concatenate([[0], np.cumsum(sp)])
        w = max(1, n // st)
        best, bi = -1, self.first
        for j in range(0, max(1, len(idx) - w)):
            v = c[j + w] - c[j]
            if v > best:
                best, bi = v, int(idx[j])
        return max(bi, self.first)

    def remove(self):
        bpy.data.objects.remove(self.obj, do_unlink=True)


# ---------------------------------------------------------------- target rig
class Target:
    def __init__(self, rig):
        self.rig = rig
        self.pb = rig.pose.bones
        bones = rig.data.bones
        self.rest_q, self.rest_dir = {}, {}
        for k, (tn, _) in TGT.items():
            b = bones[tn]
            self.rest_q[k] = b.matrix_local.to_quaternion()
            self.rest_dir[k] = (b.tail_local - b.head_local).normalized()
        self.torso_head = bones['torso'].head_local.copy()
        self.hipc_rest = 0.5 * (bones['ORG-thigh.L'].head_local + bones['ORG-thigh.R'].head_local)
        self.ankle_z0 = bones['ORG-foot.L'].head_local.z
        self.ball_z0 = bones['ORG-toe.L'].head_local.z
        self.tip_z0 = bones['ORG-toe.L'].tail_local.z
        self.leg_len = (bones['ORG-thigh.L'].head_local - bones['ORG-foot.L'].head_local).length
        for s in 'LR':
            self.pb[f'upper_arm_parent.{s}']['IK_FK'] = 1.0
            self.pb[f'thigh_parent.{s}']['IK_FK'] = 1.0

    def reset_pose(self):
        for pb in self.pb:
            pb.location = (0, 0, 0)
            if pb.rotation_mode == 'QUATERNION':
                pb.rotation_quaternion = (1, 0, 0, 0)
            else:
                pb.rotation_euler = (0, 0, 0)
            pb.scale = (1, 1, 1)


def retarget_desired(src, tgt, s0, n_out, fc=None):
    """Desired armature-space rotations of each target control (+ torso head location) for n_out 24 fps frames."""
    step = src.fps / FPS
    idx = np.clip(np.round(s0 + np.arange(n_out) * step).astype(int), 0, src.nframes - 1)
    lo, hi = idx[0], idx[-1] + 1
    src.sample_range(lo, hi)
    q = {k: quat_continuous(src.q[k][lo:hi]) for k in src.map}
    hc = src.hipc()[lo:hi]
    if fc:
        q = {k: filtfilt(v, fc, src.fps) for k, v in q.items()}
        q = {k: v / np.linalg.norm(v, axis=1, keepdims=True) for k, v in q.items()}
        hc = filtfilt(hc, fc, src.fps)
    rel = idx - lo
    scale = tgt.leg_len / src.leg_len
    # one yaw A: travel along -Y when the clip travels, else face -Y (character left -> +X)
    mw3 = src.obj.matrix_world.to_3x3()
    disp = (hc[rel[-1]] - hc[rel[0]]) * scale
    if math.hypot(disp[0], disp[1]) > 1.0:
        yaw = math.atan2(-1.0, 0.0) - math.atan2(disp[1], disp[0])
        mode = 'travel'
    else:
        lv = (src.p['thigh.L'][lo:hi] - src.p['thigh.R'][lo:hi]).mean(axis=0)
        yaw = 0.0 - math.atan2(lv[1], lv[0])
        mode = 'facing'
    A = Quaternion((0, 0, 1), yaw)
    Ai = A.inverted()
    C = {}
    for k, (_, swing) in TGT.items():
        if k not in src.map:
            continue
        C[k] = tgt.rest_dir[k].rotation_difference(A @ src.rest_dir[k]) if swing else Quaternion()
    des = {k: [] for k in C}
    torso_loc = []
    hc0 = Vector(hc[rel[0]])
    v0 = tgt.hipc_rest - tgt.torso_head
    for r in rel:
        for k in C:
            D = A @ Quaternion(q[k][r]) @ src.rest_q[k].inverted() @ Ai
            des[k].append(D @ C[k] @ tgt.rest_q[k])
        h = Vector(hc[r])
        d = A @ Vector((h.x - hc0.x, h.y - hc0.y, 0.0)) * scale
        hdes = Vector((tgt.hipc_rest.x + d.x, tgt.hipc_rest.y + d.y, h.z * scale))
        Dt = A @ Quaternion(q['hips'][r]) @ src.rest_q['hips'].inverted() @ Ai
        torso_loc.append(hdes - Dt @ v0)
    info = dict(mode=mode, yaw_deg=round(math.degrees(yaw), 1), scale=round(scale, 5),
                src_frames=[int(idx[0]), int(idx[-1])], filter_hz=fc)
    return {'rot': des, 'torso': torso_loc, 'info': info}


def write_action(scene, tgt, des, name):
    """Convert desired armature-space matrices into control basis values, bake into a new Action."""
    rig = tgt.rig
    vl = bpy.context.view_layer
    ad = rig.animation_data_create()
    ad.action = None
    tgt.reset_pose()
    vl.update()
    n = len(des['torso'])
    basis = {k: [] for k in des['rot']}
    tloc = []
    prev = {}
    for t in range(n):
        for level in LEVELS:
            for k in level:
                if k not in des['rot']:
                    continue
                pb = tgt.pb[TGT[k][0]]
                loc = des['torso'][t] if k == 'hips' else pb.matrix.translation
                M = Matrix.LocRotScale(loc, des['rot'][k][t], Vector((1, 1, 1)))
                L = rig.convert_space(pose_bone=pb, matrix=M, from_space='POSE', to_space='LOCAL')
                qb = L.to_quaternion()
                if k in prev and prev[k].dot(qb) < 0:
                    qb.negate()
                prev[k] = qb
                pb.rotation_quaternion = qb
                basis[k].append(qb.copy())
                if k == 'hips':
                    pb.location = L.translation
                    tloc.append(L.translation.copy())
            vl.update()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    ad.action = act
    tgt.reset_pose()
    for t in range(n):
        f = 1 + t
        for k, arr in basis.items():
            pb = tgt.pb[TGT[k][0]]
            pb.rotation_quaternion = arr[t]
            pb.keyframe_insert('rotation_quaternion', frame=f, group=pb.name)
        tgt.pb['torso'].location = tloc[t]
        tgt.pb['torso'].keyframe_insert('location', frame=f, group='torso')
        if t in (0, n - 1):
            for s in 'LR':
                for b in (f'upper_arm_parent.{s}', f'thigh_parent.{s}'):
                    tgt.pb[b]['IK_FK'] = 1.0
                    tgt.pb[b].keyframe_insert('["IK_FK"]', frame=f, group=b)
    return act


def readback(scene, tgt, act, n):
    rig = tgt.rig
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]
    out = {s: {'hip': [], 'knee': [], 'ankle': [], 'ball': [], 'tip': [], 'hand': []} for s in 'LR'}
    fkq = {s: {'thigh': [], 'shin': []} for s in 'LR'}
    for t in range(n):
        scene.frame_set(1 + t)
        for s in 'LR':
            P = tgt.pb
            o = out[s]
            o['hip'].append(P[f'ORG-thigh.{s}'].head.copy())
            o['knee'].append(P[f'ORG-shin.{s}'].head.copy())
            o['ankle'].append(P[f'ORG-foot.{s}'].head.copy())
            o['ball'].append(P[f'ORG-toe.{s}'].head.copy())
            o['tip'].append(P[f'ORG-toe.{s}'].tail.copy())
            o['hand'].append(P[f'ORG-hand.{s}'].head.copy())
            fkq[s]['thigh'].append(P[f'thigh_fk.{s}'].matrix.to_quaternion())
            fkq[s]['shin'].append(P[f'shin_fk.{s}'].matrix.to_quaternion())
    for s in 'LR':
        for k in out[s]:
            out[s][k] = np.array([tuple(v) for v in out[s][k]])
    return out, fkq


# ---------------------------------------------------------------- contacts, ground, foot lock, metrics
def clearance(tgt, rb, s, off=0.0):
    o = rb[s]
    return np.minimum.reduce([o['ankle'][:, 2] - tgt.ankle_z0, o['ball'][:, 2] - tgt.ball_z0,
                              o['tip'][:, 2] - tgt.tip_z0]) + off


def clean_mask(m, min_len=3, max_gap=1):
    m = m.copy()
    n = len(m)
    i = 0
    while i < n:                       # fill short gaps
        if not m[i]:
            j = i
            while j < n and not m[j]:
                j += 1
            if 0 < i and j < n and j - i <= max_gap:
                m[i:j] = True
            i = j
        else:
            i += 1
    i = 0
    while i < n:                       # drop short islands
        if m[i]:
            j = i
            while j < n and m[j]:
                j += 1
            if j - i < min_len:
                m[i:j] = False
            i = j
        else:
            i += 1
    return m


def detect_contacts(tgt, rb, h_thr=0.045, v_thr=0.55):
    base = np.percentile(np.concatenate([clearance(tgt, rb, s) for s in 'LR']), 5)
    res = {}
    for s in 'LR':
        o = rb[s]
        out = {}
        for key, z0 in (('ankle', tgt.ankle_z0), ('ball', tgt.ball_z0)):
            p = o[key]
            v = np.zeros(len(p))
            v[1:] = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1) * FPS
            v[0] = v[1] if len(v) > 1 else 0
            vs = np.maximum(v, np.concatenate([v[1:], v[-1:]]))  # speed into or out of the frame
            out[key] = clean_mask(((p[:, 2] - z0 - base) < h_thr) & (vs < v_thr))
        res[s] = out
    return res, base


def slide_metrics(rb, contacts):
    """Horizontal travel of the planted pivot (ankle while heel planted, ball while only the toe is planted)."""
    tot, frames, mx = 0.0, 0, 0.0
    per = {}
    for s in 'LR':
        heel, toe = contacts[s]['ankle'], contacts[s]['ball']
        st, sf = 0.0, 0
        for t in range(1, len(heel)):
            if heel[t] and heel[t - 1]:
                key = 'ankle'
            elif toe[t] and toe[t - 1] and not heel[t]:
                key = 'ball'
            else:
                continue
            d = float(np.linalg.norm(rb[s][key][t, :2] - rb[s][key][t - 1, :2]))
            st += d
            sf += 1
            mx = max(mx, d)
        per[s] = dict(slide_cm=round(st * 100, 2), contact_frames=sf)
        tot += st
        frames += sf
    return dict(total_slide_cm=round(tot * 100, 2), contact_frames=frames,
                mean_mm_per_contact_frame=round(tot * 1000 / max(frames, 1), 2),
                max_mm_per_frame=round(mx * 1000, 2), per_foot=per)


def penetration(tgt, rb, off=0.0):
    c = np.concatenate([clearance(tgt, rb, s, off) for s in 'LR'])
    return dict(frames_below_ground=int((c < -0.005).sum()), worst_cm=round(float(min(c.min(), 0)) * 100, 2))


def jitter(rb):
    j = [np.linalg.norm(np.diff(rb[s]['hand'], 2, axis=0), axis=1).mean() for s in 'LR']
    return round(float(np.mean(j)) * 1000, 3)


def two_bone(H, K, A, At):
    l1, l2 = (K - H).length, (A - K).length
    d_vec = At - H
    d = min(max(d_vec.length, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
    u = d_vec.normalized()
    pole = (K - H) - u * (K - H).dot(u)
    if pole.length < 1e-6:
        pole = Vector((0, -1, 0)) - u * u.y * -1
    p = pole.normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    Kn = H + u * a + p * h
    An = H + u * d
    R1 = (K - H).rotation_difference(Kn - H)
    R2 = (R1 @ (A - K)).rotation_difference(An - Kn)
    return R1, R2


def foot_lock(tgt, rb, fkq, des, contacts, off, blend=3):
    """Modify des (in place): torso z += off, leg FK rotations re-solved so planted pivots stay pinned."""
    n = len(des['torso'])
    for t in range(n):
        des['torso'][t] = des['torso'][t] + Vector((0, 0, off))
    stats = {}
    for s in 'LR':
        o = rb[s]
        heel, toe = contacts[s]['ankle'], contacts[s]['ball']
        A = o['ankle'] + [0, 0, off]
        B = o['ball'] + [0, 0, off]
        corr = np.zeros((n, 3))
        locked = np.zeros(n, bool)
        mode_prev, pin = None, None
        tA_prev = None
        for t in range(n):
            if heel[t]:
                if mode_prev != 'heel':
                    pin = A[t].copy() if tA_prev is None else tA_prev.copy()
                    seg = [i for i in range(t, n) if heel[i]]
                    j = t
                    while j < n and heel[j]:
                        j += 1
                    pin[2] = float(np.median(A[t:j, 2]))
                tA = pin.copy()
                mode = 'heel'
            elif toe[t]:
                if mode_prev != 'toe':
                    base = tA_prev if tA_prev is not None else A[t]
                    pin = base + (B[t] - A[t])
                    j = t
                    while j < n and toe[j] and not heel[j]:
                        j += 1
                    zb = float(np.median(B[t:j, 2]))
                    pin[2] = max(zb, tgt.ball_z0)
                tA = pin - (B[t] - A[t])
                mode = 'toe'
            else:
                tA, mode = None, None
            if tA is not None:
                corr[t] = tA - A[t]
                locked[t] = True
            tA_prev = tA if tA is not None else None
            mode_prev = mode
        # blend in / out around locked segments
        full = corr.copy()
        for t in range(n):
            if locked[t]:
                continue
            acc = np.zeros(3)
            for dirn in (-1, 1):
                for dist in range(1, blend + 1):
                    i = t + dirn * dist
                    if 0 <= i < n and locked[i]:
                        acc += corr[i] * smoothstep(1 - dist / (blend + 1))
                        break
            full[t] = acc
        # no penetration anywhere
        c = clearance(tgt, rb, s, off) + full[:, 2]
        full[:, 2] += np.maximum(0.0, -c)
        moved = 0
        for t in range(n):
            if np.linalg.norm(full[t]) < 1e-5:
                continue
            H, K, Aa = Vector(o['hip'][t] + [0, 0, off]), Vector(o['knee'][t] + [0, 0, off]), Vector(A[t])
            R1, R2 = two_bone(H, K, Aa, Aa + Vector(full[t]))
            des['rot'][f'thigh.{s}'][t] = R1 @ fkq[s]['thigh'][t]
            des['rot'][f'shin.{s}'][t] = R2 @ R1 @ fkq[s]['shin'][t]
            moved += 1
        stats[s] = dict(locked_frames=int(locked.sum()), adjusted_frames=moved,
                        max_correction_cm=round(float(np.linalg.norm(full, axis=1).max()) * 100, 2))
    return stats


# ---------------------------------------------------------------- animator layer
def animator_layer(rig, base_act, name):
    ad = rig.animation_data
    ad.action = None
    tr = ad.nla_tracks.new()
    tr.name = 'mocap_base'
    st = tr.strips.new(base_act.name, 1, base_act)
    st.blend_type = 'REPLACE'
    lay = bpy.data.actions.new(name)
    lay.use_fake_user = True
    ad.action = lay
    ad.action_blend_type = 'COMBINE'
    pb = rig.pose.bones['chest']
    pb.rotation_quaternion = (1, 0, 0, 0)
    end = int(base_act.frame_range[1])
    for f in (1, end):
        pb.keyframe_insert('rotation_quaternion', frame=f, group='chest')
    return lay


# ---------------------------------------------------------------- render
def setup_render_scene(scene, rig_a, rig_b, meshes_a):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 1
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = 'PNG'
    try:
        scene.view_settings.view_transform = 'AgX'
    except Exception:
        pass
    world = scene.world or bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.26, 0.27, 0.29, 1)
    bg.inputs[1].default_value = 0.6
    # checker ground so foot slide is readable
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, -2, 0))
    g = bpy.context.active_object
    g.name = 'GROUND_checker'
    m = bpy.data.materials.new('ground_checker')
    m.use_nodes = True
    nt = m.node_tree
    ck = nt.nodes.new('ShaderNodeTexChecker')
    ck.inputs['Scale'].default_value = 40.0          # 1 m squares on a 40 m plane... use 0.5 m below
    ck.inputs['Scale'].default_value = 80.0
    ck.inputs['Color1'].default_value = (0.42, 0.42, 0.42, 1)
    ck.inputs['Color2'].default_value = (0.30, 0.30, 0.31, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['UV'], ck.inputs['Vector'])
    bsdf = nt.nodes.get('Principled BSDF')
    nt.links.new(ck.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.8
    g.data.materials.append(m)
    # 3-point light
    def light(name, typ, loc, rot, energy, size=None):
        ld = bpy.data.lights.new(name, typ)
        ld.energy = energy
        if size and typ == 'AREA':
            ld.size = size
        ob = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = [math.radians(a) for a in rot]
        return ob
    light('KEY', 'SUN', (0, 0, 10), (50, 0, -35), 3.2)
    light('FILL', 'SUN', (0, 0, 10), (65, 0, 40), 0.9)
    light('RIM', 'SUN', (0, 0, 10), (-55, 0, 180), 2.2)
    cam_d = bpy.data.cameras.new('CAM')
    cam_d.lens = 45
    cam = bpy.data.objects.new('CAM', cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def copy_rig(rig, meshes, scene, suffix):
    r2 = rig.copy()
    r2.name = rig.name + suffix
    r2.animation_data_clear()
    scene.collection.objects.link(r2)
    out = []
    for o in meshes:
        o2 = o.copy()
        o2.name = o.name + suffix
        o2.parent = r2
        for md in o2.modifiers:
            if md.type == 'ARMATURE':
                md.object = r2
        scene.collection.objects.link(o2)
        out.append(o2)
    return r2, out


def assign(rig, act):
    ad = rig.animation_data_create()
    ad.action = act
    if act.slots:
        ad.action_slot = act.slots[0]


def key_camera(cam, mids, lens_off):
    m = np.array(mids)
    k = 9
    sm = np.array([m[max(0, i - k):i + k + 1].mean(axis=0) for i in range(len(m))])
    for t, c in enumerate(sm):
        cam.location = (c[0] + lens_off[0], c[1] + lens_off[1], 1.55)
        tgt = Vector((c[0], c[1], 0.9))
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.keyframe_insert('location', frame=1 + t)
        cam.keyframe_insert('rotation_euler', frame=1 + t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rig', default=None)
    ap.add_argument('--rig-name', default=None)
    ap.add_argument('--clip', action='append', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--asset', default='HERO_mocap')
    ap.add_argument('--cutoff', type=float, default=7.0)
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--render-step', type=int, default=2)
    ap.add_argument('--animator-layer', action='store_true')
    ap.add_argument('--max-seconds', type=float, default=4.0)
    ap.add_argument('--render-from', default=None, help='saved demo .blend: render only, no solve')
    args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    os.makedirs(args.out, exist_ok=True)
    if args.render_from:
        args.rig_name = args.rig_name or 'ARJUNA_rig'
        return render_from(args)
    T0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=args.rig)
    scene = bpy.context.scene
    scene.render.fps = FPS
    rig = bpy.data.objects[args.rig_name] if args.rig_name else \
        [o for o in scene.objects if o.type == 'ARMATURE' and 'torso' in o.pose.bones][0]
    meshes = [o for o in scene.objects if o.parent == rig]
    for o in meshes:                                  # keep depsgraph light while solving
        for c in list(o.users_collection):
            c.objects.unlink(o)
    tgt = Target(rig)
    bpy.context.view_layer.update()
    # sanity: FK drives the deform chain
    tgt.pb['upper_arm_fk.L'].rotation_quaternion = Quaternion((1, 0, 0), 0.6)
    bpy.context.view_layer.update()
    err = (tgt.pb['ORG-forearm.L'].head - tgt.pb['forearm_fk.L'].head).length
    log(f'FK->ORG check: {err * 1000:.2f} mm')
    tgt.reset_pose()
    metrics = {'asset': args.asset, 'rig': args.rig, 'clips': {}}
    results = []
    for spec in args.clip:
        name, rest = spec.split('=', 1)
        path, _, win = rest.partition('@')
        src = Source(path, scene)
        if win.startswith('auto'):
            dur = float(win.split(':')[1]) if ':' in win else args.max_seconds
            s0 = src.activity_window(dur)
        elif win:
            s0 = int(float(win.split(':')[0]) * src.fps)
            dur = float(win.split(':')[1]) if ':' in win else args.max_seconds
        else:
            s0 = src.first
            dur = min(args.max_seconds, (src.nframes - s0) / src.fps)
        n = int(dur * FPS)
        n = min(n, int((src.nframes - 1 - s0) / (src.fps / FPS)) + 1)
        log(f'clip {name}: source start {s0}, {n} frames @24')
        # RAW
        t1 = time.time()
        d_raw = retarget_desired(src, tgt, s0, n, fc=None)
        a_raw = write_action(scene, tgt, d_raw, f'mocapraw_{name}')
        rb_raw, _ = readback(scene, tgt, a_raw, n)
        c_raw, base_raw = detect_contacts(tgt, rb_raw)
        # CLEANED: filter -> ground -> foot lock
        d_cl = retarget_desired(src, tgt, s0, n, fc=args.cutoff)
        a_tmp = write_action(scene, tgt, d_cl, f'_tmp_{name}')
        rb_f, fkq = readback(scene, tgt, a_tmp, n)
        c_f, base_f = detect_contacts(tgt, rb_f)
        cl = np.concatenate([clearance(tgt, rb_f, s)[c_f[s]['ankle'] | c_f[s]['ball']] for s in 'LR'])
        off = -float(np.median(cl)) if len(cl) else -float(base_f)
        lock = foot_lock(tgt, rb_f, fkq, d_cl, c_f, off)
        a_cl = write_action(scene, tgt, d_cl, f'mocap_{name}')
        bpy.data.actions.remove(a_tmp)
        rb_cl, _ = readback(scene, tgt, a_cl, n)
        m = {
            'source': path, 'retarget': d_raw['info'], 'frames_24fps': n,
            'ground_offset_cm': round(off * 100, 2), 'foot_lock': lock,
            'slide_raw_own_contacts': slide_metrics(rb_raw, c_raw),
            'slide_raw_on_lock_contacts': slide_metrics(rb_raw, c_f),
            'slide_filtered_only': slide_metrics(rb_f, c_f),
            'slide_cleaned': slide_metrics(rb_cl, c_f),
            'penetration_raw': penetration(tgt, rb_raw), 'penetration_cleaned': penetration(tgt, rb_cl),
            'hand_jitter_mm_raw': jitter(rb_raw), 'hand_jitter_mm_cleaned': jitter(rb_cl),
            'solve_seconds': round(time.time() - t1, 1),
        }
        metrics['clips'][name] = m
        log(json.dumps({k: m[k] for k in ('slide_raw_on_lock_contacts', 'slide_filtered_only', 'slide_cleaned',
                                          'penetration_raw', 'penetration_cleaned', 'hand_jitter_mm_raw',
                                          'hand_jitter_mm_cleaned', 'ground_offset_cm')}))
        mids = [0.5 * (Vector(rb_raw['L']['hip'][t]) + Vector(rb_raw['R']['hip'][t])) for t in range(n)]
        results.append((name, a_raw, a_cl, n, mids))
        src.remove()
    with open(os.path.join(args.out, f'{args.asset}_metrics.json'), 'w') as fh:
        json.dump(metrics, fh, indent=1)
    # relink meshes, second rig for side by side
    for o in meshes:
        scene.collection.objects.link(o)
    rig_raw, meshes_raw = copy_rig(rig, meshes, scene, '_RAW')
    rig_raw.location.x = -SEP
    rig.location.x = SEP
    name0, a_raw0, a_cl0, _, _ = results[0]
    assign(rig_raw, a_raw0)
    if args.animator_layer:
        animator_layer(rig, a_cl0, f'mocap_{name0}_animLayer')
    else:
        assign(rig, a_cl0)
    blend = os.path.join(args.out, f'{args.asset}_demo.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    log(f'saved {blend} ({time.time() - T0:.0f}s)')
    if args.render:
        render_all(scene, rig, rig_raw, results, metrics, args)
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    metrics['total_seconds'] = round(time.time() - T0, 1)
    with open(os.path.join(args.out, f'{args.asset}_metrics.json'), 'w') as fh:
        json.dump(metrics, fh, indent=1)
    log(f'done in {time.time() - T0:.0f}s')


SEP = 0.8


def render_all(scene, rig, rig_raw, results, metrics, args):
    """Side-by-side render (raw left, cleaned right) of every clip, on twos, then ffmpeg + labels."""
    for o in scene.objects:
        for md in getattr(o, 'modifiers', []):
            if md.type == 'SUBSURF':
                md.render_levels = 0           # memory + time: 20 agents share this machine
    ad = rig.animation_data
    saved = (ad.action, ad.action_blend_type, [t.mute for t in ad.nla_tracks])
    for t in ad.nla_tracks:
        t.mute = True
    ad.action_blend_type = 'REPLACE'
    cam = scene.objects.get('CAM') or setup_render_scene(scene, rig, rig_raw, None)
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    segs, renders = [], {}
    for name, a_raw, a_cl, n, mids in results:
        assign(rig_raw, a_raw)
        assign(rig, a_cl)
        if cam.animation_data:
            cam.animation_data_clear()
        key_camera(cam, mids, (-1.6, -5.6))
        fdir = os.path.join(args.out, f'frames_{name}')
        os.makedirs(fdir, exist_ok=True)
        t1 = time.time()
        frames = list(range(1, n + 1, args.render_step))
        for i, f in enumerate(frames):
            out = os.path.join(fdir, f'f_{i:04d}.png')
            if os.path.exists(out) and os.path.getsize(out) > 10000:
                continue                      # resume after an interrupted run
            scene.frame_set(f)
            scene.render.filepath = out
            bpy.ops.render.render(write_still=True)
            if i == 0:
                log(f'first frame {time.time() - t1:.1f}s')
        renders[name] = dict(frames=len(frames), seconds=round(time.time() - t1, 1))
        log(f'rendered {name}: {len(frames)} frames in {time.time() - t1:.0f}s')
        mc = metrics['clips'][name]
        txt = [(f"{args.asset}  -  CMU mocap {os.path.basename(mc['source'])} ({name})", '(w-tw)/2', '8', 17),
               ('RAW retarget', 'w*0.25-tw/2', 'h-30', 17),
               ('CLEANED  filter+ground+foot lock', 'w*0.75-tw/2', 'h-30', 17),
               (f"foot slide {mc['slide_raw_on_lock_contacts']['total_slide_cm']} cm", 'w*0.25-tw/2', 'h-52', 15),
               (f"foot slide {mc['slide_cleaned']['total_slide_cm']} cm", 'w*0.75-tw/2', 'h-52', 15)]
        vf = ','.join(f"drawtext=fontfile={font}:text='{t}':x={x}:y={y}:fontsize={fs}:fontcolor=white:"
                      f"box=1:boxcolor=black@0.45:boxborderw=4" for t, x, y, fs in txt)
        seg = os.path.join(args.out, f'_seg_{name}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS / args.render_step),
                        '-i', os.path.join(fdir, 'f_%04d.png'), '-vf', vf, '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-r', '24', seg], check=True)
        segs.append(seg)
    lst = os.path.join(args.out, '_segs.txt')
    with open(lst, 'w') as fh:
        fh.writelines(f"file '{s}'\n" for s in segs)
    mp4 = os.path.join(args.out, f'{args.asset}_demo.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', mp4], check=True)
    name = results[-1][0]
    fdir = os.path.join(args.out, f'frames_{name}')
    fr = sorted(os.listdir(fdir))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(fdir, fr[len(fr) // 2]),
                    os.path.join(args.out, f'{args.asset}_key.png')], check=True)
    for s_ in segs + [lst]:
        os.remove(s_)
    metrics['renders'] = renders
    ad.action, ad.action_blend_type = saved[0], saved[1]
    for t, m in zip(ad.nla_tracks, saved[2]):
        t.mute = m


def render_from(args):
    """Re-render from a saved <asset>_demo.blend + metrics json (no re-solve)."""
    bpy.ops.wm.open_mainfile(filepath=args.render_from)
    scene = bpy.context.scene
    mpath = os.path.join(args.out, f'{args.asset}_metrics.json')
    metrics = json.load(open(mpath))
    rig = bpy.data.objects[args.rig_name]
    rig_raw = bpy.data.objects[args.rig_name + '_RAW']
    results = []
    for name, mc in metrics['clips'].items():
        a_raw, a_cl = bpy.data.actions[f'mocapraw_{name}'], bpy.data.actions[f'mocap_{name}']
        n = mc['frames_24fps']
        assign(rig_raw, a_raw)
        rig_raw.animation_data.action_blend_type = 'REPLACE'
        mids = []
        for t in range(n):
            scene.frame_set(1 + t)
            P = rig_raw.pose.bones
            mids.append(0.5 * (P['ORG-thigh.L'].head + P['ORG-thigh.R'].head))
        results.append((name, a_raw, a_cl, n, mids))
    render_all(scene, rig, rig_raw, results, metrics, args)
    bpy.ops.wm.save_as_mainfile(filepath=args.render_from, compress=True)
    with open(mpath, 'w') as fh:
        json.dump(metrics, fh, indent=1)


if __name__ == '__main__':
    main()
