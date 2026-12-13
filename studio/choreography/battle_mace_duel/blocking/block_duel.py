"""Pose-to-pose blocking of the S6E22 sc10 mace duel (Bhima vs Duryodhana), 90 s, frames 1-2160 at 24 fps.

Run (headless, Blender 5.3 bpy module):
    python3 studio/choreography/battle_mace_duel/blocking/block_duel.py [--out /mnt/project-files/choreography]

What it does
  1. builds one stand-in armature per character with the Rigify FK control names, reusing
     studio/tools/moves_automation/retarget_freemocap_10moves.build_standin_rig (scaled to 1.98 m / 1.86 m),
     adds proxy capsules parented per bone and a mace parented to hand_fk.R
     (Bhima ~150 cm octagonal steel, Duryodhana ~140 cm round fluted iron);
  2. keys every beat of the shared brief (B1-B6) pose-to-pose: anticipation, contact (with a 3-frame hit-stop),
     recovery; root motion on the 'root' bone (so FBX carries it); legs and arms are solved by two-bone IK
     inside this script and written as plain FK quaternions (Bezier keys); strikes are solved so the mace head
     lands on the target at the contact frame;
  3. checks contact distances, ring radius and floor; writes blocking_report.json next to this script;
  4. saves the .blend, one FBX per character, PIL playblasts (wide + follow) and a few Cycles key stills.

Frame convention (from the brief): frame = round(t * 24), so 45.0 s = frame 1080 (the GUARD handoff).
No blood, no wounds: impacts are shown only by the hit-stop and the body reaction.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "studio" / "tools" / "moves_automation"))

import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import retarget_core as rc  # noqa: E402
import retarget_freemocap_10moves as rfm  # noqa: E402

FPS = 24
F_END = 2160
RING_R = 9.0


def fr(t):
    return max(1, int(round(t * FPS)))


# ----------------------------------------------------------------------------------------------------------------------
# characters
# ----------------------------------------------------------------------------------------------------------------------
CHAR = {
    "B": dict(name="BHIMA", height=1.98, bulk=1.25, mace_len=1.50, grip=0.30, head_r=0.11, octagonal=True,
              color=(0.55, 0.33, 0.16, 1), mace_color=(0.55, 0.56, 0.58, 1), action="BLK_bhima_maceduel",
              drop=0.14, step=0.62),
    "D": dict(name="DURYODHANA", height=1.86, bulk=1.12, mace_len=1.40, grip=0.28, head_r=0.11, octagonal=False,
              color=(0.16, 0.22, 0.42, 1), mace_color=(0.30, 0.28, 0.25, 1), action="BLK_duryodhana_maceduel",
              drop=0.10, step=0.48),
}
for c in CHAR.values():
    c["Lh"] = c["mace_len"] - c["grip"] - c["head_r"]          # grip (hand bone tail) -> mace head centre

ARM_BONES = ("upper_arm_fk", "forearm_fk", "hand_fk")
POSED = ["root", "torso", "hips", "chest", "neck", "head"] + [f"{b}.{s}" for s in "LR" for b in
                                                             ("upper_arm_fk", "forearm_fk", "hand_fk",
                                                              "thigh_fk", "shin_fk", "foot_fk")]


def Rz(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Z")


def Rx(deg):
    return Matrix.Rotation(math.radians(deg), 3, "X")


def Ry(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Y")


def two_bone(A, T, a, b, pole):
    d = T - A
    L = max(min(d.length, a + b - 1e-4), abs(a - b) + 1e-3)
    u = d.normalized()
    ca = (a * a + L * L - b * b) / (2 * a * L)
    sa = math.sqrt(max(0.0, 1 - ca * ca))
    p = pole - u * pole.dot(u)
    p = p.normalized() if p.length > 1e-6 else u.orthogonal().normalized()
    mid = A + u * (a * ca) + p * (a * sa)
    end = A + u * L
    return mid, end, d.length - L          # residual > 0: target out of reach


class Rig:
    """one character: armature + FK solver that turns a pose spec into per-bone basis matrices"""

    def __init__(self, key):
        self.key = key
        self.c = CHAR[key]
        sk = rc.HeroSkeleton().scaled(self.c["height"] / rc.HeroSkeleton().height, name=self.c["name"].lower())
        self.obj = rfm.build_standin_rig(sk, f"{self.c['name']}_rig", with_mesh=False)
        self.bones = self.obj.data.bones
        self.rest = {b.name: b.matrix_local.copy() for b in self.bones}
        self.len = {b.name: b.length for b in self.bones}
        self.order = [b.name for b in self.bones]          # edit order is parent-first
        self.ankle_h = self.rest["foot_fk.L"].translation.z
        self.torso_h = self.rest["torso"].translation.z
        self.hip_h = self.rest["thigh_fk.L"].translation.z
        self.leg = self.len["thigh_fk.L"] + self.len["shin_fk.L"]
        self.keys = []                                     # (frame, basis dict)

    # pose spec -> armature-space matrices -----------------------------------------------------------------------
    def solve(self, s):
        yaw = s["face"] + 90.0                            # rest front is -Y; face = world heading of 'forward' (deg)
        Y = Rz(yaw)
        f = (Y @ Vector((0, -1, 0)))
        lft = (Y @ Vector((1, 0, 0)))
        up = Vector((0, 0, 1))
        base = Vector((s["pos"][0], s["pos"][1], 0.0))
        loc = lambda v: base + f * v[0] + lft * v[1] + up * v[2]         # noqa: E731  local (fwd, left, up)
        dirv = lambda v: (f * v[0] + lft * v[1] + up * v[2]).normalized()  # noqa: E731
        tilt = s.get("tilt", 0.0)                         # rigid fall backwards (deg), legs straight from the feet
        T = Y @ Rx(-tilt)
        C_torso = T @ Rx(s.get("pelvis", 0.0))
        C_chest = T @ Rz(s.get("twist", 0.0)) @ Rx(s.get("lean", 0.0)) @ Ry(s.get("side", 0.0))
        C_head = C_chest @ Rx(s.get("headp", 0.0)) @ Rz(s.get("heady", 0.0))
        if tilt:
            th = math.radians(tilt)
            hipc = base + (up * math.cos(th) - f * math.sin(th)) * (self.leg * 0.98) + up * (self.ankle_h + s.get("lift", 0.0))
            tr = hipc + C_torso @ Vector((0, 0, self.torso_h - self.hip_h)) - Vector((0, 0, self.torso_h))
            tr = Vector((tr.x, tr.y, tr.z))
        else:
            tr = Vector((base.x, base.y, -s.get("drop", 0.0) + s.get("jump", 0.0)))
        P = {}
        rest = self.rest

        def place(n, R=None):
            b = self.bones[n]
            if b.parent is None:
                M = Matrix.Translation(tr) @ Y.to_4x4()
            else:
                pm = P[b.parent.name] @ rest[b.parent.name].inverted() @ rest[n]
                M = pm if R is None else Matrix.Translation(pm.translation) @ R.to_4x4()
            P[n] = M
            return M

        def aim(n, C0, d):
            R0 = C0 @ rest[n].to_3x3()
            y = R0.col[1].normalized()
            return y.rotation_difference(d).to_matrix() @ R0

        targets = {}
        for n in self.order:
            b = self.bones[n]
            if n == "root":
                place(n)
            elif n in ("torso", "hips"):
                place(n, C_torso @ rest[n].to_3x3())
            elif n == "chest":
                place(n, C_chest @ rest[n].to_3x3())
            elif n == "neck":
                place(n, C_chest @ rest[n].to_3x3())
            elif n == "head":
                place(n, C_head @ rest[n].to_3x3())
            elif n.startswith("thigh_fk"):
                S = n[-1]
                hip = (P["hips"] @ rest["hips"].inverted() @ rest[n]).translation
                if tilt:
                    legd = -(up * math.cos(math.radians(tilt)) - f * math.sin(math.radians(tilt)))
                    spread = lft * (0.06 if S == "L" else -0.06)
                    knee = hip + (legd + spread).normalized() * self.len[n]
                    ank = knee + (legd + spread * 1.5 + up * s.get("kneebend", 0.0)).normalized() * self.len[f"shin_fk.{S}"]
                else:
                    ft = s["feet"][0 if S == "L" else 1]
                    A = loc((ft[0], ft[1], self.ankle_h + ft[2]))
                    pole = f + lft * (0.25 if S == "L" else -0.25) + (f * ft[3] if len(ft) > 3 else Vector())
                    knee, ank, _ = two_bone(hip, A, self.len[n], self.len[f"shin_fk.{S}"], pole)
                targets[S] = (knee, ank)
                place(n, aim(n, Y, (knee - hip).normalized()))
            elif n.startswith("shin_fk"):
                S = n[-1]
                knee, ank = targets[S]
                place(n, aim(n, Y, (ank - knee).normalized()))
            elif n.startswith("foot_fk"):
                ft = s.get("feet", [(0, 0, 0)] * 2)[0 if n[-1] == "L" else 1]
                fy = ft[4] if len(ft) > 4 else 0.0           # toe-out / foot heading offset
                place(n, T @ Rz(fy) @ rest[n].to_3x3() if tilt else Y @ Rz(fy) @ rest[n].to_3x3())
            elif n.startswith("upper_arm_fk"):
                S = n[-1]
                sh = (P[b.parent.name] @ rest[b.parent.name].inverted() @ rest[n]).translation
                m = s["_m"] if "_m" in s else dirv(s["m"])
                if S == "R":
                    RH = s["_rh"] if "_rh" in s else loc(s["rh"])
                    hd = m
                else:
                    if s.get("lh") is None:
                        RH = (s["_rh"] if "_rh" in s else loc(s["rh"])) - m * 0.20
                        hd = m
                    else:
                        RH = loc(s["lh"][0])
                        hd = dirv(s["lh"][1])
                W = RH - hd * self.len[f"hand_fk.{S}"]
                out = lft * (1 if S == "L" else -1)
                pole = out * 0.6 - up * 0.7 - f * 0.2
                el, wr, res = two_bone(sh, W, self.len[n], self.len[f"forearm_fk.{S}"], pole)
                targets["arm" + S] = (el, wr, hd, res)
                place(n, aim(n, C_chest, (el - sh).normalized()))
            elif n.startswith("forearm_fk"):
                el, wr, hd, _ = targets["arm" + n[-1]]
                place(n, aim(n, C_chest, (wr - el).normalized()))
            elif n.startswith("hand_fk"):
                hd = targets["arm" + n[-1]][2]
                place(n, aim(n, C_chest, hd))
            else:
                place(n)
        self._targets = targets
        return P

    def basis(self, P):
        out = {}
        for n in POSED:
            b = self.bones[n]
            if b.parent is None:
                B = self.rest[n].inverted() @ P[n]
            else:
                p = b.parent.name
                B = (self.rest[p].inverted() @ self.rest[n]).inverted() @ P[p].inverted() @ P[n]
            out[n] = (B.to_translation(), B.to_quaternion())
        return out

    # helpers on solved poses ----------------------------------------------------------------------------------
    def mace_head(self, P):
        M = P["hand_fk.R"] @ Matrix.Translation((0, self.len["hand_fk.R"], 0))
        return (M @ Vector((0, self.c["Lh"], 0))), M

    def point(self, P, kind):
        """target points on this body (world): head, forehead, chest, flank_L, flank_R, shoulder"""
        head = P["head"] @ Vector((0, 0.11, 0))
        C = P["chest"].to_3x3()
        fwd = C @ (self.rest["chest"].to_3x3().inverted() @ Vector((0, -1, 0)))
        lft = C @ (self.rest["chest"].to_3x3().inverted() @ Vector((1, 0, 0)))
        upc = C @ (self.rest["chest"].to_3x3().inverted() @ Vector((0, 0, 1)))
        ch = P["chest"].translation
        k = self.c["bulk"]
        return {"head": head + upc * 0.10, "forehead": head + fwd * 0.10 + upc * 0.04,
                "chest": ch + upc * 0.17 + fwd * 0.13 * k, "flank_L": ch + lft * 0.17 * k + upc * 0.02,
                "flank_R": ch - lft * 0.17 * k + upc * 0.02, "shoulder": ch + upc * 0.25 - lft * 0.16}[kind]

    def strike(self, s, T, m_local=None, back=0.10, reach=0.97):
        """extended-arm strike: move the root along its facing line until shoulder -> hand -> mace head lie on one
        line that ends 'back' metres short of the target point T (mace head centre; the head radius closes it)"""
        yaw = s["face"] + 90.0
        f = Rz(yaw) @ Vector((0, -1, 0))
        Th = Vector((T.x, T.y, 0.0))
        H = T - (Th - Vector((s["pos"][0], s["pos"][1], 0))).normalized() * back
        arm = (self.len["upper_arm_fk.R"] + self.len["forearm_fk.R"]) * reach
        full = arm + self.len["hand_fk.R"] + self.c["Lh"]

        def sh_at(D):
            q = dict(s, pos=tuple((Th - f * D)[:2]))
            return self.solve(q)["upper_arm_fk.R"].translation

        err = lambda D: (H - sh_at(D)).length - full          # noqa: E731
        D0, Dv = None, 4.0
        while Dv > 0.0:
            if err(Dv) <= 0:
                D0 = Dv
                break
            Dv -= 0.05
        D0 = 0.8 if D0 is None else D0
        lo, hi = D0, D0 + 0.05
        for _ in range(25):
            mid = 0.5 * (lo + hi)
            if err(mid) > 0:
                hi = mid
            else:
                lo = mid
        S = sh_at(lo)
        u = (H - S).normalized()
        s = dict(s, pos=tuple((Th - f * lo)[:2]), _m=u, _rh=S + u * (arm + self.len["hand_fk.R"]))
        return s

    def add_key(self, t, s):
        P = self.solve(s)
        self.keys.append((fr(t), self.basis(P), s, P))
        return P


def face_to(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ----------------------------------------------------------------------------------------------------------------------
# pose library (local frame: fwd, left, up in metres; feet = (fwd, left, lift[, knee-forward, toe-yaw]))
# ----------------------------------------------------------------------------------------------------------------------
def P_(key, pos, face, kind, **kw):
    c = CHAR[key]
    hgt = c["height"]
    s = dict(pos=tuple(pos), face=face, drop=c["drop"], feet=[(0.26, 0.17, 0), (-0.22, -0.17, 0)],
             lean=8, twist=0, headp=-6)
    k = hgt / 1.86
    if kind == "guard":        # mace two-handed, head up by the right shoulder, knees bent, weight centred
        s.update(rh=(0.24, -0.16, 1.12 * k), m=(-0.25, -0.18, 1.0), twist=-12)
    elif kind == "shoulder":   # walking, mace resting on the right shoulder
        s.update(rh=(0.18, -0.22, 1.20 * k), m=(-0.7, -0.05, 0.6), lh=((0.12, 0.25, 0.95 * k), (0, 0, -1)),
                 drop=c["drop"] * 0.5, lean=4, feet=[(0.10, 0.16, 0), (-0.08, -0.16, 0)])
    elif kind == "charge":     # bull-like: low, mace forward-up, chest forward
        s.update(rh=(0.38, -0.10, 1.15 * k), m=(0.35, -0.1, 1.0), lean=22, drop=c["drop"] * 1.6, headp=-18,
                 feet=[(0.45, 0.16, 0), (-0.40, -0.16, 0.05)])
    elif kind == "windup_hi":  # overhead anticipation, mace behind the head
        s.update(rh=(-0.02, -0.10, 1.80 * k), m=(-0.75, -0.1, 0.55), lean=-10, twist=-25, headp=-12,
                 feet=[(0.30, 0.18, 0), (-0.30, -0.18, 0)], drop=c["drop"] * 1.3)
    elif kind == "windup_side":  # side anticipation, mace wound back to the right
        s.update(rh=(-0.05, -0.38, 1.25 * k), m=(-0.6, -0.6, 0.45), lean=4, twist=-45,
                 feet=[(0.30, 0.20, 0), (-0.30, -0.20, 0)], drop=c["drop"] * 1.3)
    elif kind == "strike_hi":  # placeholder, real hand comes from Rig.strike
        s.update(rh=(0.6, -0.05, 1.5 * k), m=(0.85, 0.05, -0.45), lean=24, twist=10, headp=-10,
                 feet=[(0.42, 0.18, 0), (-0.38, -0.18, 0)], drop=c["drop"] * 1.5)
    elif kind == "strike_side":
        s.update(rh=(0.55, 0.1, 1.2 * k), m=(0.45, 0.85, -0.1), lean=14, twist=30,
                 feet=[(0.42, 0.20, 0), (-0.36, -0.20, 0)], drop=c["drop"] * 1.5)
    elif kind == "follow":     # recovery after a swing
        s.update(rh=(0.45, 0.20, 0.85 * k), m=(0.6, 0.45, -0.6), lean=28, twist=25, headp=-4,
                 feet=[(0.45, 0.18, 0), (-0.38, -0.18, 0)], drop=c["drop"] * 1.7)
    elif kind == "recoil":     # thrown back by an impact / clash
        s.update(rh=(0.22, -0.20, 1.30 * k), m=(-0.4, -0.3, 1.0), lean=-14, twist=-10, headp=12,
                 feet=[(0.10, 0.20, 0), (-0.45, -0.18, 0)], drop=c["drop"] * 1.2)
    elif kind == "stand":      # planted, mace low in both hands (Bhima takes the head blow)
        s.update(rh=(0.28, -0.12, 0.92 * k), m=(0.35, 0.2, -1.0), lean=2, twist=0, headp=-2,
                 feet=[(0.20, 0.22, 0), (-0.20, -0.22, 0)], drop=c["drop"] * 0.9)
    elif kind == "hurl_wind":
        s.update(rh=(-0.20, -0.15, 1.70 * k), m=(-0.8, -0.05, 0.4), lean=-14, twist=-30,
                 feet=[(0.40, 0.18, 0), (-0.40, -0.18, 0)], drop=c["drop"] * 1.3, headp=-14)
    elif kind == "hurl_release":
        s.update(rh=(0.55, -0.02, 1.62 * k), m=(0.9, 0.0, 0.35), lean=26, twist=8, headp=-14,
                 feet=[(0.50, 0.18, 0), (-0.40, -0.18, 0.06)], drop=c["drop"] * 1.5)
    elif kind == "empty_follow":
        s.update(rh=(0.45, -0.25, 1.0 * k), m=(0.3, 0.0, -1.0), lh=((0.45, 0.25, 1.0 * k), (0.3, 0, -1)),
                 lean=30, twist=0, feet=[(0.55, 0.18, 0), (-0.40, -0.18, 0)], drop=c["drop"] * 1.7)
    elif kind == "stupefied":  # empty hands, arms hanging, head bowed, weight back
        s.update(rh=(0.05, -0.36, 0.80 * k), m=(0.0, -0.2, -1.0), lh=((0.05, 0.36, 0.80 * k), (0, 0.2, -1)),
                 lean=-6, headp=22, twist=0, feet=[(0.05, 0.22, 0), (-0.25, -0.20, 0)], drop=c["drop"] * 0.6)
    elif kind == "crouch":     # gather before the Kausika jump
        s.update(rh=(0.25, -0.15, 0.95 * k), m=(-0.2, -0.2, 1.0), lean=20, twist=-10,
                 feet=[(0.22, 0.22, 0), (-0.22, -0.22, 0)], drop=0.36 * k)
    elif kind == "kneel":      # to his knees, mace planted
        s.update(rh=(0.40, -0.20, 0.62 * k), m=(0.2, 0.0, -1.0), lean=18, headp=18, twist=5,
                 feet=[(0.35, 0.20, 0, 0.0), (-0.55, -0.18, 0.03, 0.0)], drop=0.46 * k)
    elif kind == "roar":       # mace raised high, chest open (no wounds, no gore)
        s.update(rh=(0.10, -0.12, 2.05 * k), m=(0.1, 0.05, 1.0), lean=-12, headp=-25, twist=0,
                 feet=[(0.25, 0.26, 0), (-0.25, -0.26, 0)], drop=c["drop"])
    elif kind == "lying":      # on his back, legs toward 'forward'
        s.update(tilt=86, lift=0.10, rh=(-1.05 * k, -0.62, 0.16), m=(0.3, -0.9, 0.0),
                 lh=((-1.05 * k, 0.62, 0.16), (0.2, 0.9, 0)), lean=0, headp=0, kneebend=0.25)
    elif kind == "sit":        # sitting up from the ground
        s.update(tilt=70, lift=0.05, lean=55, rh=(-0.15, -0.55, 0.35), m=(0.6, -0.6, -0.2),
                 lh=((-0.10, 0.45, 0.30), (0.2, 0.6, -0.6)), headp=10, kneebend=0.6)
    elif kind == "wipe":       # sitting, left hand wipes the face (no blood)
        s.update(tilt=70, lift=0.05, lean=60, rh=(-0.15, -0.55, 0.35), m=(0.6, -0.6, -0.2),
                 lh=((-0.12, 0.05, 1.05 * k * 0.72), (0.0, -0.4, 1.0)), headp=-5, kneebend=0.6)
    elif kind == "pickup":     # bending to the mace on the ground
        s.update(lean=55, headp=10, drop=0.32 * k, lh=((0.62, 0.05, 0.25), (0.6, -0.3, -0.8)),
                 feet=[(0.30, 0.22, 0), (-0.30, -0.22, 0)])
    elif kind == "fall":       # rigid tilt (filled in by caller)
        s.update(rh=(-0.1, -0.5, 1.3 * k), m=(0.2, -0.6, 0.7), lh=((-0.1, 0.5, 1.3 * k), (0, 0.6, 0.7)),
                 lean=-5, headp=-8, kneebend=0.05)
    s.update(kw)
    return s


def walk(key, t0, t1, p0, p1, kind, face=None, face_pt=None):
    """intermediate stepping keys between two positions: alternate feet, pelvis bob (blocking, not a walk cycle)"""
    c = CHAR[key]
    n = max(1, int((t1 - t0) / c["step"]))
    out = []
    for i in range(1, n):
        u = i / n
        t = t0 + (t1 - t0) * u
        p = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        fc = face if face is not None else face_to(p, face_pt(t) if callable(face_pt) else face_pt)
        st = 0.30 if kind == "charge" else 0.20
        L, R = (st, 0, 0.0), (-st, 0, 0.0)
        if i % 2:
            L, R = R, L
        fe = [(L[0], 0.17, 0), (R[0], -0.17, 0)]
        out.append((t, P_(key, p, fc, kind, feet=fe, drop=c["drop"] * (1.2 if kind != "charge" else 1.8))))
    return out


# ----------------------------------------------------------------------------------------------------------------------
# the plan
# ----------------------------------------------------------------------------------------------------------------------
HAND_B = (-1.75, 0.0)
HAND_D = (1.75, 0.0)
CB, CD, RM = (-2.7, 0.0), (2.7, 0.0), 1.0     # mandala centres (left/right) and radius


def mandala(key, t, t0=15.0, t1=28.0):
    """Bhima counter-clockwise round the left mandala, Duryodhana clockwise round the right (mirror images)"""
    u = (t - t0) / (t1 - t0)
    a = math.pi + 2 * math.pi * u
    r = RM * (1.0 - 0.25 * math.sin(4 * math.pi * u))      # advancing / receding
    if key == "B":
        return (CB[0] + r * math.cos(a), CB[1] + r * math.sin(a))
    return (CD[0] - r * math.cos(a), CD[1] + r * math.sin(a))


HITS = []   # filled by build(): dict(t, attacker, target, ...)
MACE_FREE = []  # Bhima's thrown mace path: (t, loc, rot_euler)


def build(B: Rig, D: Rig, moves=None):
    kB, kD = [], []

    def add(lst, t, s):
        lst.append((t, s))

    # ---------------- B1 0-15 s: approach, bull charge, clash 9.0, recoil ----------------
    add(kB, 0.0, P_("B", (-7.6, 0.0), 0, "shoulder"))
    add(kD, 0.0, P_("D", (7.6, 0.0), 180, "shoulder"))
    for t, s in walk("B", 0.0, 5.0, (-7.6, 0), (-5.2, 0), "shoulder", face=0):
        add(kB, t, s)
    for t, s in walk("D", 0.0, 5.0, (7.6, 0), (5.0, 0), "shoulder", face=180):
        add(kD, t, s)
    add(kB, 5.0, P_("B", (-5.2, 0.0), 0, "guard", drop=0.24))         # gather, paw the ground
    add(kD, 5.0, P_("D", (5.0, 0.0), 180, "guard", drop=0.18))
    add(kB, 5.8, P_("B", (-5.0, 0.0), 0, "charge"))
    add(kD, 5.6, P_("D", (4.8, 0.0), 180, "charge"))
    for t, s in walk("B", 5.8, 8.3, (-5.0, 0), (-1.6, 0), "charge", face=0):
        add(kB, t, s)
    for t, s in walk("D", 5.6, 8.4, (4.8, 0), (1.5, 0), "charge", face=180):
        add(kD, t, s)
    add(kB, 8.3, P_("B", (-1.6, 0.0), 0, "windup_hi"))
    add(kD, 8.45, P_("D", (1.5, 0.0), 180, "windup_hi"))
    C = Vector((0.0, 0.0, 2.05))                                         # the clash point, overhead between them
    sB = B.strike(P_("B", (-1.2, 0), 0, "strike_hi"), C - Vector((0.11, 0, 0)), (0.8, 0.0, 0.25), back=0.0, reach=0.9)
    sD = D.strike(P_("D", (1.2, 0), 180, "strike_hi"), C + Vector((0.11, 0, 0)), (0.8, 0.0, 0.25), back=0.0, reach=0.9)
    add(kB, 9.0, sB); add(kB, 9.125, sB)
    add(kD, 9.0, sD); add(kD, 9.125, sD)
    HITS.append(dict(t=9.0, label="B1 first clash (thunderclap, sparks)", attacker="B", target="mace_D"))
    add(kB, 9.7, P_("B", (sB["pos"][0] - 0.9, 0.0), 0, "recoil"))
    add(kD, 9.6, P_("D", (sD["pos"][0] + 1.0, 0.0), 180, "recoil"))
    add(kB, 11.0, P_("B", (-3.0, 0.0), 0, "guard"))
    add(kD, 10.8, P_("D", (3.1, 0.0), 180, "guard"))
    add(kB, 13.5, P_("B", (-3.5, 0.2), face_to((-3.5, .2), (3.6, -.2)), "guard"))
    add(kD, 13.5, P_("D", (3.6, -0.2), face_to((3.6, -.2), (-3.5, .2)), "guard"))
    add(kB, 15.0, P_("B", mandala("B", 15.0), 0, "guard"))
    add(kD, 15.0, P_("D", mandala("D", 15.0), 180, "guard"))

    # ---------------- B2 15-30 s: mandalas, feints ----------------
    t = 15.0
    feints = {19.0: "B", 24.0: "D", 26.5: "B"}
    while t < 28.0 - 1e-6:
        t += 0.5
        pb, pd = mandala("B", t), mandala("D", t)
        st = int(t * 2) % 2
        feB = [(0.30, 0.17, 0), (-0.10, -0.17, 0)] if st else [(0.10, 0.17, 0), (-0.30, -0.17, 0)]
        feD = [(0.25, 0.17, 0), (-0.12, -0.17, 0)] if not st else [(0.12, 0.17, 0), (-0.25, -0.17, 0)]
        who = feints.get(t)
        add(kB, t, P_("B", pb, face_to(pb, pd), "windup_side" if who == "B" else "guard", feet=feB))
        add(kD, t, P_("D", pd, face_to(pd, pb), "windup_hi" if who == "D" else "guard", feet=feD))
    add(kB, 29.0, P_("B", (-2.6, 0.3), face_to((-2.6, .3), (2.5, -.3)), "guard"))
    add(kD, 29.0, P_("D", (2.5, -0.3), face_to((2.5, -.3), (-2.6, .3)), "guard"))
    add(kB, 30.0, P_("B", (-2.3, 0.0), 0, "guard"))
    add(kD, 30.0, P_("D", (2.3, 0.0), 180, "guard"))

    # ---------------- B3 30-45 s: Duryodhana's head strike at 38.0; Bhima does not move ----------------
    add(kD, 32.0, P_("D", (1.9, 0.5), face_to((1.9, .5), (-2.0, 0)), "guard"))
    add(kD, 33.4, P_("D", (1.6, 0.4), face_to((1.6, .4), (-2.0, 0)), "windup_side"))   # feint
    add(kD, 34.2, P_("D", (2.1, 0.3), face_to((2.1, .3), (-2.0, 0)), "guard"))
    add(kB, 33.0, P_("B", (-2.0, 0.0), 0, "guard"))
    add(kB, 35.5, P_("B", (-2.0, 0.0), 0, "stand"))       # Bhima plants himself
    add(kB, 38.0, P_("B", (-2.0, 0.0), 0, "stand"))
    add(kB, 38.125, P_("B", (-2.0, 0.0), 0, "stand"))
    add(kB, 40.0, P_("B", (-2.0, 0.0), 0, "stand", headp=-4))
    add(kD, 36.2, P_("D", (1.0, 0.1), 180, "guard"))
    add(kD, 37.3, P_("D", (0.3, 0.0), 180, "windup_hi"))
    Pb = B.solve(kB[-3][1])                               # Bhima's pose at 38.0
    sD = D.strike(P_("D", (0.0, 0), 180, "strike_hi"), B.point(Pb, "head"), (0.8, 0.0, -0.55))
    add(kD, 38.0, sD); add(kD, 38.125, sD)
    HITS.append(dict(t=38.0, label="B3 Duryodhana strikes Bhima's head", attacker="D", defender="B", target="head"))
    add(kD, 38.7, P_("D", (sD["pos"][0] + 0.5, 0.1), 180, "recoil"))   # the mace rebounds; Bhima stands
    add(kD, 40.5, P_("D", (2.4, 0.3), face_to((2.4, .3), (-2, 0)), "guard"))
    add(kD, 42.5, P_("D", (2.1, 0.1), face_to((2.1, .1), (-1.9, 0)), "guard"))
    add(kB, 42.0, P_("B", (-2.0, 0.0), 0, "guard"))
    add(kB, 44.0, P_("B", (-1.8, 0.0), 0, "guard"))
    add(kD, 44.0, P_("D", (1.8, 0.0), 180, "guard"))
    gB, gD = P_("B", HAND_B, 0, "guard"), P_("D", HAND_D, 180, "guard")  # 45.0 s HANDOFF
    add(kB, 45.0, gB); add(kD, 45.0, gD)

    # ---------------- B4 45-60 s: hurl 50.0, Kausika jump 51.0, chest strike 53.5, stupefied ----------------
    add(kB, 46.5, P_("B", (-1.9, -0.3), face_to((-1.9, -.3), (1.75, 0)), "guard"))
    add(kD, 46.5, P_("D", (1.75, 0.2), face_to((1.75, .2), (-1.9, -.3)), "guard"))
    add(kB, 48.0, P_("B", (-2.0, 0.0), 0, "guard"))
    add(kD, 48.0, P_("D", (1.75, 0.0), 180, "guard"))
    add(kB, 49.2, P_("B", (-2.1, 0.0), 0, "hurl_wind"))
    rel = P_("B", (-1.85, 0.0), 0, "hurl_release")
    add(kB, 50.0, rel)
    add(kB, 50.6, P_("B", (-1.4, 0.0), 0, "empty_follow"))
    add(kD, 49.8, P_("D", (1.75, 0.0), 180, "guard"))
    add(kD, 50.55, P_("D", (1.75, 0.0), 180, "crouch"))
    add(kD, 51.0, P_("D", (1.65, 0.9), 180, "crouch", jump=0.40, drop=0.12, feet=[(0.1, 0.2, 0.15), (-0.1, -0.2, 0.15)]))
    add(kD, 51.4, P_("D", (1.6, 1.6), 200, "crouch"))
    add(kD, 52.0, P_("D", (1.2, 1.4), face_to((1.2, 1.4), (-1.0, 0.1)), "guard"))
    add(kD, 52.8, P_("D", (0.6, 1.0), face_to((0.6, 1.0), (-1.0, 0.1)), "windup_hi"))
    sb = P_("B", (-1.0, 0.1), face_to((-1.0, 0.1), (0.3, 0.8)), "stupefied", headp=0, lean=0)
    add(kB, 52.0, P_("B", (-1.2, 0.0), 10, "stupefied", headp=-10, lean=0))
    add(kB, 53.5, sb)
    Pb = B.solve(sb)
    T = B.point(Pb, "chest")
    sD = D.strike(P_("D", (0.3, 0.8), face_to((0.3, 0.8), tuple(T[:2])), "strike_hi"), T, (0.9, 0.0, -0.25))
    add(kD, 53.5, sD); add(kD, 53.625, sD)
    add(kB, 53.625, sb)
    HITS.append(dict(t=53.5, label="B4 Duryodhana strikes Bhima's chest", attacker="D", defender="B", target="chest"))
    add(kB, 54.4, P_("B", (-1.5, -0.2), sb["face"], "stupefied", lean=-10, headp=26))
    add(kD, 54.4, P_("D", (sD["pos"][0] + 0.3, sD["pos"][1] + 0.3), sD["face"], "follow"))
    add(kB, 56.0, P_("B", (-1.4, -0.3), sb["face"], "stupefied", headp=20))
    add(kD, 56.0, P_("D", (0.2, 1.9), face_to((0.2, 1.9), (-1.4, -.3)), "guard"))
    # the thrown mace: from the hand at release, over Duryodhana's old place, to the ground
    Prel = B.solve(rel)
    h0, M0 = B.mace_head(Prel)
    g0 = M0.translation
    land = Vector((3.0, -1.1, 0.12))
    MACE_FREE.extend([(50.0, g0.copy(), M0.to_euler()),
                      (50.5, Vector((1.0, -0.3, 2.0)), M0.to_euler()),
                      (50.9, Vector((2.3, -0.7, 1.0)), Matrix.Rotation(math.radians(-150), 3, "Y").to_euler()),
                      (51.3, land + Vector((0.2, -0.05, 0.0)), (math.radians(0), math.radians(-90), math.radians(-20))),
                      (51.8, land, (math.radians(0), math.radians(-90), math.radians(-30)))])
    # Bhima walks to the mace and takes it up at 58.5
    mrot = Matrix.Rotation(math.radians(-30), 3, "Z") @ Matrix.Rotation(math.radians(-90), 3, "Y")
    mdir = (mrot @ Vector((0, 1, 0))).normalized()
    gripw = land
    pk_pos = (gripw.x - 0.75, gripw.y + 0.15)
    for t, s in walk("B", 56.0, 58.0, (-1.4, -0.3), pk_pos, "guard", face_pt=(3.0, -1.1)):
        s.update(P_("B", s["pos"], s["face"], "stupefied", feet=s["feet"], headp=0, lean=4))
        add(kB, t, s)
    pk = P_("B", pk_pos, face_to(pk_pos, (3.0, -1.1)), "pickup", _rh=gripw, _m=mdir)
    add(kB, 58.0, dict(pk, _rh=gripw + Vector((0, 0, 0.12))))
    add(kB, 58.5, pk)
    MACE_FREE.append((58.5, land, (math.radians(0), math.radians(-90), math.radians(-30))))
    add(kD, 58.5, P_("D", (-0.3, 1.6), face_to((-0.3, 1.6), pk_pos), "guard"))
    bpos60 = (pk_pos[0] - 0.4, pk_pos[1] - 0.2)
    add(kB, 60.0, P_("B", bpos60, face_to(bpos60, (-0.3, 1.6)), "guard"))
    add(kD, 60.0, P_("D", (-0.3, 1.6), face_to((-0.3, 1.6), bpos60), "guard"))

    # ---------------- B5 60-75 s: flank 63.0, knees, forehead 68.0, sala-tree fall 71.5, rises 74 ----------------
    dpos = (-0.3, 1.6)
    add(kB, 61.6, P_("B", (1.2, -0.5), face_to((1.2, -.5), dpos), "guard"))
    add(kB, 62.4, P_("B", (1.0, -0.3), face_to((1.0, -.3), dpos), "windup_side"))
    add(kD, 62.0, P_("D", dpos, face_to(dpos, (1.0, -.3)), "guard"))
    sd = P_("D", dpos, face_to(dpos, (0.9, -0.2)), "windup_hi", lean=0)  # Duryodhana opens up (raised mace)
    add(kD, 63.0, sd); add(kD, 63.125, sd)
    Pd = D.solve(sd)
    T = D.point(Pd, "flank_L")
    sB = B.strike(P_("B", (0.9, -0.2), face_to((0.9, -.2), tuple(T[:2])), "strike_side"), T, (0.45, 0.85, -0.1))
    add(kB, 63.0, sB); add(kB, 63.125, sB)
    HITS.append(dict(t=63.0, label="B5 Bhima strikes Duryodhana's flank", attacker="B", defender="D", target="flank_L"))
    add(kB, 63.9, P_("B", sB["pos"], sB["face"], "follow"))
    add(kD, 63.9, P_("D", (dpos[0] - 0.2, dpos[1] + 0.25), sd["face"], "kneel"))
    add(kD, 65.6, P_("D", (dpos[0] - 0.2, dpos[1] + 0.25), sd["face"], "kneel", headp=-5))
    add(kB, 65.0, P_("B", (0.9, -0.4), face_to((0.9, -.4), dpos), "guard"))
    add(kB, 67.0, P_("B", (0.8, -0.3), face_to((0.8, -.3), dpos), "guard"))
    dk = (dpos[0] - 0.2, dpos[1] + 0.25)
    add(kD, 66.6, P_("D", dk, face_to(dk, (0.8, -0.3)), "guard", drop=0.25))
    add(kD, 67.4, P_("D", (dk[0] + 0.2, dk[1] - 0.2), face_to(dk, (0.8, -0.3)), "windup_hi"))
    sb = P_("B", (0.8, -0.3), face_to((0.8, -.3), dk), "guard")
    add(kB, 68.0, sb); add(kB, 68.125, sb)
    Pb = B.solve(sb)
    T = B.point(Pb, "forehead")
    sD = D.strike(P_("D", dk, face_to(dk, tuple(T[:2])), "strike_hi"), T, (0.9, 0.0, -0.35))
    add(kD, 68.0, sD); add(kD, 68.125, sD)
    HITS.append(dict(t=68.0, label="B5 Duryodhana strikes Bhima's forehead", attacker="D", defender="B", target="forehead"))
    add(kB, 68.8, P_("B", (1.1, -0.6), sb["face"], "recoil"))
    add(kD, 68.8, P_("D", sD["pos"], sD["face"], "follow"))
    add(kD, 70.0, P_("D", (sD["pos"][0] - 0.2, sD["pos"][1] + 0.1), sD["face"], "guard"))
    add(kB, 70.0, P_("B", (1.0, -0.5), sb["face"], "guard"))
    dd = (sD["pos"][0] - 0.2, sD["pos"][1] + 0.1)
    add(kB, 70.9, P_("B", (0.9, -0.4), face_to((0.9, -.4), dd), "windup_hi"))
    sd = P_("D", dd, face_to(dd, (0.7, -0.3)), "guard")
    add(kD, 71.5, sd); add(kD, 71.625, sd)
    Pd = D.solve(sd)
    T = D.point(Pd, "shoulder")
    sB = B.strike(P_("B", (0.7, -0.3), face_to((0.7, -.3), tuple(T[:2])), "strike_hi"), T, (0.85, 0.1, -0.5))
    add(kB, 71.5, sB); add(kB, 71.625, sB)
    HITS.append(dict(t=71.5, label="B5 Bhima strikes again: Duryodhana falls like an uprooted sala tree",
                     attacker="B", defender="D", target="shoulder"))
    add(kB, 72.3, P_("B", sB["pos"], sB["face"], "follow"))
    for tt, tl in ((71.9, 12), (72.25, 45), (72.55, 86)):          # rigid, tree-like fall backwards
        add(kD, tt, P_("D", dd, sd["face"], "lying" if tl > 80 else "fall", tilt=tl, lift=0.10 if tl > 80 else 0.0))
    add(kD, 73.1, P_("D", dd, sd["face"], "lying"))
    add(kD, 73.6, P_("D", dd, sd["face"], "sit"))
    add(kD, 74.0, P_("D", (dd[0] + 0.1, dd[1]), sd["face"], "kneel"))     # rises like an elephant from a lake
    add(kD, 74.8, P_("D", (dd[0] + 0.1, dd[1]), sd["face"], "guard", drop=0.2))
    add(kB, 73.5, P_("B", (1.1, -0.6), face_to((1.1, -.6), dd), "guard"))
    bp75 = (1.3, -0.8)
    add(kB, 75.0, P_("B", bp75, face_to(bp75, dd), "guard"))
    add(kD, 75.0, P_("D", (dd[0] + 0.1, dd[1]), face_to(dd, bp75), "guard"))

    # ---------------- B6 75-90 s: Bhima knocked down 78.0, roar, flowers 81, wipes face, rises 88 ----------------
    d76 = (dd[0] + 0.5, dd[1] - 0.3)
    add(kD, 76.4, P_("D", d76, face_to(d76, bp75), "guard"))
    add(kD, 77.3, P_("D", (d76[0] + 0.2, d76[1] - 0.15), face_to(d76, bp75), "windup_side"))
    sb = P_("B", bp75, face_to(bp75, d76), "guard")
    add(kB, 76.5, sb)
    add(kB, 78.0, sb); add(kB, 78.125, sb)
    Pb = B.solve(sb)
    T = B.point(Pb, "chest")
    sD = D.strike(P_("D", d76, face_to(d76, tuple(T[:2])), "strike_side"), T, (0.45, 0.85, -0.1))
    add(kD, 78.0, sD); add(kD, 78.125, sD)
    HITS.append(dict(t=78.0, label="B6 Duryodhana knocks Bhima down (coat of mail breaks)", attacker="D",
                     defender="B", target="chest"))
    for tt, tl in ((78.4, 20), (78.8, 55), (79.2, 86)):
        add(kB, tt, P_("B", bp75, sb["face"], "lying" if tl > 80 else "fall", tilt=tl))
    add(kB, 85.4, P_("B", bp75, sb["face"], "lying"))
    add(kD, 79.0, P_("D", sD["pos"], sD["face"], "follow"))
    add(kD, 80.0, P_("D", (sD["pos"][0] - 0.3, sD["pos"][1] + 0.2), sD["face"], "roar"))
    add(kD, 83.5, P_("D", (sD["pos"][0] - 0.3, sD["pos"][1] + 0.2), sD["face"] + 40, "roar"))
    add(kD, 85.0, P_("D", (sD["pos"][0] - 0.6, sD["pos"][1] + 0.5), face_to(sD["pos"], bp75), "guard"))
    add(kB, 86.2, P_("B", bp75, sb["face"], "sit"))
    add(kB, 87.0, P_("B", bp75, sb["face"], "wipe"))
    add(kB, 87.5, P_("B", (bp75[0] + 0.1, bp75[1]), sb["face"], "kneel"))
    add(kB, 88.0, P_("B", (bp75[0] + 0.1, bp75[1]), sb["face"], "guard", drop=0.30))   # rises
    dz = (sD["pos"][0] - 0.6, sD["pos"][1] + 0.5)
    add(kB, 89.0, P_("B", (bp75[0], bp75[1]), face_to(bp75, dz), "guard"))
    add(kB, 90.0, P_("B", (bp75[0], bp75[1]), face_to(bp75, dz), "guard"))
    add(kD, 89.0, P_("D", dz, face_to(dz, bp75), "guard"))
    add(kD, 90.0, P_("D", dz, face_to(dz, bp75), "guard"))
    return kB, kD


# ----------------------------------------------------------------------------------------------------------------------
# Blender scene
# ----------------------------------------------------------------------------------------------------------------------
def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 0.6
    m.diffuse_color = rgba
    return m


def capsule_mesh():
    import bmesh
    me = bpy.data.meshes.new("PROXY_capsule")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def mace_mesh(c):
    import bmesh
    me = bpy.data.meshes.new(c["name"] + "_mace")
    bm = bmesh.new()
    rotx = Matrix.Rotation(math.radians(-90), 4, "X")       # cone axis Z -> bone Y
    L = c["mace_len"]
    shaft_c = (c["Lh"] - c["grip"]) * 0.5
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.022, radius2=0.022, depth=L - 0.1,
                          matrix=Matrix.Translation((0, shaft_c, 0)) @ rotx)
    if c["octagonal"]:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=c["head_r"], radius2=c["head_r"] * 0.85,
                              depth=0.30, matrix=Matrix.Translation((0, c["Lh"], 0)) @ rotx)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=c["head_r"],
                                  matrix=Matrix.Translation((0, c["Lh"], 0)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.035, radius2=0.035, depth=0.05,
                          matrix=Matrix.Translation((0, -c["grip"], 0)) @ rotx)
    bm.to_mesh(me)
    bm.free()
    return me


RADII = {"torso": 0.16, "hips": 0.15, "chest": 0.19, "neck": 0.065, "head": 0.105, "shoulder": 0.065,
         "upper_arm_fk": 0.062, "forearm_fk": 0.052, "hand_fk": 0.045, "thigh_fk": 0.085, "shin_fk": 0.062,
         "foot_fk": 0.05, "toe_fk": 0.04}


def proxies(R: Rig, cap):
    m = mat(R.c["name"] + "_proxy", R.c["color"])
    skin = mat(R.c["name"] + "_skin", (0.42, 0.26, 0.17, 1) if R.key == "B" else (0.45, 0.30, 0.20, 1))
    out = []
    for b in R.bones:
        base = b.name.split(".")[0]
        if base not in RADII:
            continue
        r = RADII[base] * (R.c["bulk"] if base in ("torso", "hips", "chest", "upper_arm_fk", "thigh_fk") else 1.0)
        L = b.length
        if base == "torso":
            L = 0.25
        if base == "chest":
            L = 0.30
        o = bpy.data.objects.new(f"{R.c['name']}_px_{b.name}", cap)
        bpy.context.scene.collection.objects.link(o)
        o.parent = R.obj
        o.parent_type = "BONE"
        o.parent_bone = b.name
        bl = b.length
        if base in ("chest", "torso", "hips"):      # these bones point backwards (+Y): centre the blob on the spine
            o.location = (0, -bl, {"chest": 0.13, "torso": 0.02, "hips": -0.12}[base] * (1 if base != "hips" else 1))
            o.scale = (r * 1.25, r * 0.75, {"chest": 0.17, "torso": 0.12, "hips": 0.11}[base] * R.c["bulk"])
        elif base == "head":
            o.location = (0, -bl + 0.12, 0)
            o.scale = (r, 0.13, r * 1.05)
        else:
            o.location = (0, -L / 2, 0)
            o.scale = (r, max(L / 2 + r * 0.3, r), r)
        o.data = cap.copy()
        o.active_material = skin if base in ("head", "neck", "hand_fk", "forearm_fk") else m
        out.append(o)
    me = mace_mesh(R.c)
    mo = bpy.data.objects.new(f"{R.c['name']}_mace", me)
    bpy.context.scene.collection.objects.link(mo)
    mo.parent = R.obj
    mo.parent_type = "BONE"
    mo.parent_bone = "hand_fk.R"
    mo.active_material = mat(R.c["name"] + "_mace_mat", R.c["mace_color"])
    R.mace = mo
    return out


def write_keys(R: Rig):
    ob = R.obj
    ob.animation_data_create()
    act = bpy.data.actions.new(R.c["action"])
    ob.animation_data.action = act
    R.keys.sort(key=lambda k: k[0])
    prevq = {}
    seen = set()
    for frame, bas, s, P in R.keys:
        if frame in seen:
            continue
        seen.add(frame)
        for n, (loc, q) in bas.items():
            pb = ob.pose.bones[n]
            if n in prevq and prevq[n].dot(q) < 0:
                q = Quaternion((-q.w, -q.x, -q.y, -q.z))
            prevq[n] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=frame, group=n)
            if n in ("root", "torso"):
                pb.location = loc
                pb.keyframe_insert("location", frame=frame, group=n)
    return act


def mace_free_setup(B: Rig):
    e = bpy.data.objects.new("BHIMA_mace_free", None)
    bpy.context.scene.collection.objects.link(e)
    e.rotation_mode = "XYZ"
    for t, loc, rot in MACE_FREE:
        e.location = loc
        e.rotation_euler = rot
        e.keyframe_insert("location", frame=fr(t))
        e.keyframe_insert("rotation_euler", frame=fr(t))
    con = B.mace.constraints.new("COPY_TRANSFORMS")
    con.target = e
    for f, v in ((1, 0.0), (fr(50.0) - 1, 0.0), (fr(50.0), 1.0), (fr(58.5), 1.0), (fr(58.5) + 1, 0.0)):
        con.influence = v
        con.keyframe_insert("influence", frame=f)
    fc = None
    ad = B.mace.animation_data
    for c in iter_fcurves(ad.action):
        for k in c.keyframe_points:
            k.interpolation = "CONSTANT"
    return e


def iter_fcurves(act):
    try:
        return list(rfm.action_fcurves(act))
    except Exception:
        out = []
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out or list(getattr(act, "fcurves", []))


def set_interp(act):
    for c in iter_fcurves(act):
        for k in c.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        c.update()


def cameras():
    sc = bpy.context.scene
    cw = bpy.data.objects.new("CAM_wide", bpy.data.cameras.new("CAM_wide"))
    sc.collection.objects.link(cw)
    cw.location = (0.0, -16.5, 5.2)
    cw.rotation_euler = (math.radians(75), 0, 0)
    cw.data.lens = 26
    cf = bpy.data.objects.new("CAM_follow", bpy.data.cameras.new("CAM_follow"))
    sc.collection.objects.link(cf)
    cf.data.lens = 32
    tgt = bpy.data.objects.new("CAM_follow_target", None)
    sc.collection.objects.link(tgt)
    tc = cf.constraints.new("TRACK_TO")
    tc.target = tgt
    tc.track_axis = "TRACK_NEGATIVE_Z"
    tc.up_axis = "UP_Y"
    return cw, cf, tgt


def key_follow(cf, tgt, mids):
    """follow cam: perpendicular to the fighters' line, smoothed, keyed every 6 frames"""
    side = Vector((0, -1, 0))
    for f in range(1, F_END + 1, 6):
        lo, hi = max(1, f - 18), min(F_END, f + 18)
        a = sum((mids[i][0] for i in range(lo, hi + 1)), Vector()) / (hi - lo + 1)
        ab = sum((mids[i][1] for i in range(lo, hi + 1)), Vector()) / (hi - lo + 1)
        d = Vector((ab.x, ab.y, 0))
        if d.length < 1e-3:
            d = Vector((1, 0, 0))
        perp = Vector((-d.y, d.x, 0)).normalized()
        if perp.dot(side) < 0:
            perp = -perp
        side = perp
        span = max(3.0, ab.length)
        tgt.location = a + Vector((0, 0, 1.1))
        cf.location = a + perp * (3.2 + span * 1.1) + Vector((0, 0, 1.9))
        tgt.keyframe_insert("location", frame=f)
        cf.keyframe_insert("location", frame=f)


# ----------------------------------------------------------------------------------------------------------------------
# evaluation, checks, playblast
# ----------------------------------------------------------------------------------------------------------------------
DRAW = [("hips", "h2t", "hips"), ("torso", "h2t", "torso")]
SEGS = ["chest", "neck", "head", "upper_arm_fk.L", "forearm_fk.L", "hand_fk.L", "upper_arm_fk.R", "forearm_fk.R",
        "hand_fk.R", "thigh_fk.L", "shin_fk.L", "foot_fk.L", "toe_fk.L", "thigh_fk.R", "shin_fk.R", "foot_fk.R",
        "toe_fk.R"]


def sample(R: Rig):
    ob = R.obj
    mw = ob.matrix_world
    d = {}
    for n in SEGS + ["torso"]:
        pb = ob.pose.bones[n]
        d[n] = (mw @ pb.head, mw @ pb.tail)
    M = R.mace.matrix_world
    d["mace"] = (M @ Vector((0, -R.c["grip"], 0)), M @ Vector((0, R.c["Lh"], 0)))
    return d


def target_world(R: Rig, kind):
    ob = R.obj
    P = {n: ob.matrix_world @ ob.pose.bones[n].matrix for n in ("head", "chest")}
    return R.point(P, kind)


LOW = ["foot_fk.L", "foot_fk.R", "toe_fk.L", "toe_fk.R", "shin_fk.L", "shin_fk.R"]


def floor_fix(sc, rigs, data, clear=0.0):
    """where an in-between dips a foot or shin below the floor (FK blends between a lying and a kneeling key),
    key the root up by the deficit on every 2nd frame of that stretch (blocking-level fix)"""
    for R in rigs:
        k = R.key
        pb = R.obj.pose.bones["root"]
        fixes = {}
        for f in range(1, F_END + 1):
            d = data[k][f]
            z = min(min(d[n][0].z, d[n][1].z) for n in LOW)
            if z < clear - 0.005:
                fixes[f] = clear - z + 0.01
        if not fixes:
            continue
        frames = sorted(fixes)
        todo = {}
        for f in frames:
            for g in (f - 1, f, f + 1):
                if 1 <= g <= F_END and (g % 2 == 0 or g == f):
                    todo[g] = max(todo.get(g, 0.0), fixes.get(f, 0.0))
        for g, dz in sorted(todo.items()):
            sc.frame_set(g)
            loc = pb.location.copy()
            pb.location = (loc.x, loc.y, loc.z + dz)
            pb.keyframe_insert("location", frame=g, group="root")
        print(R.c["name"], "floor fix keys:", len(todo), "max dip", round(max(fixes.values()), 3))


def run_checks(B, D, data):
    rep = {"hits": [], "ring": {}, "floor": {}}
    sc = bpy.context.scene
    for h in HITS:
        f = fr(h["t"])
        sc.frame_set(f)
        A = B if h["attacker"] == "B" else D
        head = A.mace.matrix_world @ Vector((0, A.c["Lh"], 0))
        if h["target"] == "mace_D":
            tp = D.mace.matrix_world @ Vector((0, D.c["Lh"], 0))
        else:
            Df = B if h["defender"] == "B" else D
            tp = target_world(Df, h["target"])
        dist = (head - tp).length
        rep["hits"].append(dict(t=h["t"], frame=f, label=h["label"], dist_m=round(dist, 3), ok=dist < 0.25))
    for R in (B, D):
        k = R.key
        rmax, zmin, zminf = 0.0, 9.0, 0
        for f, d in enumerate(data[k]):
            if d is None:
                continue
            for n, (a, b) in d.items():
                if n == "mace":
                    continue
                rmax = max(rmax, math.hypot(a.x, a.y), math.hypot(b.x, b.y))
            for n in ("foot_fk.L", "foot_fk.R", "toe_fk.L", "toe_fk.R"):
                z = min(d[n][0].z, d[n][1].z)
                if z < zmin:
                    zmin, zminf = z, f
        rep["ring"][R.c["name"]] = round(rmax, 3)
        rep["floor"][R.c["name"]] = dict(lowest_foot_joint_z=round(zmin, 3), frame=zminf)
    sc.frame_set(fr(45.0))
    hb = B.obj.pose.bones["root"].matrix.translation
    hd = D.obj.pose.bones["root"].matrix.translation
    rep["handoff_45s"] = dict(bhima=[round(v, 3) for v in hb], duryodhana=[round(v, 3) for v in hd])
    return rep


BEATS = [(0, 15, "B1 approach - bull charge - clash"), (15, 30, "B2 mandalas: circling, feints"),
         (30, 45, "B3 head strike - Bhima unmoved"), (45, 60, "B4 hurl - Kausika jump - chest strike"),
         (60, 75, "B5 flank - forehead - sala-tree fall - rise"), (75, 90.01, "B6 knocked down - roar - flowers - rise")]


def beat_label(t):
    for a, b, l in BEATS:
        if a <= t < b:
            return l
    return ""


def playblast(cam, data, out_mp4, frames_dir, title):
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image, ImageDraw, ImageFont
    import random
    sc = bpy.context.scene
    W, H = 640, 360
    sc.render.resolution_x, sc.render.resolution_y = W, H
    os.makedirs(frames_dir, exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = big = ImageFont.load_default()
    rnd = random.Random(7)
    petals = [(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(6, 14), rnd.uniform(0.3, 0.8)) for _ in range(160)]
    ring = [Vector((RING_R * math.cos(a), RING_R * math.sin(a), 0)) for a in [i * math.pi / 48 for i in range(97)]]
    mand = [[Vector((cx + RM * math.cos(a), RM * math.sin(a), 0)) for a in [i * math.pi / 24 for i in range(49)]]
            for cx in (CB[0], CD[0])]
    grid = [(Vector((x, -RING_R, 0)), Vector((x, RING_R, 0))) for x in range(-9, 10, 3)] + \
           [(Vector((-RING_R, y, 0)), Vector((RING_R, y, 0))) for y in range(-9, 10, 3)]
    hit_frames = {fr(h["t"]): h["label"] for h in HITS}
    cols = {"B": (205, 130, 60), "D": (80, 120, 220)}
    mcol = {"B": (215, 215, 225), "D": (120, 105, 90)}
    for f in range(1, F_END + 1):
        sc.frame_set(f)
        cm = cam.matrix_world.copy()
        fl = cam.data.lens / cam.data.sensor_width * W

        def pr(p):
            v = world_to_camera_view(sc, cam, p)
            return (v.x * W, (1 - v.y) * H, v.z)
        img = Image.new("RGB", (W, H), (34, 30, 28))
        dr = ImageDraw.Draw(img)
        dr.rectangle([0, 0, W, H * 0.42], fill=(60, 58, 66))
        for a, b in grid:
            pa, pb_ = pr(a), pr(b)
            if pa[2] > 0.1 and pb_[2] > 0.1:
                dr.line([pa[:2], pb_[:2]], fill=(55, 50, 44), width=1)
        for poly, col in ((ring, (150, 120, 70)), (mand[0], (120, 80, 50)), (mand[1], (60, 80, 130))):
            pts = [pr(p) for p in poly]
            for a, b in zip(pts, pts[1:]):
                if a[2] > 0.1 and b[2] > 0.1:
                    dr.line([a[:2], b[:2]], fill=col, width=2)
        segs = []
        for k in ("B", "D"):
            d = data[k][f]
            R = RIGS[k]
            for n, (a, b) in d.items():
                base = n.split(".")[0]
                if n == "mace":
                    rr = 0.03
                elif n == "torso":
                    rr = 0.17 * R.c["bulk"]
                    a, b = a, d["neck"][0]
                else:
                    rr = RADII.get(base, 0.05) * (R.c["bulk"] if base in ("thigh_fk", "upper_arm_fk", "chest") else 1)
                pa, pb_ = pr(a), pr(b)
                if pa[2] < 0.1 or pb_[2] < 0.1:
                    continue
                col = mcol[k] if n == "mace" else cols[k]
                shade = 1.0 if n.endswith(".L") is False else 0.82
                col = tuple(int(cc * shade) for cc in col)
                segs.append(((pa[2] + pb_[2]) / 2, pa, pb_, rr, col, n == "mace", n == "head"))
            hpos = d["mace"][1]
            ph = pr(hpos)
            if ph[2] > 0.1:
                segs.append((ph[2] - 0.01, ph, ph, R.c["head_r"], mcol[k], True, False))
            sh = pr(Vector((d["torso"][0].x, d["torso"][0].y, 0.0)))
            if sh[2] > 0.1:
                rs = 0.35 * fl / sh[2]
                dr.ellipse([sh[0] - rs, sh[1] - rs * 0.3, sh[0] + rs, sh[1] + rs * 0.3], fill=(26, 23, 21))
        segs.sort(key=lambda s: -s[0])
        for z, pa, pb_, rr, col, is_mace, is_head in segs:
            w = max(2, int(2 * rr * fl / z))
            if is_head:
                c = ((pa[0] + pb_[0]) / 2 * 0.6 + pa[0] * 0.4, (pa[1] + pb_[1]) / 2 * 0.6 + pa[1] * 0.4)
                rad = w * 0.62
                dr.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=col)
                continue
            dr.line([pa[:2], pb_[:2]], fill=col, width=w)
            rad = w / 2
            for p in (pa, pb_):
                dr.ellipse([p[0] - rad, p[1] - rad, p[0] + rad, p[1] + rad], fill=col)
        t = (f) / FPS
        if t >= 81.0:   # flowers fall from the sky
            for (x, y, z0, sp) in petals:
                z = z0 - (t - 81.0) * sp * 1.2
                z = z % 14.0
                p = pr(Vector((x, y, z)))
                if p[2] > 0.1:
                    dr.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=(240, 200, 90))
        for hf, lab in hit_frames.items():
            if 0 <= f - hf < 6:
                dr.text((W / 2 - 60, 40), "CONTACT", fill=(255, 235, 120), font=big)
            if 0 <= f - hf < 30:
                dr.text((10, H - 44), lab, fill=(255, 225, 150), font=font)
        ss = int(t)
        tc = f"{ss // 60:02d}:{ss % 60:02d}:{(f % FPS):02d}  f{f:04d}  t={t:5.2f}s"
        dr.rectangle([0, 0, W, 22], fill=(0, 0, 0))
        dr.text((6, 3), tc, fill=(255, 255, 255), font=font)
        dr.text((300, 3), beat_label(t), fill=(255, 210, 120), font=font)
        dr.text((6, H - 20), f"{title}  |  BLOCKING  Bhima (ochre) vs Duryodhana (blue)  S6E22 sc10",
                fill=(190, 190, 190), font=font)
        img.save(os.path.join(frames_dir, f"f{f:05d}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(frames_dir, "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
                    out_mp4], check=True)


RIGS = {}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/mnt/project-files/choreography")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--stills", type=int, default=6)
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    blend_dir, prev_dir = out / "blend" / "battle", out / "previews" / "battle"
    blend_dir.mkdir(parents=True, exist_ok=True)
    prev_dir.mkdir(parents=True, exist_ok=True)

    moves_path = HERE.parent / "moves.json"
    moves = None
    if moves_path.exists():
        moves = json.loads(moves_path.read_text())
        print("moves.json found:", list(moves)[:20] if isinstance(moves, dict) else type(moves))
    else:
        print("moves.json not found: blocking from the brief")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, F_END
    B, D = Rig("B"), Rig("D")
    RIGS.update(B=B, D=D)
    kB, kD = build(B, D, moves)
    for R, ks in ((B, kB), (D, kD)):
        for t, s in ks:
            R.add_key(t, s)
    cap = capsule_mesh()
    for R in (B, D):
        proxies(R, cap)
        act = write_keys(R)
        set_interp(act)
    mace_free_setup(B)
    # ground, lights
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=RING_R, fill_type="NGON", location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "GROUND_samantapanchaka"
    g.active_material = mat("ground", (0.42, 0.34, 0.24, 1))
    sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN"))
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    sc.collection.objects.link(sun)
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.5, 0.45, 1)
        bg.inputs[1].default_value = 0.6
    cw, cf, tgt = cameras()
    # sample every frame once
    data = {"B": [None] * (F_END + 1), "D": [None] * (F_END + 1)}
    mids = [None] * (F_END + 1)
    for f in range(1, F_END + 1):
        sc.frame_set(f)
        for k, R in (("B", B), ("D", D)):
            data[k][f] = sample(R)
        pb, pd = data["B"][f]["torso"][0], data["D"][f]["torso"][0]
        mids[f] = ((pb + pd) / 2, pd - pb)
    for _pass in range(2):
        floor_fix(sc, (B, D), data)
        for f in range(1, F_END + 1):
            sc.frame_set(f)
            for k, R in (("B", B), ("D", D)):
                data[k][f] = sample(R)
    for f in range(1, F_END + 1):
        sc.frame_set(f)
        for k, R in (("B", B), ("D", D)):
            data[k][f] = sample(R)
        pb, pd = data["B"][f]["torso"][0], data["D"][f]["torso"][0]
        mids[f] = ((pb + pd) / 2, pd - pb)
    key_follow(cf, tgt, mids)
    rep = run_checks(B, D, data)
    rep["moves_json"] = bool(moves)
    rep["keys"] = {"BHIMA": len({k[0] for k in B.keys}), "DURYODHANA": len({k[0] for k in D.keys})}
    print(json.dumps(rep, indent=1))
    (HERE / "blocking_report.json").write_text(json.dumps(rep, indent=1))
    sc.camera = cw
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_dir / "mace_duel_blocking.blend"))
    # FBX per character
    for R in (B, D):
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        R.obj.select_set(True)
        for ch in R.obj.children:
            ch.select_set(True)
        bpy.context.view_layer.objects.active = R.obj
        try:
            bpy.ops.export_scene.fbx(filepath=str(blend_dir / f"{R.c['name'].lower()}_maceduel_blocking.fbx"),
                                     use_selection=True, object_types={"ARMATURE", "MESH"}, bake_anim=True,
                                     bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                     add_leaf_bones=False, bake_anim_simplify_factor=0.0)
        except Exception as e:  # noqa: BLE001
            print("FBX export failed", R.c["name"], e)
    if a.no_render:
        return rep
    tmp = pathlib.Path("/tmp/duel_pb")
    for cam, nm in ((cw, "wide"), (cf, "follow")):
        playblast(cam, data, str(prev_dir / f"mace_duel_blocking_{nm}.mp4"), str(tmp / nm), nm.upper())
    return rep


if __name__ == "__main__":
    main(sys.argv[1:] if "--" not in sys.argv else sys.argv[sys.argv.index("--") + 1:])
