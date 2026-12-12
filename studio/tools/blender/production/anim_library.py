"""Stage 5 of the production pipeline: a keyframed action library on a Rigify hero rig. Free, cloud Blender 5.3.

Every clip is authored by code, pose by pose, with the classic principles written into the curves: anticipation before
each strike, fast eased-in strikes and eased-out follow-through, overlapping action (hips lead, chest, arm, hand and head
follow a few frames later), arcs (arms are posed by direction from the shoulder, so the hands travel on arcs), weight
shifts over the standing foot, IK feet planted in world space (walk, run and turn place every footfall in the world, so
a planted foot cannot slide), contacts held by an analytic two-bone reach (two-handed grips, palms together, hands on
the face) and a body capsule that pushes hands and elbows out of the torso. Legs never over-stretch: the pelvis drops
when a foot target is out of reach. Directions follow anim_lib.py: hero front -Y, his left +X, up +Z.

  python3 -I anim_library.py IN.blend NAME [--clips all|bow_draw,walk,...] [--preview] [--out DIR]

  IN.blend   a rigged hero (studio/cast/<hero>/model/rig/*_hero_v*.blend, or a stage 3/4 output) with a Rigify
             armature <NAME>_rig (any single *_rig armature is accepted) and face shape keys on <NAME>_head or _body
  NAME       asset id, e.g. ARJUNA or ARJUNA_BARE; outputs are named after it in lower case
  --clips    comma separated clip names (default all); see CLIPS at the end of this file
  --preview  also render key-pose contact sheets for every clip and low-res MP4s for a few key clips
  --out DIR  output folder (default /mnt/project-files/production_assets/<name>/)
  --no-mp4   with --preview: contact sheets only (quick pose checks while tuning)

Outputs (never over the input, never into git):
  <name>_anim.blend     one Action per clip (24 fps, frame 1 start, fake user), each on its own NLA track of <NAME>_rig
                        (and of the face shape keys), laid end to end as a reel so the whole library plays in order
  <name>_anim.glb       DEF bones, body and head meshes (no textures), every action as a glTF animation
  <name>_anim.json      every clip: category, frame range, reel range, loop, root motion, and measured checks
                        (foot slide, ground penetration, hand-in-body frames, leg over-stretch frames)
  checks/<name>_anim_sheet_NN.jpg   key poses of every clip (with --preview)
  checks/<name>_<clip>.mp4          480x640 previews on twos of the key clips (with --preview)

Root motion: walk, run and sprint move the `root` bone forward (-Y) at a constant speed, given in the report, and
loop with an offset Cycles modifier; turn_180 turns `root` 180 degrees; every other clip stays in place on `root`
(falls and dodges move the torso, not the root). In the glTF export root motion lands on DEF-spine (the hips).
Arms are FK (IK_FK = 1), legs IK without stretch; both are keyed in every action so a clip plays the same anywhere.
"""
import json, math, os, pathlib, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import bpy
from mathutils import Vector, Matrix, Quaternion

import common
from anim_lib import Hero, ease
import moves

FPS = 24


# ==== timing helpers =========================================================================================================
def _e(u, kind):
    if kind == "l":
        return u
    if kind == "i":                                     # ease in: accelerates into the key (strikes)
        return u * u * u
    if kind == "o":                                     # ease out: decelerates into the key (follow-through)
        return 1 - (1 - u) ** 3
    if kind == "i2":
        return u * u
    if kind == "o2":
        return 1 - (1 - u) ** 2
    return u * u * (3 - 2 * u)                          # smooth (s)


def lerp(a, b, u):
    if a is None or b is None:
        return b if u >= 0.5 else a
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def K(t, keys):
    """keys [(time, value[, ease])] -> value at t; the ease belongs to the segment that ends at that key"""
    if t <= keys[0][0]:
        return keys[0][1]
    for k0, k1 in zip(keys, keys[1:]):
        if t <= k1[0]:
            u = (t - k0[0]) / max(k1[0] - k0[0], 1e-9)
            return lerp(k0[1], k1[1], _e(u, k1[2] if len(k1) > 2 else "s"))
    return keys[-1][1]


def blink(t, times, dur=0.16):
    w = 0.0
    for b in times:
        if b <= t <= b + dur:
            w = max(w, math.sin(math.pi * (t - b) / dur))
    return w


def wave(t, period, phase=0.0):
    return math.sin(2 * math.pi * (t / period + phase))


def nrm(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


# ==== the poser ==============================================================================================================
FACE_ALIAS = {"jaw_open": ["jawOpen"], "mouth_wide": ["mouthStretchLeft", "mouthStretchRight"],
              "mouth_round": ["mouthFunnel", "mouthPucker"], "mouth_press": ["mouthPressLeft", "mouthPressRight"],
              "smile_L": ["mouthSmileLeft"], "smile_R": ["mouthSmileRight"], "frown": ["mouthFrownLeft", "mouthFrownRight"],
              "blink_L": ["eyeBlinkLeft"], "blink_R": ["eyeBlinkRight"], "brow_up": ["browInnerUp", "browOuterUpLeft", "browOuterUpRight"],
              "brow_angry": ["browDownLeft", "browDownRight"], "brow_sad": ["browInnerUp"]}


class Poser(Hero):
    """anim_lib.Hero with every control reset once per frame, so aim/turn/move build on each other without extra
    depsgraph updates, plus reach (two-bone IK on the FK arm), hand orientation, grips, world-space feet and checks"""

    def __init__(self, rig, face_obj):
        super().__init__(rig, None, face_obj, {})
        self.ctrl = [p.name for p in rig.pose.bones if not p.name.startswith(("DEF-", "ORG-", "MCH-", "VIS_"))]
        self.kb = face_obj.data.shape_keys.key_blocks if face_obj and face_obj.data.shape_keys else None
        self.fx = {}
        self.begin()
        B, mw = rig.data.bones, rig.matrix_world
        self.H = (mw @ B["DEF-spine.006"].tail_local).z                       # top of the head
        self.s = self.H / 1.85                                                 # scale against a 1.85 m hero
        self.L = {}
        for sd in "LR":
            sh, el, wr = (mw @ B[f"{n}_fk.{sd}"].head_local for n in ("upper_arm", "forearm", "hand"))
            hand = mw @ self.pb[f"hand_fk.{sd}"].matrix
            Rh = hand.to_3x3().normalized()
            n = (mw @ self.pb[f"f_middle.01.{sd}"].matrix).to_3x3().col[2].normalized()
            th = (mw @ B[f"thumb.01.{sd}"].head_local) - wr
            y = Vector((0, 1, 0))
            p_loc = Rh.transposed() @ n; p_loc = (p_loc - y * p_loc.dot(y)).normalized()
            t_loc = Rh.transposed() @ th
            xl = y.cross(p_loc)
            t_loc = xl if t_loc.dot(xl) > 0 else -xl                       # the thumb side of the fist, across the palm
            hip, knee, ank = (mw @ B[f"DEF-{n}.{sd}"].head_local for n in ("thigh", "shin", "foot"))
            ball = mw @ B[f"DEF-foot.{sd}"].tail_local
            self.L[sd] = dict(up=(el - sh).length, fo=(wr - el).length, p_loc=p_loc, t_loc=t_loc,
                              leg=(knee - hip).length + (ank - knee).length, ank=ank.copy(),
                              ball=ball - ank, heel=Vector((0, 0.045 * self.s, -ank.z)),
                              ball_z=(mw @ B[f"DEF-toe.{sd}"].head_local).z, tip_z=(mw @ B[f"DEF-toe.{sd}"].tail_local).z)
        self.arm_len = self.L["L"]["up"] + self.L["L"]["fo"]
        self.legfix_on = True

    # ---- frame -----------------------------------------------------------------------------------------------------------
    def begin(self):
        for n in self.ctrl:
            pb = self.pb[n]
            pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
            if pb.rotation_mode == "QUATERNION":
                pb.rotation_quaternion = (1, 0, 0, 0)
            elif pb.rotation_mode == "AXIS_ANGLE":
                pb.rotation_axis_angle = (0, 0, 1, 0)
            else:
                pb.rotation_euler = (0, 0, 0)
        for sd in "LR":
            self.pb[f"upper_arm_parent.{sd}"]["IK_FK"] = 1.0
            self.pb[f"thigh_parent.{sd}"]["IK_FK"] = 0.0
            self.pb[f"thigh_parent.{sd}"]["IK_Stretch"] = 0.0
        self.touched, self.fx = set(), {}
        self.legfix_on = True
        self.ground_on = False
        bpy.context.view_layer.update()

    def _rest(self, name):
        pb = self.pb[name]
        if pb.rotation_mode != "QUATERNION":
            q = pb.matrix_basis.to_quaternion(); pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
        self.touched.add(name)
        return pb, self.rig.matrix_world @ pb.matrix

    def move(self, name, offset):
        pb, M0 = self._rest(name)
        M = M0.copy(); M.translation = M0.translation + self.rig.matrix_world.to_3x3() @ Vector(offset)
        self._set(pb, M)

    def wm(self, name):
        return self.rig.matrix_world @ self.pb[name].matrix

    def wp(self, name, tail=False):
        pb = self.pb[name]
        return self.rig.matrix_world @ (pb.tail if tail else pb.head)

    def delta(self, name):
        """rotation of a deform bone away from its rest, in world space"""
        R = self.wm(name).to_3x3().normalized()
        R0 = (self.rig.matrix_world @ self.rig.data.bones[name].matrix_local).to_3x3().normalized()
        return (R @ R0.inverted()).to_quaternion()

    def root(self, off=(0, 0, 0), yaw=0.0):
        if yaw:
            self.turn("root", "Z", yaw)
        if any(off):
            self.move("root", off)

    def rot(self, name, r):
        """r = (pitch forward, tilt to his left, turn to his left) in degrees, about the hero's axes"""
        for ax, a in zip("XYZ", r):
            if abs(a) > 1e-6:
                self.turn(name, ax, a)

    def trunk(self, cog=(0, 0, 0), torso=(0, 0, 0), hips=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0),
             pivot=None):
        """pose the trunk. cog moves the torso (m, hero frame, scaled by the hero height); pivot (hero frame point, m)
        turns the torso about that point instead of its own head (falls pivot about the feet)"""
        s = self.s
        self.move("torso", (cog[0] * s, cog[1] * s, cog[2] * s))
        if any(abs(a) > 1e-6 for a in torso):
            if pivot is not None:
                p0 = self.wp("torso")
                pv = Vector(pivot) * s
                q = (Quaternion((0, 0, 1), math.radians(torso[2])) @ Quaternion((0, 1, 0), math.radians(torso[1]))
                     @ Quaternion((1, 0, 0), math.radians(torso[0])))
                p1 = pv + q @ (p0 - pv)
                self.rot("torso", torso)
                self.move("torso", p1 - p0)
            else:
                self.rot("torso", torso)
        self.rot("hips", hips); self.rot("chest", chest); self.rot("neck", neck); self.rot("head", head)

    # ---- legs ------------------------------------------------------------------------------------------------------------
    def foot(self, sd, off=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, pivot="ankle", world=None):
        """place the IK foot: off (m, scaled) from its rest place in the root's frame, or world=(x, y, z) for the ankle
        in the world; pitch > 0 lifts the heel, rolling about the pivot (ankle, heel or ball)"""
        pb, M0 = self._rest(f"foot_ik.{sd}")
        Rr = self.wm("root").to_3x3().normalized() @ self.rig.data.bones["root"].matrix_local.to_3x3().inverted()
        A = Vector(world) if world is not None else M0.translation + Rr @ (Vector(off) * self.s)
        q = (Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(pitch))
             @ Quaternion((0, 1, 0), math.radians(roll)))
        Rw = Rr @ q.to_matrix() @ Rr.inverted()
        pv = {"ankle": Vector(), "heel": self.L[sd]["heel"], "ball": self.L[sd]["ball"]}[pivot]
        qpr = Quaternion((1, 0, 0), math.radians(pitch)) @ Quaternion((0, 1, 0), math.radians(roll))
        if pivot == "ball":                                                 # a foot turning on its ball keeps the ball still
            A = A + Rr @ (pv - q @ pv)
        else:                                                               # yaw about the ankle, pitch about the pivot
            A = A + Rr @ (Quaternion((0, 0, 1), math.radians(yaw)) @ (pv - qpr @ pv))
        M = (Rw @ M0.to_3x3()).to_4x4(); M.translation = A
        self._set(pb, M)
        if pitch > 0 and pivot == "ball" and f"toe_ik.{sd}" in self.pb:   # the toes stay flat while the heel rises
            tb, T0 = self._rest(f"toe_ik.{sd}")
            ax = (Rr @ Quaternion((0, 0, 1), math.radians(yaw)).to_matrix() @ Vector((1, 0, 0))).normalized()
            Mt = (Quaternion(ax, math.radians(-pitch)).to_matrix() @ T0.to_3x3()).to_4x4(); Mt.translation = T0.translation
            self._set(tb, Mt)

    def ground_setup(self, meshes):
        """sample vertices of the skinned meshes for the floor check: not the feet (the IK places them) and not the legs,
        whose loose dhoti cloth presses flat on the floor when he kneels or lies (hip and knee joints are checked instead)"""
        import numpy as np
        self.ground_meshes = []
        feet = ("DEF-foot", "DEF-toe", "DEF-shin", "DEF-thigh")
        for o in meshes:
            vg = {g.index: g.name for g in o.vertex_groups}
            idx = []
            for v in o.data.vertices[:]:
                if v.index % 4:
                    continue
                best = max(v.groups, key=lambda g: g.weight, default=None)
                if best is None or not vg.get(best.group, "").startswith(feet):
                    idx.append(v.index)
            arm = [m for m in o.modifiers if m.type == "ARMATURE"]
            self.ground_meshes.append((o, np.array(idx, dtype=np.int64), arm))

    def ground(self, clearance=0.004):
        """lift the trunk until no skin (feet aside) is below the floor; used while lying, kneeling or sitting"""
        import numpy as np
        if not getattr(self, "ground_meshes", None):
            return 0.0
        lift = 0.0
        for _ in range(2):
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            zmin = 9.0
            for o, idx, arm in self.ground_meshes:
                oe = o.evaluated_get(dg); me = oe.to_mesh()
                a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", a)
                oe.to_mesh_clear()
                a = a.reshape(-1, 3)[idx[idx < len(a) // 3]] if len(idx) else a.reshape(-1, 3)
                M = np.array(oe.matrix_world)
                zmin = min(zmin, float((a @ M[:3, :3].T + M[:3, 3])[:, 2].min()))
            knee = min(self.wp(f"DEF-shin.{sd}").z for sd in "LR")
            hip = min(self.wp(f"DEF-thigh.{sd}").z for sd in "LR")
            dz = max(clearance - zmin, 0.075 * self.s - knee, 0.12 * self.s - hip)
            if dz <= 1e-4:
                break
            self.move("torso", (0, 0, dz)); lift += dz
        return lift

    def legfix(self):
        """drop the pelvis if a foot is out of reach, so IK legs never lock straight or stretch"""
        if not self.legfix_on:
            return 0.0
        dz = 0.0
        for sd in "LR":
            hip = self.wp(f"DEF-thigh.{sd}"); ank = self.wp(f"foot_ik.{sd}")
            v = hip - ank; m = self.L[sd]["leg"] * 0.975
            if v.length > m:
                h2 = m * m - v.x * v.x - v.y * v.y
                dz = max(dz, v.z - math.sqrt(h2) if h2 > 0 else v.z - 0.1)
        if dz > 1e-5:
            self.move("torso", (0, 0, -dz))
        return dz

    # ---- arms ------------------------------------------------------------------------------------------------------------
    def chest_q(self):
        return self.delta("DEF-spine.003")

    def _dir(self, sd, d, space):
        v = Vector((d[0] if sd == "L" else -d[0], d[1], d[2]))
        if space == "chest":
            v = self.chest_q() @ v
        elif space == "head":
            v = self.delta("DEF-spine.006") @ v
        return nrm(v)

    def shrug(self, sd, up=0.0, fwd=0.0):
        """lift (deg) and bring forward (deg) the shoulder"""
        sg = 1 if sd == "L" else -1
        if up:
            self.turn(f"shoulder.{sd}", "Y", -up * sg)
        if fwd:
            self.turn(f"shoulder.{sd}", "Z", -fwd * sg)

    def arm(self, sd, up, fo, hand=None, palm=None, space="chest"):
        """FK arm by directions written for the left arm (x out to his side), mirrored for the right"""
        self.aim(f"upper_arm_fk.{sd}", self._dir(sd, up, space))
        self.aim(f"forearm_fk.{sd}", self._dir(sd, fo, space))
        self.hand(sd, hand if hand is not None else fo, palm, space)

    def hand(self, sd, y, palm=None, space="chest"):
        """fingers along y, palm toward palm (both mirrored for the right); palm None keeps the palm toward his midline"""
        yw = self._dir(sd, y, space)
        nw = self._dir(sd, palm if palm is not None else (-1, 0.1, 0), space)
        self.orient_hand(sd, yw, nw)

    def orient_hand(self, sd, yw, nw):
        pb, M0 = self._rest(f"hand_fk.{sd}")
        yw = nrm(yw); nw = Vector(nw); nw = nw - yw * nw.dot(yw)
        if nw.length < 1e-4:
            nw = Vector((0, 0, -1)) - yw * (-yw.z)
        nw.normalize()
        pl = self.L[sd]["p_loc"]; yl = Vector((0, 1, 0)); xl = yl.cross(pl)
        Ml = Matrix((xl, yl, pl)).transposed()
        Mw = Matrix((yw.cross(nw), yw, nw)).transposed()
        R = Mw @ Ml.transposed()
        M = R.to_4x4(); M.translation = M0.translation
        self._set(pb, M)

    def grip(self, sd, b, space="chest", bias=None):
        """fist around a shaft that leaves the thumb side along b; knuckles follow the forearm as far as they can"""
        bw = self._dir(sd, b, space) if not isinstance(b, Vector) else b.normalized()
        f = (self.wp(f"hand_fk.{sd}") - self.wp(f"forearm_fk.{sd}")).normalized()
        if bias is not None:
            f = (f + self._dir(sd, bias, space) * 0.6).normalized()
        y = f - bw * f.dot(bw)
        if y.length < 0.2:
            y = (y + Vector((0, 0, -0.5))); y = y - bw * y.dot(bw)
        y.normalize()
        pl, tl = self.L[sd]["p_loc"], self.L[sd]["t_loc"]
        yl = Vector((0, 1, 0)); c = 1.0 if tl.cross(yl).dot(pl) > 0 else -1.0
        n = c * bw.cross(y)
        self.orient_hand(sd, y, n)

    def grip_point(self, sd):
        a = self.wp(f"f_index.01.{sd}"); b = self.wp(f"f_pinky.01.{sd}")
        n = self.wm(f"hand_fk.{sd}").to_3x3().normalized() @ self.L[sd]["p_loc"]
        return (a + b) / 2 + n * 0.022 * self.s

    def body_capsule(self):
        a = self.wp("DEF-spine"); b = self.wp("DEF-spine.004", tail=True)
        return a, b

    def _push_out(self, p, r):
        a, b = self.body_capsule()
        ab = b - a; u = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        c = a + ab * u; v = p - c
        if v.length < r:
            fwd = self.chest_q() @ Vector((0, -1, 0))
            v = v - ab.normalized() * v.dot(ab.normalized())
            if v.length < 1e-4 or v.normalized().dot(fwd) < -0.2:
                v = v + fwd * 0.05
            return c + v.normalized() * r
        return p

    def reach(self, sd, target, hint, avoid=True):
        """two-bone IK on the FK arm: wrist to target (world), elbow toward hint (world direction)"""
        S = self.wp(f"upper_arm_fk.{sd}")
        T = Vector(target)
        if avoid:
            T = self._push_out(T, 0.17 * self.s)
        l1, l2 = self.L[sd]["up"], self.L[sd]["fo"]
        D = T - S; d = max(min(D.length, (l1 + l2) * 0.999), abs(l1 - l2) + 0.02)
        Dn = D.normalized()
        h = Vector(hint); h = h - Dn * h.dot(Dn)
        if h.length < 1e-4:
            h = Vector((0, 0, -1)) - Dn * (-Dn.z)
        h.normalize()
        ca = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        a = math.acos(ca)
        E = S + Dn * l1 * math.cos(a) + h * l1 * math.sin(a)
        if avoid:
            E2 = self._push_out(E, 0.13 * self.s)
            if (E2 - E).length > 1e-4:
                return self.reach(sd, T, (E2 - S) - Dn * (E2 - S).dot(Dn), avoid=False)
        W = S + Dn * d
        self.aim(f"upper_arm_fk.{sd}", E - S)
        self.aim(f"forearm_fk.{sd}", W - E)

    def armr(self, sd, d, ext, hint=(0.5, 0.4, -0.75), space="chest"):
        """wrist on a sphere about the shoulder: direction d (chest space, left-arm convention), ext x arm length"""
        S = self.wp(f"upper_arm_fk.{sd}")
        self.reach(sd, S + self._dir(sd, d, space) * ext * self.arm_len, self._dir(sd, hint, space))

    def two_hand(self, off, main, along, hint=(0.6, 0.2, -0.7), space="chest"):
        """off hand grips the same shaft as the main hand, `along` m (scaled) toward the thumb side of the main fist"""
        Rm = self.wm(f"hand_fk.{main}").to_3x3().normalized()
        b = Rm @ self.L[main]["t_loc"]
        G = self.grip_point(main) + b * along * self.s
        hw = self._dir(off, hint, space)
        T = G.copy()
        for _ in range(3):
            self.reach(off, T, hw, avoid=False)
            self.grip(off, b)
            err = G - self.grip_point(off)
            if err.length < 0.004:
                break
            T = T + err
        return b

    def palms_together(self, C, up, fwd, hint=(0.8, 0.3, -0.5)):
        """namaste: palms meet at C (world), fingers along up, the hands' backs facing out"""
        C = Vector(C); up = nrm(up)
        side = nrm(Vector(fwd).cross(up))                                   # toward his left
        if side.x < 0:
            side = -side
        for sd, sg in (("L", 1), ("R", -1)):
            T = C + side * sg * 0.022 * self.s - up * 0.075 * self.s
            for _ in range(2):
                self.reach(sd, T, self._dir(sd, hint, "chest"), avoid=False)
                self.orient_hand(sd, up, -side * sg)
                pc = (self.wp(f"f_middle.01.{sd}") + self.wp(f"hand_fk.{sd}")) / 2 + (-side * sg) * 0.018 * self.s
                T = T + (C + side * sg * 0.004 - pc) * 0.9

    # ---- face ------------------------------------------------------------------------------------------------------------
    def face(self, **vals):
        for k, v in vals.items():
            self.fx[k] = self.fx.get(k, 0.0) + float(v)

    def apply_face(self):
        if self.kb is None:
            return
        for kb in self.kb[1:]:
            kb.value = 0.0
        for k, v in self.fx.items():
            for n in ([k] if k in self.kb else FACE_ALIAS.get(k, [])):
                if n in self.kb:
                    self.kb[n].value = max(0.0, min(1.0, max(self.kb[n].value, v)))


# ==== shared poses (left-arm convention: x out to his side, -y front, +z up; chest space) =====================================
DOWN = ((0.15, 0.02, -1), (0.08, -0.15, -1))
RELAX_PALM = (-1, 0.15, 0)
GUARD_UP = (0.32, -0.25, -0.9)                    # boxing guard: elbow tucked, fist before the chin
GUARD_FO = (-0.28, -0.6, 0.75)


def relaxed_arms(P, t, sw=0.0, curl=22):
    for sd, sg in (("L", 1), ("R", -1)):
        a = sw * sg
        P.arm(sd, (0.15, 0.02 + a, -1), (0.08, -0.15 + a * 1.2, -1), (0.05, -0.12 + a * 1.2, -1), RELAX_PALM)
        P.fingers(sd, curl, thumb=curl * 0.5)


def breath(t, period=4.0):
    return wave(t, period)


def stance_feet(P, kind, u=1.0, **kw):
    """foot placements: square (rest), fight (left foot forward), archer (side-on to his left), wide. While u runs
    from 0 to 1 the feet step into place one after the other (left first), lifted, so they never slide"""
    goal = {"fight": (((0.03, -0.17, 0), 12), ((-0.06, 0.17, 0), -30)),
            "archer": (((0.12, 0.05, 0), 35), ((-0.14, -0.03, 0), 10)),
            "wide": (((0.12, -0.04, 0), 18), ((-0.12, 0.04, 0), -18))}.get(kind)
    if goal is None:
        P.foot("L"); P.foot("R"); return
    for sd, g, (a, b) in (("L", goal[0], (0.0, 0.6)), ("R", goal[1], (0.4, 1.0))):
        v = _e(min(max((u - a) / (b - a), 0.0), 1.0), "s") if u < 1 else 1.0
        off = lerp((0, 0, 0), g[0], v)
        P.foot(sd, (off[0], off[1], 0.06 * math.sin(math.pi * v)), yaw=lerp(0, g[1], v))


def look_fwd(chest_yaw, hips_yaw=0.0, k=0.85):
    """head yaw that keeps the eyes on the front while the trunk turns"""
    return -(chest_yaw + hips_yaw) * k


# ==== LOCOMOTION =============================================================================================================
def idle_breathe(P, t):
    b = breath(t, 4.0); sway = wave(t, 4.0, 0.15)
    P.trunk(cog=(0.012 * sway, 0, -0.012 + 0.003 * b), hips=(0, 1.2 * sway, 0), chest=(-1.4 * b, -0.8 * sway, 0.6 * sway),
           neck=(0.6 * b, 0, 0), head=(-0.5 * b, 0.6 * sway, 2.0 * wave(t, 4.0, 0.4)))
    P.foot("L"); P.foot("R"); P.legfix()
    P.shrug("L", 1.5 * b); P.shrug("R", 1.5 * b)
    relaxed_arms(P, t, sw=0.012 * wave(t, 4.0, 0.3))
    bl = blink(t, (1.1, 3.05))
    P.face(blink_L=bl, blink_R=bl, mouth_press=0.1)


def idle_battle_ready(P, t):
    b = wave(t, 1.5); w = wave(t, 3.0)
    P.trunk(cog=(0.02 * w, 0.01, -0.085 + 0.006 * b), hips=(4, 1.5 * w, -18), chest=(7 - 1.6 * b, -1.0 * w, -10 + 2 * w),
           neck=(-2, 0, 0), head=(-3 + 0.8 * b, 0, look_fwd(-10, -18, 0.9) - 2 * w))
    stance_feet(P, "fight"); P.legfix()
    P.shrug("L", 4 + 1.2 * b, 4); P.shrug("R", 4 + 1.2 * b, 4)
    for sd, ph in (("L", 0.0), ("R", 0.2)):
        bob = 0.04 * wave(t, 1.5, ph)
        fwd = 0.12 if sd == "L" else 0.0
        P.arm(sd, (GUARD_UP[0], GUARD_UP[1] - fwd + bob, GUARD_UP[2]), (GUARD_FO[0], GUARD_FO[1] - fwd, GUARD_FO[2] + bob),
              (-0.2, -0.75, 0.62), (-0.55, 0.1, -0.6))
        P.fingers(sd, 88, thumb=45)
    bl = blink(t, (0.9, 2.4))
    P.face(brow_angry=0.45, mouth_press=0.35, blink_L=bl, blink_R=bl)


WALK_T, WALK_STEP = 32 / FPS, 0.66
RUN_T, RUN_STEP = 16 / FPS, 1.12
SPRINT_T, SPRINT_STEP = 12 / FPS, 1.42


def gait_foot(P, sd, t, T, step, stance, lift, phase, run=False):
    """world-space foot for a gait whose root moves at 2*step/T toward -Y: planted while in stance (no slide)"""
    s = P.s
    v = 2 * step * s / T
    x = P.L[sd]["ank"].x * (0.92 if not run else 0.75)
    ph = t / T + phase
    n = math.floor(ph); u = ph - n
    ts = (n - phase) * T                                                  # time of this cycle's foot strike
    ahead = stance * step * s                                             # strike lands this far ahead of the root
    ya = -v * ts - ahead                                                  # planted spot (world y)
    z0 = P.L[sd]["ank"].z
    if u < stance:
        a = u / stance
        if run:
            pitch = K(a, [(0, -6), (0.25, 0), (0.6, 0), (1.0, 38, "i2")])
            piv = "heel" if a < 0.2 else "ball"
        else:
            pitch = K(a, [(0, -16), (0.16, 0, "o2"), (0.62, 0), (1.0, 32, "i2")])
            piv = "heel" if a < 0.16 else "ball"
        P.foot(sd, world=(x, ya, z0), pitch=pitch, pivot=piv)
        return
    a = (u - stance) / (1 - stance)
    y0, y1 = ya, ya - v * T
    if run:
        y = lerp(y0 + 0.05 * s, y1, _e(min(max((a - 0.12) / 0.88, 0), 1), "s"))
        z = lift * s * math.sin(math.pi * min(a / 0.85, 1.0)) ** 0.8
        pitch = K(a, [(0, 38), (0.3, 55), (0.75, 0), (1.0, -6)])
    else:
        y = lerp(y0, y1, _e(a, "s"))
        z = lift * s * math.sin(math.pi * a) ** 1.4 + 0.02 * s * math.sin(math.pi * a)
        pitch = K(a, [(0, 32), (0.35, 5), (0.8, -12), (1.0, -16)])
    P.foot(sd, world=(x, y, z0 + z), pitch=pitch, pivot="ball" if a < 0.3 else "ankle")


def _gait(P, t, T, step, stance, lift, lean, bob, swing, run):
    s = P.s
    v = 2 * step * s / T
    P.root((0, -v * t / s * s, 0))
    u = t / T
    c = math.cos(2 * math.pi * u)
    hz = -bob * math.cos(4 * math.pi * (u - (0.0 if run else 0.0)))
    if run:                                                               # highest in flight, lowest just after strike
        hz = bob * math.cos(4 * math.pi * (u - stance / 2 - 0.25))
    P.trunk(cog=(0.02 * (0.3 if run else 1.0) * math.cos(2 * math.pi * (u - stance / 2)), -0.02 * lean / 8,
                -0.035 - (0.05 if run else 0.0) + hz),
           torso=(lean, 0, 0), hips=(0, -4 * math.cos(2 * math.pi * (u - stance / 2)), -(7 if run else 6) * c),
           chest=(1 + (2 if run else 0) * abs(c), 1.5 * math.cos(2 * math.pi * (u - stance / 2)), (9 if run else 5) * c),
           neck=(0, 0, 0), head=(-lean * 0.7, 0, -(3 if run else 1) * c))
    gait_foot(P, "L", t, T, step, stance, lift, 0.0, run)
    gait_foot(P, "R", t, T, step, stance, lift, 0.5, run)
    P.legfix()
    for sd, sg in (("L", 1), ("R", -1)):
        lag = 0.06
        a = swing * math.cos(2 * math.pi * (u - 0.5 - lag)) * sg           # left arm forward when the right leg is
        if run:
            P.arm(sd, (0.2, 0.15 + 0.85 * a, -0.9 - 0.2 * abs(a)), (0.15, -0.95 + 0.45 * a, 0.35 - 0.5 * a),
                  (0.08, -0.9 + 0.4 * a, 0.45 - 0.5 * a), (-0.9, 0.2, -0.3))
            P.fingers(sd, 65, thumb=40)
        else:
            P.arm(sd, (0.14, 0.04 + 0.45 * a, -1), (0.08, -0.2 + 0.75 * a - 0.12 * max(-a, 0), -1),
                  (0.05, -0.15 + 0.7 * a, -1), RELAX_PALM)
            P.fingers(sd, 28, thumb=15)


def walk(P, t):
    _gait(P, t, WALK_T, WALK_STEP, 0.6, 0.06, 3, 0.012, 0.32, False)
    bl = blink(t, (0.7,))
    P.face(blink_L=bl, blink_R=bl, mouth_press=0.1)


def run(P, t):
    _gait(P, t, RUN_T, RUN_STEP, 0.38, 0.30, 10, 0.03, 0.7, True)
    P.face(brow_angry=0.3, mouth_press=0.2, jaw_open=0.15)


def sprint(P, t):
    _gait(P, t, SPRINT_T, SPRINT_STEP, 0.32, 0.38, 17, 0.035, 0.95, True)
    P.face(brow_angry=0.5, jaw_open=0.3, mouth_wide=0.25)


def turn_180(P, t):
    """step-turn to his left in place: a small counter-turn, then the head and eyes lead, the chest and hips follow;
    three steps (left opens, right crosses round, left closes) carry the feet through 180 degrees without sliding"""
    yaw = K(t, [(0.0, 0), (0.18, -6), (0.55, 70, "i2"), (1.1, 180, "o")])
    P.root(yaw=yaw)
    lead = K(t, [(0, 0), (0.12, -4), (0.4, 38), (0.85, 25), (1.25, 0)])
    P.trunk(cog=(0, 0, -0.03 - 0.03 * math.sin(math.pi * ease(t, 0.15, 1.3))), hips=(0, 0, 0.3 * lead),
            chest=(2, 0, 0.6 * lead), head=(0, 0, 0.9 * lead))

    def place(sd, steps):
        """steps: [(t0, t1, angle at the end)] about the turning point; the foot is planted between steps"""
        a = 0.0
        for t0, t1, a1 in steps:
            if t <= t0:
                break
            u = ease(t, t0, t1)
            if u < 1:
                ang = lerp(a, a1, u); lift = 0.09 * P.s * math.sin(math.pi * u); pit = 8 * math.sin(math.pi * u)
                break
            a = a1
        else:
            u = 1
        if t <= steps[0][0] or u >= 1:
            ang, lift, pit = a, 0.0, 0.0
        r = P.L[sd]["ank"]; c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        P.foot(sd, world=(r.x * c - r.y * s_, r.x * s_ + r.y * c, r.z + lift), yaw=ang - yaw, pitch=pit)
    place("L", [(0.3, 0.62, 95), (1.0, 1.3, 180)])                        # the inside foot opens, later closes
    place("R", [(0.6, 1.02, 180)])                                        # the outside foot swings round
    P.legfix()
    relaxed_arms(P, t, sw=0.15 * math.sin(math.pi * ease(t, 0.2, 1.3)))
    P.face(blink_L=blink(t, (0.3,)), blink_R=blink(t, (0.3,)))


# ==== FIGHT: archery =========================================================================================================
BOW_LOW, BOW_UP, BOW_FOLLOW = moves.BOW_LOW, moves.BOW_UP, moves.BOW_FOLLOW
NOCK, SET, ANCHOR, LOOSE = moves.NOCK, moves.SET, moves.ANCHOR, moves.LOOSE


def _archer(P, u, t, tense=0.0):
    stance_feet(P, "archer", u)
    P.trunk(cog=(0.01 * u, 0, -0.04 * u), hips=(0, 0, 8 * u), chest=(-3 * tense, 0, 6 * u), head=(0, 0, 72 * u))
    P.legfix()


def _bow_hand(P, pose, up=1.0):
    up_d, fo_d, _ = pose
    P.arm("L", up_d, fo_d, space="root")
    P.grip("L", lerp((0.1, -0.35, 0.93), (0.05, 0.0, 1.0), up), space="root")     # the bow stands upright
    P.fingers("L", 82, thumb=50)


def _string_hand(P, pose, curl=55):
    up_d, fo_d, ha = pose
    P.arm("R", up_d, fo_d, ha, (0, 1, 0), space="root")
    P.fingers("R", curl, thumb=30)


def bow_draw(P, t):
    s = ease(t, 0.0, 0.45)
    c = ease(t, 0.85, 1.45)
    _archer(P, s, t, tense=c)
    up = K(t, [(0.3, 0), (0.8, 1.04, "s"), (0.92, 1.0)])                    # bow arm rises, a touch of overshoot
    _bow_hand(P, lerp(BOW_LOW, BOW_UP, up), min(up, 1))
    a = ease(t, 0.05, 0.38); b = ease(t, 0.38, 0.85)
    r = lerp(lerp(lerp(moves.DOWN, NOCK, a), SET, b), ANCHOR, _e(c, "o2"))
    shake = 0.004 * wave(t, 0.23) * ease(t, 1.45, 1.6)
    r = (r[0], r[1], (r[2][0], r[2][1], r[2][2] + shake))
    _string_hand(P, r, K(t, [(0, 20), (0.35, 50), (1.4, 58)]))
    P.face(brow_angry=K(t, [(0.4, 0.1), (1.4, 0.6)]), mouth_press=K(t, [(0.8, 0), (1.4, 0.55)]),
           blink_L=blink(t, (0.2,)), blink_R=blink(t, (0.2,)) + 0.25 * c)


def bow_release(P, t):
    f = _e(min(t / 0.1, 1.0), "o")
    rec = math.sin(math.pi * ease(t, 0.0, 0.35))
    _archer(P, 1.0, t, tense=1 - ease(t, 0.1, 0.6))
    P.rot("chest", (-2 * rec, 0, 2 * rec))
    _bow_hand(P, lerp(BOW_UP, BOW_FOLLOW, ease(t, 0.0, 0.3)), 1.0)
    pose = lerp(ANCHOR, LOOSE, f)
    pose = lerp(pose, lerp(ANCHOR, LOOSE, 0.85), ease(t, 0.35, 0.8))       # settles a little after the snap
    _string_hand(P, pose, lerp(58, 0, _e(min(t / 0.06, 1), "o")) + 18 * ease(t, 0.4, 0.8))
    P.face(brow_angry=lerp(0.6, 0.3, ease(t, 0.2, 0.8)), mouth_press=lerp(0.55, 0.0, ease(t, 0.05, 0.4)),
           jaw_open=0.12 * f * (1 - ease(t, 0.3, 0.8)), blink_L=blink(t, (0.02,), 0.12), blink_R=blink(t, (0.02,), 0.12))


QUIVER = ((0.45, 0.25, 0.85), (-0.5, 0.35, 0.8), (-0.4, 0.4, 0.82))          # hand over his right shoulder to the quiver


def bow_rapid_fire(P, t):
    """three arrows in 3 s: reach to the quiver, nock, quick draw to the chin, loose; the bow arm never drops"""
    _archer(P, ease(t, 0, 0.3), t, tense=0.6)
    _bow_hand(P, lerp(BOW_LOW, BOW_UP, ease(t, 0.0, 0.4)), ease(t, 0.0, 0.4))
    cyc = 0.95
    i = min(int(t / cyc), 2); u = t - i * cyc
    if i == 0 and u < 0.3:
        src = moves.DOWN
    else:
        src = LOOSE
    q = ease(u, 0.0, 0.25); n = ease(u, 0.3, 0.48); d = ease(u, 0.5, 0.72); rl = ease(u, 0.76, 0.82)
    pose = lerp(lerp(lerp(lerp(src, QUIVER, q), SET, n), ANCHOR, _e(d, "o2")), LOOSE, rl)
    if t > 3 * cyc - 0.1:
        pose = lerp(pose, lerp(LOOSE, SET, 0.4), ease(t, 3 * cyc - 0.05, 3 * cyc + 0.2))
    _string_hand(P, pose, 60 if rl < 0.5 else lerp(60, 5, rl))
    kick = math.sin(math.pi * ease(u, 0.76, 0.95))
    P.rot("chest", (-1.5 * kick, 0, 1.5 * kick))
    P.face(brow_angry=0.6, mouth_press=0.45, blink_L=blink(t, (1.7,)), blink_R=blink(t, (1.7,)))


def chariot_stance_archer(P, t):
    """3 s loop: wide flexed stance on a moving chariot floor, hips absorb the bumps, the head stays level"""
    bump = 0.018 * wave(t, 0.75) + 0.012 * wave(t, 1.5, 0.3) + 0.006 * wave(t, 0.5, 0.1)
    sway = wave(t, 1.5) * 0.8 + 0.3 * wave(t, 3.0, 0.2)
    stance_feet(P, "wide")
    P.trunk(cog=(0.035 * sway, 0, -0.11 + bump), hips=(5, -3 * sway, 6), chest=(4 - 120 * bump, 2.5 * sway, 4 + 2 * wave(t, 3.0)),
           neck=(0, -1.2 * sway, 0), head=(-2 + 60 * bump, -1.5 * sway, 30 + 6 * wave(t, 3.0, 0.4)))
    P.legfix()
    _bow_hand(P, lerp(BOW_LOW, BOW_UP, 0.35 + 0.03 * wave(t, 1.5, 0.25)), 0.4)
    P.shrug("R", 3)
    hold = lerp(NOCK, SET, 0.25)
    hold = (hold[0], hold[1], (hold[2][0], hold[2][1], hold[2][2] + 0.03 * wave(t, 1.5, 0.35)))
    _string_hand(P, hold, 50)
    bl = blink(t, (1.2,))
    P.face(brow_angry=0.35, mouth_press=0.3, blink_L=bl, blink_R=bl)


# ==== FIGHT: blades, maces, spear, discus ====================================================================================
def _fight_body(P, cog, hips, chest, head_extra=(0, 0, 0), lf=None, rf=None, u=1.0):
    P.trunk(cog=cog, hips=hips, chest=chest,
           head=(head_extra[0], head_extra[1], look_fwd(chest[2], hips[2]) + head_extra[2]))
    if lf is None:
        stance_feet(P, "fight", u)
    else:
        P.foot("L", lf[0], yaw=lf[1], pitch=lf[2] if len(lf) > 2 else 0, pivot="ball")
        P.foot("R", rf[0], yaw=rf[1], pitch=rf[2] if len(rf) > 2 else 0, pivot="ball")
    P.legfix()


# a key = (time, dict(cog, hips, chest, hand (dir, ext, hint), blade, off (dir, ext, hint)), ease)
def _keys_at(t, keys, name, default=None):
    ks = [(k[0], k[1][name], k[2] if len(k) > 2 else "s") for k in keys if name in k[1]]
    if not ks:
        return default
    return K(t, ks)


def _norm_dirs(h):
    return (tuple(nrm(h[0])), h[1], tuple(nrm(h[2])))


SWORD_KEYS = [
    (0.00, dict(cog=(0, 0.01, -0.08), hips=(3, 0, -18), chest=(6, 0, -10), hand=((0.25, -0.85, -0.15), 0.72, (0.7, 0.3, -0.6)),
                blade=(-0.25, -0.6, 0.76), off=((0.35, -0.6, -0.4), 0.7, (0.6, 0.4, -0.6)))),
    # hit 1: anticipation, coil to his right, sword cocked over the right shoulder
    (0.34, dict(cog=(-0.03, 0.06, -0.06), hips=(0, 0, -32), chest=(-4, -6, -42), hand=((0.45, 0.25, 0.86), 0.62, (0.9, 0.1, 0.2)),
                blade=(-0.2, 0.75, 0.6), off=((0.2, -0.9, -0.1), 0.75, (0.6, 0.2, -0.7)))),
    (0.47, dict(cog=(0.03, -0.08, -0.11), hips=(4, 0, 6), chest=(12, 4, 22), hand=((-0.25, -0.95, -0.05), 0.95, (0.6, 0.2, -0.75)),
                blade=(-0.8, -0.5, -0.25), off=((0.5, 0.2, -0.8), 0.75, (0.6, 0.4, -0.6))), "i"),
    (0.62, dict(cog=(0.04, -0.09, -0.12), hips=(6, 0, 14), chest=(18, 6, 34), hand=((-0.5, -0.65, -0.6), 0.85, (0.3, 0.1, -0.9)),
                blade=(-0.55, 0.25, -0.8), off=((0.55, 0.35, -0.75), 0.75, (0.6, 0.4, -0.6))), "o"),
    # hit 2: rising backhand from low left to high right
    (0.78, dict(cog=(0.03, -0.06, -0.12), hips=(5, 0, 18), chest=(14, 5, 36), hand=((-0.55, -0.6, -0.6), 0.85, (0.3, 0.1, -0.9)),
                blade=(-0.6, 0.2, -0.75)), "s"),
    (0.93, dict(cog=(-0.02, -0.03, -0.09), hips=(2, 0, -10), chest=(4, -4, -18), hand=((0.45, -0.85, 0.28), 0.95, (0.7, 0.3, -0.6)),
                blade=(0.75, -0.45, 0.48)), "i"),
    (1.08, dict(cog=(-0.03, 0.0, -0.08), hips=(0, 0, -20), chest=(-2, -6, -30), hand=((0.65, -0.25, 0.7), 0.85, (0.8, 0.4, -0.3)),
                blade=(0.4, 0.45, 0.8)), "o"),
    # hit 3: overhead cut with a step of the right foot
    (1.38, dict(cog=(0, 0.04, -0.05), hips=(-2, 0, -10), chest=(-12, 0, -8), hand=((0.12, 0.1, 1.0), 0.85, (0.8, -0.1, 0.3)),
                blade=(0.0, 0.9, 0.4), off=((0.2, -0.8, 0.5), 0.7, (0.7, 0.3, -0.6)))),
    (1.60, dict(cog=(0, -0.26, -0.17), hips=(8, 0, 10), chest=(22, 0, 8), hand=((-0.1, -0.95, 0.05), 1.0, (0.7, 0.3, -0.6)),
                blade=(0.0, -0.85, -0.5), off=((0.5, 0.25, -0.8), 0.75, (0.6, 0.4, -0.6))), "i"),
    (1.78, dict(cog=(0, -0.28, -0.19), hips=(10, 0, 10), chest=(28, 0, 8), hand=((-0.05, -0.6, -0.8), 0.9, (0.6, 0.3, -0.7)),
                blade=(0.0, -0.35, -0.94)), "o"),
    (2.15, dict(cog=(0, -0.05, -0.1), hips=(3, 0, -14), chest=(8, 0, -8), hand=((0.25, -0.85, -0.15), 0.72, (0.7, 0.3, -0.6)),
                blade=(-0.25, -0.6, 0.76), off=((0.35, -0.6, -0.4), 0.7, (0.6, 0.4, -0.6)))),
    (2.5, dict(cog=(0, 0.01, -0.08), hips=(3, 0, -18), chest=(6, 0, -10), hand=((0.25, -0.85, -0.15), 0.72, (0.7, 0.3, -0.6)),
               blade=(-0.25, -0.6, 0.76))),
]


def _weapon_clip(P, t, keys, feet, main="R", two=None, off_curl=40, face=None, lag=0.035):
    """shared driver for weapon clips: trunk at t, arms at t - lag (the arm drags behind the body), blade at t - 2 lag"""
    cog = _keys_at(t, keys, "cog"); hips = _keys_at(t, keys, "hips"); chest = _keys_at(t, keys, "chest")
    lf, rf = feet(t) if feet else (None, None)
    _fight_body(P, cog, hips, chest, lf=lf, rf=rf)
    off = "L" if main == "R" else "R"
    hd = _keys_at(t - lag, keys, "hand")
    P.shrug(main, max(0.0, nrm(hd[0]).z) * 12, 6)
    P.armr(main, *_norm_dirs(hd))
    P.grip(main, tuple(nrm(_keys_at(t - 1.6 * lag, keys, "blade"))))
    P.fingers(main, 88, thumb=45)
    if two is not None:
        P.two_hand(off, main, two(t) if callable(two) else two)
        P.fingers(off, 85, thumb=45)
    else:
        od = _keys_at(t - 2 * lag, keys, "off", ((0.3, -0.5, -0.6), 0.75, (0.6, 0.4, -0.6)))
        P.armr(off, *_norm_dirs(od))
        P.hand(off, nrm(od[0]), (-0.4, 0.2, -0.8))
        P.fingers(off, off_curl, thumb=25)
    if face:
        face(t)


def sword_slash_combo(P, t):
    def feet(t):
        st = ease(t, 1.38, 1.6); back = ease(t, 1.95, 2.3)
        u = st * (1 - back)
        lift = 0.1 * math.sin(math.pi * ease(t, 1.38, 1.6)) + 0.08 * math.sin(math.pi * ease(t, 1.95, 2.3))
        r = (lerp((-0.06, 0.17, 0), (-0.08, -0.42, 0), u))
        r = (r[0], r[1], lift)
        rheel = 22 * math.sin(math.pi * ease(t, 0.36, 0.7))                 # the back heel turns out on the first cut
        return ((0.03, -0.17, 0), 12), (r, lerp(-30, 5, u), rheel)
    kiai = lambda t: P.face(brow_angry=0.75, mouth_press=0.3 * (1 - ease(t, 0.4, 0.5)),
                            jaw_open=0.45 * (math.sin(math.pi * ease(t, 0.42, 0.7)) + math.sin(math.pi * ease(t, 1.55, 1.95))),
                            mouth_wide=0.3 * math.sin(math.pi * ease(t, 1.55, 1.95)))
    _weapon_clip(P, t, SWORD_KEYS, feet, face=kiai)


THRUST_KEYS = [
    (0.0, dict(cog=(0, 0.01, -0.08), hips=(3, 0, -18), chest=(6, 0, -10), hand=((0.25, -0.85, -0.15), 0.72, (0.7, 0.3, -0.6)),
               blade=(-0.25, -0.6, 0.76), off=((0.35, -0.6, -0.4), 0.7, (0.6, 0.4, -0.6)))),
    (0.38, dict(cog=(0, 0.08, -0.12), hips=(0, 0, -35), chest=(2, 0, -40), hand=((0.55, 0.5, -0.65), 0.55, (0.6, 0.6, -0.4)),
                blade=(-0.05, -0.95, 0.25), off=((-0.1, -0.95, 0.1), 0.85, (0.6, 0.3, -0.6)))),
    (0.58, dict(cog=(0.01, -0.32, -0.2), hips=(8, 0, 12), chest=(14, 0, 20), hand=((-0.08, -0.97, 0.12), 1.0, (0.6, 0.3, -0.7)),
                blade=(-0.02, -0.92, 0.38), off=((0.35, 0.55, -0.75), 0.85, (0.5, 0.4, -0.7))), "i"),
    (0.72, dict(cog=(0.01, -0.36, -0.22), hips=(10, 0, 16), chest=(16, 0, 24), hand=((-0.1, -0.97, 0.08), 1.0, (0.6, 0.3, -0.7)),
                blade=(-0.02, -0.94, 0.33), off=((0.35, 0.6, -0.7), 0.85, (0.5, 0.4, -0.7))), "o"),
    (0.95, dict(cog=(0.01, -0.3, -0.18), hips=(8, 0, 10), chest=(12, 0, 15), hand=((-0.05, -0.97, 0.1), 0.98, (0.6, 0.3, -0.7)),
                blade=(-0.02, -0.92, 0.38))),
    (1.4, dict(cog=(0, 0.01, -0.08), hips=(3, 0, -18), chest=(6, 0, -10), hand=((0.25, -0.85, -0.15), 0.72, (0.7, 0.3, -0.6)),
               blade=(-0.25, -0.6, 0.76), off=((0.35, -0.6, -0.4), 0.7, (0.6, 0.4, -0.6)))),
]


def _lunge_feet(t, t0, t1, t2, t3, dist=0.42):
    """the front (left) foot steps out between t0 and t1 and back between t2 and t3"""
    u = ease(t, t0, t1) * (1 - ease(t, t2, t3))
    lift = 0.09 * (math.sin(math.pi * ease(t, t0, t1)) + math.sin(math.pi * ease(t, t2, t3)))
    l = lerp((0.03, -0.17, 0), (0.05, -0.17 - dist, 0), u)
    return ((l[0], l[1], lift), 12), ((-0.06, 0.17, 0), -30, 25 * u)


def sword_thrust(P, t):
    _weapon_clip(P, t, THRUST_KEYS, lambda t: _lunge_feet(t, 0.36, 0.58, 0.95, 1.3),
                 face=lambda t: P.face(brow_angry=0.7, jaw_open=0.35 * math.sin(math.pi * ease(t, 0.5, 0.9)), mouth_press=0.3))


SPEAR_KEYS = [
    (0.0, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -25), chest=(6, 0, -28), hand=((0.35, 0.2, -0.9), 0.78, (0.6, 0.6, -0.3)),
               blade=(-0.05, -0.97, 0.22))),
    (0.4, dict(cog=(0, 0.12, -0.12), hips=(0, 0, -38), chest=(0, 0, -45), hand=((0.4, 0.55, -0.72), 0.72, (0.5, 0.7, -0.2)),
               blade=(-0.05, -0.97, 0.2))),
    (0.6, dict(cog=(0.0, -0.34, -0.2), hips=(8, 0, -5), chest=(12, 0, -6), hand=((0.12, -0.75, -0.62), 0.95, (0.6, 0.4, -0.7)),
               blade=(-0.04, -0.98, 0.12)), "i"),
    (0.75, dict(cog=(0.0, -0.38, -0.22), hips=(10, 0, -2), chest=(14, 0, -2), hand=((0.08, -0.82, -0.55), 0.98, (0.6, 0.4, -0.7)),
                blade=(-0.04, -0.98, 0.1)), "o"),
    (1.0, dict(cog=(0.0, -0.3, -0.18), hips=(8, 0, -8), chest=(10, 0, -10), hand=((0.25, -0.4, -0.85), 0.9, (0.6, 0.5, -0.6)),
               blade=(-0.05, -0.97, 0.18))),
    (1.45, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -25), chest=(6, 0, -28), hand=((0.35, 0.2, -0.9), 0.78, (0.6, 0.6, -0.3)),
                blade=(-0.05, -0.97, 0.22))),
]


def spear_thrust(P, t):
    _weapon_clip(P, t, SPEAR_KEYS, lambda t: _lunge_feet(t, 0.38, 0.6, 1.0, 1.4, 0.45), two=0.5,
                 face=lambda t: P.face(brow_angry=0.7, jaw_open=0.4 * math.sin(math.pi * ease(t, 0.5, 0.95)), mouth_wide=0.2))


GADA_OVER_KEYS = [
    (0.0, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -15), chest=(4, 0, -12), hand=((0.4, -0.55, 0.05), 0.55, (0.9, 0.2, -0.3)),
               blade=(0.1, 0.55, 0.83))),                                  # mace on his right shoulder
    (0.45, dict(cog=(0, 0.06, -0.04), hips=(-3, 0, -6), chest=(-14, 0, -4), hand=((0.12, 0.05, 1.0), 0.78, (0.85, -0.1, 0.3)),
                blade=(0.05, 0.75, -0.65))),                               # raised overhead, head hanging behind
    (0.52, dict(cog=(0, 0.07, -0.03), hips=(-4, 0, -6), chest=(-16, 0, -4), hand=((0.12, 0.12, 1.0), 0.78, (0.85, -0.1, 0.3)),
                blade=(0.05, 0.55, -0.83))),
    (0.70, dict(cog=(0, -0.24, -0.24), hips=(12, 0, 0), chest=(34, 0, 0), hand=((0.05, -0.9, -0.42), 0.97, (0.8, 0.2, -0.5)),
                blade=(0.0, -0.78, -0.62)), "i"),                          # crushing blow to the ground before him
    (0.80, dict(cog=(0, -0.25, -0.26), hips=(13, 0, 0), chest=(36, 0, 0), hand=((0.05, -0.88, -0.48), 0.97, (0.8, 0.2, -0.5)),
                blade=(0.0, -0.72, -0.7)), "o"),
    (0.90, dict(cog=(0, -0.24, -0.24), hips=(12, 0, 0), chest=(32, 0, 0), hand=((0.05, -0.9, -0.4), 0.97, (0.8, 0.2, -0.5)),
                blade=(0.0, -0.82, -0.55))),                                 # recoil off the ground
    (1.45, dict(cog=(0, -0.08, -0.12), hips=(5, 0, -10), chest=(10, 0, -8), hand=((0.35, -0.75, -0.2), 0.7, (0.8, 0.3, -0.5)),
                blade=(0.1, -0.2, 0.97))),
    (2.0, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -15), chest=(4, 0, -12), hand=((0.4, -0.55, 0.05), 0.55, (0.9, 0.2, -0.3)),
               blade=(0.1, 0.55, 0.83))),
]


def gada_overhead(P, t):
    _weapon_clip(P, t, GADA_OVER_KEYS, lambda t: _lunge_feet(t, 0.5, 0.7, 1.35, 1.8, 0.3), two=-0.11, lag=0.04,
                 face=lambda t: P.face(brow_angry=0.85, jaw_open=0.6 * math.sin(math.pi * ease(t, 0.6, 1.1)), mouth_wide=0.4,
                                       mouth_press=0.4 * ease(t, 0.1, 0.45) * (1 - ease(t, 0.5, 0.6))))


GADA_SIDE_KEYS = [
    (0.0, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -15), chest=(4, 0, -12), hand=((0.4, -0.55, 0.05), 0.55, (0.9, 0.2, -0.3)),
               blade=(0.1, 0.55, 0.83))),
    (0.5, dict(cog=(-0.05, 0.05, -0.12), hips=(2, -3, -40), chest=(2, -4, -58), hand=((0.65, 0.45, 0.25), 0.72, (0.6, 0.5, -0.6)),
               blade=(0.75, 0.6, 0.25))),                                  # coiled far to his right
    (0.72, dict(cog=(0.04, -0.06, -0.14), hips=(5, 3, 15), chest=(8, 3, 20), hand=((-0.1, -0.97, 0.05), 0.95, (0.6, 0.2, -0.75)),
                blade=(-0.15, -0.98, 0.08)), "i"),
    (0.92, dict(cog=(0.07, -0.08, -0.13), hips=(5, 4, 40), chest=(8, 4, 62), hand=((-0.7, -0.5, -0.1), 0.88, (0.4, 0.4, -0.8)),
                blade=(-0.85, 0.35, 0.1)), "o"),
    (1.3, dict(cog=(0.03, -0.03, -0.11), hips=(4, 0, 15), chest=(6, 0, 20), hand=((-0.2, -0.8, -0.3), 0.8, (0.6, 0.3, -0.7)),
               blade=(-0.3, -0.4, 0.86))),
    (1.8, dict(cog=(0, 0.02, -0.09), hips=(3, 0, -15), chest=(4, 0, -12), hand=((0.4, -0.55, 0.05), 0.55, (0.9, 0.2, -0.3)),
               blade=(0.1, 0.55, 0.83))),
]


def gada_swing_side(P, t):
    def feet(t):
        piv = math.sin(math.pi * ease(t, 0.62, 1.3)) * 0.8 + 0.2 * ease(t, 0.62, 0.9) * (1 - ease(t, 1.2, 1.6))
        return ((0.03, -0.17, 0), 12), ((-0.06, 0.17, 0), lerp(-30, 10, piv), 35 * piv)   # back heel pivots on the ball
    _weapon_clip(P, t, GADA_SIDE_KEYS, feet, two=-0.11, lag=0.045,
                 face=lambda t: P.face(brow_angry=0.8, jaw_open=0.5 * math.sin(math.pi * ease(t, 0.65, 1.1)), mouth_wide=0.3))


def chakra_throw(P, t):
    """the discus spins up on the raised index finger, the arm cocks back and whips forward, the body follows"""
    keys = [
        (0.0, dict(cog=(0, 0, -0.04), hips=(0, 0, -5), chest=(0, 0, -5), hand=((0.35, -0.25, 0.9), 0.85, (0.9, 0.2, -0.2)),
                   off=((0.2, -0.3, -0.9), 0.8, (0.6, 0.4, -0.6)))),
        (0.5, dict(cog=(-0.03, 0.08, -0.07), hips=(-2, 0, -30), chest=(-8, -4, -42), hand=((0.55, 0.55, 0.62), 0.85, (0.8, 0.5, -0.1)),
                   off=((0.1, -0.98, 0.15), 0.9, (0.6, 0.3, -0.6)))),
        (0.68, dict(cog=(0.02, -0.18, -0.12), hips=(6, 0, 12), chest=(14, 4, 22), hand=((-0.05, -0.95, 0.3), 1.0, (0.7, 0.2, -0.6)),
                    off=((0.5, 0.3, -0.8), 0.8, (0.6, 0.5, -0.6))), "i"),
        (0.86, dict(cog=(0.04, -0.22, -0.15), hips=(8, 0, 22), chest=(22, 6, 34), hand=((-0.45, -0.6, -0.65), 0.9, (0.4, 0.2, -0.9)),
                    off=((0.55, 0.45, -0.7), 0.8, (0.6, 0.5, -0.6))), "o"),
        (1.4, dict(cog=(0, -0.08, -0.07), hips=(2, 0, 0), chest=(4, 0, 2), hand=((0.25, -0.6, -0.75), 0.82, (0.6, 0.4, -0.6)),
                   off=((0.25, -0.3, -0.9), 0.8, (0.6, 0.4, -0.6)))),
    ]
    cog = _keys_at(t, keys, "cog"); hips = _keys_at(t, keys, "hips"); chest = _keys_at(t, keys, "chest")
    _fight_body(P, cog, hips, chest, lf=_lunge_feet(t, 0.45, 0.68, 1.05, 1.4, 0.25)[0],
                rf=((-0.06, 0.17, 0), -30, 30 * math.sin(math.pi * ease(t, 0.6, 1.2))))
    hd = _keys_at(t - 0.04, keys, "hand")
    P.shrug("R", max(0.0, nrm(hd[0]).z) * 12, 4)
    P.armr("R", *_norm_dirs(hd))
    rel = t > 0.7
    flick = K(t, [(0, (0, 0, 1)), (0.5, (0, 0.6, 0.8)), (0.7, (0, -0.4, 0.9), "i"), (0.86, (-0.2, -0.7, -0.6), "o"), (1.4, (0.05, -0.3, -0.95))])
    P.hand("R", nrm(lerp(nrm(hd[0]), nrm(flick), 0.7)), (0.3, -0.8, 0.1) if not rel else (-0.5, 0.2, -0.8))
    P.fingers("R", 75 if not rel else lerp(75, 20, ease(t, 0.7, 0.8)), point=not rel, thumb=40)
    od = _keys_at(t - 0.08, keys, "off")
    P.armr("L", *_norm_dirs(od)); P.hand("L", nrm(od[0]), (-0.3, 0.2, -0.9)); P.fingers("L", 30)
    P.face(brow_angry=0.4, smile_L=0.15, smile_R=0.15, jaw_open=0.25 * math.sin(math.pi * ease(t, 0.6, 1.0)))


# ==== FIGHT: unarmed =========================================================================================================
def _fist(P, sd, up, fo, palm=(0, 0, -1)):
    P.arm(sd, up, fo, fo, palm)
    P.fingers(sd, 92, thumb=50)


GUARD_L = ((0.32, -0.45, -0.83), (-0.3, -0.72, 0.62))
GUARD_R = ((0.32, -0.15, -0.93), (-0.3, -0.55, 0.78))
JAB = ((0.05, -0.97, 0.1), (-0.05, -1.0, 0.05))
CROSS = ((-0.1, -0.98, 0.08), (-0.18, -0.98, 0.04))
HOOK_PULL = ((0.75, -0.2, -0.2), (0.3, -0.95, 0.05))
HOOK = ((0.85, -0.45, 0.15), (-0.95, -0.3, 0.05))


def unarmed_punch_combo(P, t):
    """jab, cross, hook in 1.6 s; each punch turns the hips first and snaps back to the guard"""
    jab = K(t, [(0, 0), (0.12, -0.08), (0.24, 1, "i"), (0.31, 1), (0.45, 0, "o")])
    crs = K(t, [(0, 0), (0.42, -0.06), (0.56, 1, "i"), (0.64, 1), (0.8, 0, "o")])
    hpull = K(t, [(0.0, 0), (0.78, 1), (1.1, 0)])
    hk = K(t, [(0.0, 0), (0.86, 0), (1.0, 1, "i"), (1.08, 1), (1.3, 0, "o")])
    hz = -18 + 22 * crs - 30 * hk + 8 * hpull + 4 * jab
    cz = -10 + 30 * crs - 45 * hk + 15 * hpull + 6 * jab
    P.trunk(cog=(0.02 * crs - 0.03 * hk, -0.04 * crs - 0.03 * jab, -0.09 - 0.02 * hk),
           hips=(4, 0, hz), chest=(7 + 4 * crs, 0, cz), head=(-3, 0, look_fwd(cz, hz)))
    jstep = ease(t, 0.08, 0.26) * (1 - ease(t, 0.36, 0.52))               # a short step in with the jab, and back
    jlift = 0.035 * (math.sin(math.pi * ease(t, 0.08, 0.26)) + math.sin(math.pi * ease(t, 0.36, 0.52)))
    P.foot("L", (0.03, -0.17 - 0.06 * jstep, jlift), yaw=12 + 30 * hk, pitch=18 * hk, pivot="ball")
    P.foot("R", (-0.06, 0.17, 0), yaw=-30 + 35 * crs, pitch=28 * crs, pivot="ball")
    P.legfix()
    P.shrug("L", 6 * jab, 8 * jab); P.shrug("R", 6 * crs, 8 * crs)
    lp = lerp(lerp(GUARD_L, JAB, jab), HOOK_PULL, hpull * (1 - hk))
    lp = lerp(lp, HOOK, hk)
    _fist(P, "L", *lp, palm=(0, 0, -1) if hk < 0.5 else (0, 0.2, -1))
    _fist(P, "R", *lerp(GUARD_R, CROSS, crs))
    P.face(brow_angry=0.7, mouth_press=0.5, jaw_open=0.15 * (jab + crs + hk))


def wrestle_grapple(P, t):
    """level change, shoot in, lock both arms round the opponent's waist, then lift with the hips"""
    lv = K(t, [(0, 0), (0.25, 0.25), (0.6, 1, "o"), (1.05, 1), (1.6, 0.45, "s")])
    lift = K(t, [(1.05, 0), (1.5, 1, "o"), (1.6, 1)])
    P.trunk(cog=(0, -0.12 * lv + 0.05 * lift, -0.09 - 0.17 * lv + 0.06 * lift), hips=(8 * lv - 12 * lift, 0, -8 * (1 - lv)),
           chest=(28 * lv - 30 * lift, 0, -5 * (1 - lv)), neck=(-8 * lv, 0, 0), head=(-14 * lv + 8 * lift, 0, 0))
    P.foot("L", (0.06, -0.2 - 0.18 * ease(t, 0.3, 0.6), 0.08 * math.sin(math.pi * ease(t, 0.3, 0.6))), yaw=10)
    P.foot("R", (-0.09, 0.2, 0), yaw=-15, pitch=20 * lv, pivot="ball")
    P.legfix()
    wrap = K(t, [(0, 0), (0.55, 0), (0.95, 1, "o")])
    C = P.wp("DEF-spine.003") + P.chest_q() @ Vector((0, -0.42 * P.s, -0.12 * P.s))
    for sd, sg in (("L", 1), ("R", -1)):
        P.shrug(sd, 8 * lv, 10 * lv)
        shoot = P.wp(f"upper_arm_fk.{sd}") + P.chest_q() @ Vector((0.18 * sg * P.s, -0.5 * P.s, -0.18 * P.s))
        lock = C + P.chest_q() @ Vector((-0.03 * sg * P.s, -0.08 * P.s, 0))
        T = shoot.lerp(lock, wrap)
        ready = P.wp(f"upper_arm_fk.{sd}") + P.chest_q() @ Vector((0.22 * sg * P.s, -0.3 * P.s, -0.35 * P.s))
        T = ready.lerp(T, ease(t, 0.15, 0.55))
        P.reach(sd, T, P._dir(sd, (0.8, 0.2, 0.0), "chest"))
        P.hand(sd, (-0.85, -0.4, 0.0), (-0.2, 0.9, 0.0) if wrap > 0.5 else (-0.3, 0.1, -0.9))
        P.fingers(sd, lerp(30, 75, wrap), thumb=30)
    P.face(brow_angry=0.7, mouth_press=0.6 * (1 - lift), jaw_open=0.5 * lift, mouth_wide=0.4 * lift)


def block_high(P, t):
    g = K(t, [(0, 0), (0.08, -0.1), (0.24, 1, "o"), (0.62, 1), (1.0, 0)])
    imp = math.sin(math.pi * ease(t, 0.26, 0.42))                       # the blow lands at 0.3 s
    P.trunk(cog=(0, 0.06 * g + 0.03 * imp, -0.08 - 0.06 * g - 0.04 * imp), hips=(3, 0, -12), chest=(5 - 6 * g - 4 * imp, 0, -6),
           head=(8 * g + 4 * imp, 0, 14))
    stance_feet(P, "fight"); P.legfix()
    P.shrug("R", 14 * g, 4)
    P.armr("R", *_norm_dirs(lerp(((0.32, -0.2, -0.9), 0.55, (0.8, 0.2, -0.5)), ((-0.15, -0.55, 0.95), 0.66, (0.95, -0.3, 0.1)), g)))
    P.hand("R", lerp((-0.3, -0.6, 0.7), (-1, -0.1, 0.12), g), (0, -0.4, 0.9) if g > 0.5 else (-0.5, 0, -0.8))
    P.fingers("R", 92, thumb=50)
    _fist(P, "L", *lerp(GUARD_L, ((0.3, -0.55, -0.75), (-0.45, -0.6, 0.65)), g))
    P.face(brow_angry=0.6 * g, mouth_press=0.5 * g, blink_L=0.6 * imp, blink_R=0.6 * imp)


def block_low(P, t):
    g = K(t, [(0, 0), (0.08, -0.1), (0.24, 1, "o"), (0.62, 1), (1.0, 0)])
    imp = math.sin(math.pi * ease(t, 0.26, 0.42))
    P.trunk(cog=(0, 0.03 * g, -0.08 - 0.12 * g - 0.03 * imp), hips=(5 + 6 * g, 0, -12), chest=(5 + 14 * g, 0, -6 + 12 * g),
           head=(-6 * g, 0, 14 - 10 * g))
    stance_feet(P, "fight"); P.legfix()
    # the left forearm sweeps down across his front, the right fist chambers at the hip
    P.armr("L", *_norm_dirs(lerp(((0.3, -0.45, -0.85), 0.55, (0.8, 0.3, -0.4)), ((-0.05, -0.75, -0.65), 0.95, (0.9, 0.2, 0.3)), g)))
    P.hand("L", lerp((-0.3, -0.7, 0.6), (0.4, -0.5, -0.75), g), (-0.2, 0.1, -0.95))
    P.fingers("L", 92, thumb=50)
    _fist(P, "R", *lerp(GUARD_R, ((0.25, 0.45, -0.85), (0.1, -0.98, 0.1)), g))
    P.face(brow_angry=0.6 * g, mouth_press=0.5 * g, blink_L=0.5 * imp, blink_R=0.5 * imp)


def _dodge(P, t, side):
    """side +1 his left, -1 his right: a dip the other way, the outside foot steps, the trunk slips off the line"""
    a = K(t, [(0, 0), (0.08, -0.12), (0.26, 1, "o"), (0.55, 1), (0.95, 0)])
    step = K(t, [(0, 0), (0.1, 0), (0.26, 1, "o"), (0.62, 1), (0.92, 0)])
    lead = "L" if side > 0 else "R"; trail = "R" if side > 0 else "L"
    P.trunk(cog=(0.3 * side * a, 0.02 * a, -0.08 - 0.17 * max(a, 0)), hips=(4 * a, -6 * side * a, 8 * side * a),
           chest=(10 * a, -16 * side * a, 6 * side * a), head=(0, 10 * side * a, -10 * side * a))
    lift = 0.08 * (math.sin(math.pi * ease(t, 0.1, 0.26)) + math.sin(math.pi * ease(t, 0.62, 0.92)))
    P.foot(lead, (0.45 * side * step, -0.03 * step, lift), yaw=15 * side * step)
    P.foot(trail, (0, 0, 0), yaw=0, pitch=12 * step, pivot="ball")
    P.legfix()
    out = lerp(DOWN, ((0.75, -0.15, -0.65), (0.65, -0.5, -0.35)), max(a, 0))
    P.arm(lead, *out, None, (0, 0.3, -1))
    _fist(P, trail, *lerp(GUARD_R, ((0.25, -0.6, -0.75), (-0.4, -0.55, 0.72)), max(a, 0)))
    P.fingers(lead, 30)
    P.face(brow_angry=0.45 * a, mouth_press=0.4 * a, brow_up=0.2 * a)


def dodge_left(P, t):
    _dodge(P, t, 1)


def dodge_right(P, t):
    _dodge(P, t, -1)


# ==== FIGHT: hits, falls =====================================================================================================
def hit_react_front(P, t):
    h = K(t, [(0, 0), (0.04, 0), (0.12, 1, "o"), (0.28, 0.85), (0.75, 0.15), (1.0, 0)])
    hd = K(t, [(0, 0), (0.07, 0), (0.17, 1, "o"), (0.34, 0.6), (0.85, 0)])        # the head whips later and settles later
    st = ease(t, 0.1, 0.32)
    P.trunk(cog=(0.0, 0.1 * h + 0.12 * st * (1 - ease(t, 0.55, 0.95)), -0.04 - 0.05 * h), hips=(-6 * h, 2 * h, 4 * h),
           chest=(-16 * h, 3 * h, 8 * h), neck=(-8 * hd, 0, 0), head=(-14 * hd, 4 * hd, 6 * hd))
    stp = ease(t, 0.12, 0.3) * (1 - ease(t, 0.6, 0.9))
    P.foot("L"); P.foot("R", (0, 0.26 * stp, 0.08 * (math.sin(math.pi * ease(t, 0.12, 0.3)) + math.sin(math.pi * ease(t, 0.6, 0.9)))))
    P.legfix()
    fl = K(t, [(0, 0), (0.1, 0), (0.22, 1, "o"), (0.9, 0)])
    for sd in "LR":
        P.shrug(sd, 10 * h)
        P.arm(sd, lerp(DOWN[0], (0.55, -0.6, -0.45), fl), lerp(DOWN[1], (0.45, -0.75, -0.1), fl), None, (0, 0.2, -1))
        P.fingers(sd, lerp(25, 5, fl), spread=8 * fl)
    P.face(brow_sad=0.7 * h, jaw_open=0.45 * hd, blink_L=0.8 * hd, blink_R=0.8 * hd, frown=0.4 * h)


def hit_react_back(P, t):
    h = K(t, [(0, 0), (0.04, 0), (0.12, 1, "o"), (0.28, 0.85), (0.75, 0.15), (1.0, 0)])
    hd = K(t, [(0, 0), (0.07, 0), (0.17, 1, "o"), (0.34, 0.6), (0.85, 0)])
    st = ease(t, 0.1, 0.32)
    P.trunk(cog=(0.0, -0.1 * h - 0.12 * st * (1 - ease(t, 0.55, 0.95)), -0.05 - 0.06 * h), hips=(8 * h, 0, -3 * h),
           chest=(22 * h, 0, -5 * h), neck=(8 * hd, 0, 0), head=(10 * hd, 0, -4 * hd))
    stp = ease(t, 0.12, 0.3) * (1 - ease(t, 0.6, 0.9))
    P.foot("R"); P.foot("L", (0, -0.28 * stp, 0.08 * (math.sin(math.pi * ease(t, 0.12, 0.3)) + math.sin(math.pi * ease(t, 0.6, 0.9)))))
    P.legfix()
    fl = K(t, [(0, 0), (0.1, 0), (0.22, 1, "o"), (0.9, 0)])
    for sd in "LR":
        P.shrug(sd, 8 * h)
        P.arm(sd, lerp(DOWN[0], (0.45, 0.6, -0.65), fl), lerp(DOWN[1], (0.3, 0.75, -0.55), fl), None, (0, 0.6, -0.8))
        P.fingers(sd, lerp(25, 8, fl), spread=8 * fl)
    P.face(brow_sad=0.6 * h, brow_up=0.4 * hd, jaw_open=0.5 * hd, blink_L=0.7 * hd, blink_R=0.7 * hd)


SUPINE_TORSO = (-88, 0, 0)
LYING_FEET = {"L": ((0.05, -0.16, 0.0), 18, -75), "R": ((-0.05, -0.16, 0.0), -18, -75)}   # on his back, toes up
KNEEL_PITCH = 72                                                             # heels up, toes tucked, balls planted


def knockdown_fall(P, t):
    """a heavy blow to the chest: he is rocked onto his heels, stumbles a step back, sits down hard, rolls onto his back;
    the legs swing up with the roll and drop. Ends in the pose get_up starts from."""
    P.legfix_on = t < 0.5
    P.ground_on = t > 0.45
    a = K(t, [(0, 0), (0.05, 0.0), (0.18, 1, "o")])                        # the hit
    sit = K(t, [(0.3, 0), (0.72, 1, "i2")])                                 # seat hits the ground at 0.72
    back = K(t, [(0.72, 0), (1.02, 1, "i2"), (1.1, 0.96), (1.22, 1, "o")])  # back hits at 1.02, a small bounce
    hd = K(t, [(0, 0), (0.08, 0), (0.22, 1, "o"), (0.6, 0.3), (1.05, 1.0, "i2"), (1.15, 0.6), (1.5, 0.75)])
    cog = lerp((0, 0.1 * a, -0.03 * a), (0, 0.62, -0.87), sit)
    cog = lerp(cog, (0, 0.72, -0.79), back)
    tor = lerp((-10 * a, 0, 0), (-28, 0, 0), sit)
    tor = lerp(tor, SUPINE_TORSO, back)
    P.trunk(cog=cog, torso=tor, hips=(22 * sit * (1 - back), 0, 0), chest=(lerp(-8 * a, 20, sit) * (1 - back), 0, 0),
            neck=(12 * sit * (1 - back), 0, 0), head=(-16 * hd + 28 * sit * (1 - back) + 10 * back, 0, 12 * back))
    stp = ease(t, 0.1, 0.32)
    swing = math.sin(math.pi * ease(t, 1.0, 1.4))                           # legs fly up with the roll, then drop
    out = ease(t, 1.05, 1.5)
    for sd, sg in (("L", 1), ("R", -1)):
        p0 = (0, 0.04 * stp, 0) if sd == "L" else (0, 0.3 * stp, 0.08 * math.sin(math.pi * stp))
        knee = ((0.04 * sg, p0[1], 0.0), 8 * sg, -5)                         # seated, knees up, soles down
        fin = LYING_FEET[sd]
        p = lerp((p0, 0, 0), knee, ease(t, 0.35, 0.72))
        p = lerp(p, fin, out)
        z = p[0][2] + 0.22 * swing * (1.0 if sd == "R" else 0.75)
        P.foot(sd, (p[0][0], p[0][1], z), yaw=p[1], pitch=p[2], pivot="ball" if sd == "R" else "ankle")   # as get_up
    P.legfix()
    fl = K(t, [(0, 0), (0.06, 0), (0.22, 1, "o"), (0.6, 0.6), (0.85, 1.0), (1.3, 0.35)])
    for sd in "LR":
        P.arm(sd, lerp(lerp(DOWN[0], (0.6, -0.65, -0.3), fl), (0.85, 0.05, -0.5), back),
              lerp(lerp(DOWN[1], (0.5, -0.8, 0.1), fl), (0.7, -0.4, -0.6), back), None, (0, 0.3, -1))
        P.fingers(sd, lerp(25, 5, fl), spread=6 * fl)
    P.face(brow_sad=0.7, jaw_open=0.5 * hd * (1 - ease(t, 1.3, 1.6)) + 0.15, blink_L=0.6 * back + 0.3, blink_R=0.6 * back + 0.3, frown=0.4)


def get_up(P, t):
    """from his back: sits up, plants the right hand and left foot, rises onto the right knee, stands and settles"""
    P.legfix_on = t > 1.7
    P.ground_on = t < 1.9
    sit = K(t, [(0.1, 0), (0.6, 1, "s")])
    kneel = K(t, [(0.8, 0), (1.3, 1, "s")])
    up = K(t, [(1.4, 0), (2.1, 1, "o2")])
    cog = lerp((0, 0.72, -0.79), (0, 0.5, -0.84), sit)
    cog = lerp(cog, (0.02, 0.12, -0.5), kneel)
    cog = lerp(cog, (0, 0.0, -0.02), up)
    tor = lerp(SUPINE_TORSO, (-10, 0, 0), sit)
    tor = lerp(tor, (18, 0, 0), kneel)
    tor = lerp(tor, (0, 0, 0), up)
    P.trunk(cog=cog, torso=tor, hips=(lerp(30, 10, kneel) * sit * (1 - up), 0, -10 * kneel * (1 - up)),
            chest=(lerp(20, 8, kneel) * sit * (1 - up) + 4 * math.sin(math.pi * up), 0, 0),
            head=(lerp(10 * (1 - sit), -10, sit) * (1 - up), 0, 12 * (1 - sit)))
    for sd, sg in (("L", 1), ("R", -1)):
        lying = LYING_FEET[sd]
        tuck = ((0.06 * sg, 0.42, 0.0), 8 * sg, -5)
        kn = ((0.05, 0.0, 0.0), 8, 0) if sd == "L" else ((-0.06, 0.55, 0.0), 0, 60)   # right knee down, toes tucked
        p = lerp(lying, tuck, ease(t, 0.25, 0.75))
        p = lerp(p, kn, kneel)
        p = lerp(p, ((0, 0, 0), 0, 0), up if sd == "R" else ease(t, 1.5, 2.05))
        lift = 0.07 * math.sin(math.pi * ease(t, 1.55, 1.95)) if sd == "R" else 0.0
        lift += 0.05 * math.sin(math.pi * ease(t, 0.25, 0.75))             # the legs draw up off the floor
        P.foot(sd, (p[0][0], p[0][1], p[0][2] + lift), yaw=p[1], pitch=p[2], pivot="ball" if sd == "R" else "ankle")
    P.legfix()
    push = K(t, [(0.3, 0), (0.6, 1), (1.3, 1), (1.6, 0)])
    knee_h = K(t, [(0.9, 0), (1.25, 1), (1.7, 1), (2.0, 0)])
    for sd in "LR":
        base = lerp(((0.85, 0.05, -0.5), (0.7, -0.4, -0.6)), DOWN, ease(t, 0.0, 0.4) * 0.5 + 0.5 * up)
        P.arm(sd, *base, None, (0, 0.3, -1))
    if push > 0.01:
        G0 = Vector((-0.34 * P.s, lerp(0.85, 0.35, ease(t, 0.6, 1.2)) * P.s, 0.07 * P.s))
        W = P.wp("hand_fk.R")
        P.reach("R", W.lerp(G0, push), Vector((-0.3, 0.8, 0.3)))
        P.hand("R", lerp((0.1, -0.3, -0.95), (-0.2, -0.95, -0.1), push), (0, 0, -1))
    if knee_h > 0.01:
        Kp = P.wp("DEF-shin.L") + Vector((0, -0.04 * P.s, 0.06 * P.s))
        W = P.wp("hand_fk.L")
        P.reach("L", W.lerp(Kp, knee_h), Vector((0.7, 0.2, 0.2)), avoid=False)
        P.hand("L", (0.2, -0.9, -0.3), (0, 0, -1))
    P.fingers("L", lerp(20, 10, knee_h)); P.fingers("R", lerp(25, 5, push))
    P.face(brow_sad=0.4 * (1 - up), brow_angry=0.5 * up, mouth_press=0.5, jaw_open=0.2 * sit * (1 - kneel),
           blink_L=blink(t, (0.15, 1.9)), blink_R=blink(t, (0.15, 1.9)))


PRONE_TORSO = (88, 0, 4)


def death_fall(P, t):
    """struck in the chest: rocks back a step, the knees give and he drops onto them (the feet stay, toes tucked),
    sways, and topples forward onto his chest; the arms trail limp, the head turns aside, the eyes close"""
    P.legfix_on = t < 0.5
    P.ground_on = t > 0.6
    hit = K(t, [(0, 0), (0.05, 0), (0.18, 1, "o"), (0.5, 0.6), (0.9, 0)])
    knees = K(t, [(0.5, 0), (1.02, 1, "i2"), (1.09, 0.96), (1.18, 1)])        # knees hit the ground at 1.02
    sway = math.sin(math.pi * ease(t, 1.05, 1.45))
    topple = K(t, [(1.35, 0), (1.85, 1, "i"), (1.92, 0.97), (2.0, 1, "o")])   # chest hits at 1.85
    cog = lerp((0, 0.08 * hit, -0.04 * hit), (0, -0.36, -0.45), knees)
    cog = (cog[0], cog[1] + 0.04 * sway, cog[2])
    cog = lerp(cog, (0, -1.0, -0.86), topple)
    tor = lerp((-10 * hit, 0, 0), (6, 0, 0), knees)
    tor = (tor[0] - 6 * sway, 0, tor[2])
    tor = lerp(tor, PRONE_TORSO, topple)
    hd = K(t, [(0, 0), (0.06, 0), (0.2, 1, "o"), (0.6, 0.2), (1.1, -0.6), (1.4, -0.4), (1.88, -1, "i"), (2.0, -0.8)])
    P.trunk(cog=cog, torso=tor, chest=(-12 * hit * (1 - knees) + 14 * knees * (1 - topple), 0, 4 * knees),
            neck=(-8 * hit * (1 - knees) + 10 * knees * (1 - topple), 0, 0),
            head=(-18 * hd * (1 - topple) - 10 * topple, 6 * knees * (1 - topple), lerp(0, -70, ease(t, 1.5, 1.9))))
    stp = ease(t, 0.1, 0.32)
    for sd in "LR":
        base = (0, 0, 0) if sd == "L" else (0, 0.18 * stp, 0.07 * math.sin(math.pi * stp))
        P.foot(sd, base, pitch=KNEEL_PITCH * knees, pivot="ball")
    P.legfix()
    fl = K(t, [(0, 0), (0.05, 0), (0.18, 1, "o"), (0.8, 0.1)])
    trail = K(t, [(1.4, 0), (1.75, 1, "i"), (2.0, 0, "o")])                    # arms lag behind the falling trunk, then flop
    flop = ease(t, 1.8, 2.05)
    for sd in "LR":
        u = lerp(DOWN[0], (0.5, -0.6, -0.6), fl)
        f = lerp(DOWN[1], (0.4, -0.75, -0.4), fl)
        u = lerp(u, (0.22, 0.05, -1), knees * (1 - fl))
        f = lerp(f, (0.15, -0.05, -1), knees * (1 - fl))
        u = lerp(u, (0.3, 0.5, -0.8), trail)
        f = lerp(f, (0.2, 0.6, -0.78), trail)
        u = lerp(u, (0.42, -0.04, -0.9), flop)
        f = lerp(f, (0.3, -0.1, -0.95), flop)
        P.arm(sd, u, f, None, (0, 0.4, -1))
        P.fingers(sd, lerp(25, 12, fl))
    shut = ease(t, 1.6, 2.1)
    P.face(brow_sad=0.6 * (1 - shut), jaw_open=0.4 * max(hd, 0) + 0.2, blink_L=0.4 + 0.6 * shut, blink_R=0.4 + 0.6 * shut, frown=0.3)


def battle_cry(P, t):
    """crouches and fills the lungs, then throws the chest up, fists high, a full roar held with a tremble"""
    ld = K(t, [(0, 0), (0.45, 1, "s"), (0.6, 1.05)])
    cry = K(t, [(0.55, 0), (0.75, 1, "o"), (1.7, 1), (2.2, 0.15, "s")])
    tr = 0.006 * math.sin(2 * math.pi * 13 * t) * cry
    P.trunk(cog=(0, 0.02 * cry, -0.08 * ld * (1 - cry) - 0.06 * cry), hips=(6 * ld * (1 - cry), 0, -10),
           chest=(14 * ld * (1 - cry) - 12 * cry + 300 * tr, 0, -6), neck=(-6 * cry, 0, 0), head=(6 * ld * (1 - cry) - 20 * cry, 0, 8))
    stance_feet(P, "wide", ease(t, 0, 0.5)); P.legfix()
    P.shrug("R", 18 * cry); P.shrug("L", 8 * cry, 4 * cry)
    rd = lerp(((0.3, -0.35, -0.85), (-0.1, -0.8, 0.5)), ((0.3, -0.05, 0.95), (0.05, -0.3, 0.95)), cry)
    _fist(P, "R", *rd, palm=(0, 1, 0))
    ldd = lerp(((0.35, -0.2, -0.9), (0.3, -0.7, -0.3)), ((0.75, -0.2, -0.4), (0.4, -0.75, 0.5)), cry)
    _fist(P, "L", *ldd, palm=(0, 0, -1))
    P.face(brow_angry=0.5 * ld + 0.5 * cry, jaw_open=0.95 * cry, mouth_wide=0.7 * cry, mouth_press=0.5 * ld * (1 - cry),
           frown=0.2 * cry)


# ==== ACTING / EMOTION =======================================================================================================
def _face_point(P, fwd=0.1, up=0.06):
    q = P.delta("DEF-spine.006")
    return P.wp("DEF-spine.006") + q @ Vector((0, -fwd * P.s, up * P.s)), q


def emote_grief_collapse(P, t):
    """the news lands: the head drops, hands rise to the face, the knees give and he sinks onto them (feet stay, toes
    tucked), sits back on his heels and folds forward, the shoulders shaking with sobs"""
    P.legfix_on = t < 0.9
    P.ground_on = t > 1.0
    hands = K(t, [(0.2, 0), (1.0, 1, "s")])
    knees = K(t, [(0.9, 0), (1.55, 1, "i2"), (1.62, 0.96), (1.75, 1)])
    fold = K(t, [(1.75, 0), (2.7, 1, "o2")])
    sob = math.sin(2 * math.pi * 2.2 * t) * ease(t, 2.1, 2.5)
    cog = lerp((0, 0, -0.02 - 0.04 * hands), (0, -0.42, -0.46), knees)
    cog = lerp(cog, (0, -0.2, -0.6), fold)
    P.trunk(cog=(cog[0], cog[1], cog[2] + 0.004 * sob), torso=(lerp(0, 6, knees) + 26 * fold, 0, 0),
            chest=(8 * hands + 14 * fold + 2 * sob, 0, 0), neck=(10 * hands + 8 * fold, 0, 0), head=(18 * hands + 4 * fold, 4 * hands, 0))
    for sd in "LR":
        P.foot(sd, pitch=KNEEL_PITCH * knees, pivot="ball")
    P.legfix()
    F, q = _face_point(P, 0.11, 0.05)
    for sd, sg in (("L", 1), ("R", -1)):
        P.shrug(sd, 6 * hands + 3 * sob, 10 * hands)
        P.arm(sd, *DOWN, None, RELAX_PALM)
        if hands > 0.01:
            W0 = P.wp(f"hand_fk.{sd}")
            T = F + q @ Vector((0.045 * sg * P.s, -0.05 * P.s, -0.13 * P.s))
            P.reach(sd, W0.lerp(T, hands), P._dir(sd, (0.7, 0.2, -0.7), "chest"))
            yw = q @ Vector((-0.25 * sg, -0.1, 1.0))
            P.orient_hand(sd, yw.lerp(P.wp(f"hand_fk.{sd}") - P.wp(f"forearm_fk.{sd}"), 1 - hands), q @ Vector((0, 1, 0)))
        P.fingers(sd, lerp(20, 12, hands), spread=4 * hands)
    P.face(brow_sad=K(t, [(0, 0.2), (0.6, 1.0)]), frown=K(t, [(0, 0.1), (0.8, 0.8)]), blink_L=0.35 + 0.5 * hands,
           blink_R=0.35 + 0.5 * hands, jaw_open=0.15 * hands + 0.2 * max(sob, 0), mouth_wide=0.2 * hands)

def emote_rage(P, t):
    """tension builds (fists, shoulders up, heaving breaths), then he explodes forward with a roar and trembles"""
    b = K(t, [(0, 0), (0.9, 1)])
    br = wave(t, 0.6) * b * (1 - ease(t, 1.0, 1.15))
    roar = K(t, [(0.95, 0), (1.15, 1, "o"), (2.0, 1), (2.4, 0.6)])
    tr = math.sin(2 * math.pi * 11 * t) * (0.4 * b + roar)
    P.trunk(cog=(0, -0.08 * roar, -0.04 * b - 0.08 * roar), hips=(4 * b, 0, -8), chest=(6 * b + 16 * roar - 3 * br + 0.6 * tr, 0, -4),
           neck=(6 * roar, 0, 0), head=(4 * b - 8 * roar + 0.5 * tr, 0, 6))
    P.foot("L", (0.04, -0.1 - 0.2 * ease(t, 0.95, 1.15), 0.08 * math.sin(math.pi * ease(t, 0.95, 1.15))), yaw=10)
    P.foot("R", (-0.06, 0.12, 0), yaw=-20)
    P.legfix()
    for sd in "LR":
        P.shrug(sd, 14 * b + 4 * br - 4 * roar, 6 * roar)
        u = lerp(lerp(DOWN[0], (0.35, 0.1, -0.95), b), (0.55, 0.25, -0.8), roar)
        f = lerp(lerp(DOWN[1], (0.15, -0.35, -0.9), b), (0.35, -0.55, -0.75), roar)
        _fist(P, sd, u, f, palm=(-0.8, 0.4, -0.3))
        P.fingers(sd, lerp(20, 95, b), thumb=50)
    P.face(brow_angry=0.6 * b + 0.4 * roar, frown=0.4 * b, mouth_press=0.7 * b * (1 - roar), jaw_open=0.9 * roar,
           mouth_wide=0.75 * roar, blink_L=0.2 * b, blink_R=0.2 * b)


def emote_triumph(P, t):
    """a small dip, then both fists punch to the sky, chest up, a laugh of victory; two bounces as it settles"""
    d = K(t, [(0, 0), (0.3, 1, "s"), (0.42, 0)])
    up = K(t, [(0.3, 0), (0.6, 1, "o"), (1.7, 1), (2.2, 0.75)])
    bounce = 0.02 * math.sin(2 * math.pi * 3.0 * (t - 0.6)) * ease(t, 0.6, 0.8) * (1 - ease(t, 1.4, 1.9))
    P.trunk(cog=(0, 0, -0.07 * d - 0.01 + bounce), hips=(6 * d - 2 * up, 0, 0), chest=(10 * d - 12 * up, 0, 0),
           neck=(-4 * up, 0, 0), head=(4 * d - 16 * up, 0, 4 * math.sin(2 * math.pi * 0.8 * t) * up))
    stance_feet(P, "wide", ease(t, 0, 0.4)); P.legfix()
    for sd, sg in (("L", 1), ("R", -1)):
        P.shrug(sd, 22 * up)
        u = lerp(lerp(DOWN[0], (0.3, -0.25, -0.9), d), (0.45, -0.1, 0.9), up)
        f = lerp(lerp(DOWN[1], (0.1, -0.85, -0.5), d), (0.2, -0.15, 0.97), up)
        _fist(P, sd, u, f, palm=(-0.3, 1, 0))
        P.fingers(sd, lerp(25, 92, max(d, up)), thumb=50)
    sm = ease(t, 0.4, 0.8)
    P.face(smile_L=0.9 * sm, smile_R=0.9 * sm, jaw_open=0.55 * up + 0.15 * abs(math.sin(2 * math.pi * 3 * t)) * up,
           brow_up=0.5 * up, mouth_wide=0.3 * up)


def emote_fear_recoil(P, t):
    """startle: the body snaps back and away, the hands fly up palms out, a step back, then frozen shallow breaths"""
    s = K(t, [(0, 0), (0.1, 0), (0.28, 1, "o"), (0.5, 0.9), (1.8, 0.8)])
    st = ease(t, 0.12, 0.38)
    br = wave(t, 0.4) * ease(t, 0.6, 0.9)
    P.trunk(cog=(0.0, 0.14 * st, -0.05 - 0.1 * s), hips=(-4 * s, 0, -8 * s), chest=(-10 * s + 1.5 * br, 4 * s, -18 * s),
           neck=(6 * s, 0, 0), head=(4 * s, 6 * s, -24 * s))
    P.foot("L")
    P.foot("R", (0.0, 0.34 * st, 0.09 * math.sin(math.pi * st)), yaw=-12 * st)
    P.legfix()
    lag = K(t, [(0, 0), (0.15, 0), (0.33, 1, "o"), (1.8, 0.9)])
    for sd, sg in (("L", 1), ("R", -1)):
        P.shrug(sd, 16 * s, 6 * s)
        reach = 1.0 if sd == "L" else 0.8
        u = lerp(DOWN[0], (0.4, -0.65, -0.35), lag * reach)
        f = lerp(DOWN[1], (0.0, -0.55, 0.85), lag * reach)
        P.arm(sd, u, f, lerp((0.05, -0.12, -1), (0.0, -0.2, 1.0), lag), lerp(RELAX_PALM, (0, -1, 0.15), lag))
        P.fingers(sd, lerp(22, 8, lag) + 3 * br, spread=10 * lag)
    P.face(brow_up=1.0 * s, brow_sad=0.6 * s, jaw_open=0.45 * s, mouth_wide=0.35 * s, blink_L=blink(t, (1.2,)), blink_R=blink(t, (1.2,)))


def emote_prayer_namaste(P, t):
    """the hands rise and meet at the heart, the head bows, the eyes close, a quiet smile; held with breath"""
    j = K(t, [(0.15, 0), (1.0, 1, "s")])
    bow = K(t, [(0.9, 0), (1.5, 1), (2.6, 1), (3.0, 0.5)])
    b = breath(t, 3.0)
    P.trunk(cog=(0, 0, -0.012), chest=(3 * bow - 1.2 * b, 0, 0), neck=(6 * bow, 0, 0), head=(14 * bow, 0, 0))
    P.foot("L"); P.foot("R"); P.legfix()
    C = P.wp("DEF-spine.003", tail=True) + P.chest_q() @ Vector((0, -0.19 * P.s, -0.06 * P.s))
    for sd in "LR":
        P.arm(sd, *DOWN, None, RELAX_PALM)
    if j > 0:
        W = {sd: P.wp(f"hand_fk.{sd}") for sd in "LR"}
        P.palms_together(C, P.chest_q() @ Vector((0, -0.25, 1)), P.chest_q() @ Vector((0, -1, 0)))
        if j < 1:
            for sd in "LR":
                T = P.wp(f"hand_fk.{sd}")
                P.reach(sd, W[sd].lerp(T, j), P._dir(sd, (0.8, 0.3, -0.5), "chest"))
                P.hand(sd, lerp((0.05, -0.12, -1), (-0.05, -0.25, 1), j), lerp(RELAX_PALM, (-1, 0, 0), j))
    for sd in "LR":
        P.fingers(sd, lerp(22, 2, j), thumb=lerp(10, 0, j))
    sh = ease(t, 1.0, 1.4) * (1 - ease(t, 2.7, 3.0))
    P.face(blink_L=0.95 * sh, blink_R=0.95 * sh, smile_L=0.3 * j, smile_R=0.3 * j, brow_sad=0.1 * j)


def emote_bow_respect(P, t):
    """pranam: palms join, a deep bow from the hips with the knees soft, a pause, and an unhurried rise"""
    j = K(t, [(0.1, 0), (0.7, 1, "s")])
    bow = K(t, [(0.6, 0), (1.3, 1, "s"), (2.0, 1), (2.8, 0, "s")])
    P.trunk(cog=(0, 0.1 * bow, -0.03 - 0.05 * bow), torso=(32 * bow, 0, 0), chest=(16 * bow, 0, 0), neck=(6 * bow, 0, 0),
           head=(8 * bow - 6 * bow * ease(t, 2.0, 2.4), 0, 0))
    P.foot("L"); P.foot("R"); P.legfix()
    C = P.wp("DEF-spine.003", tail=True) + P.chest_q() @ Vector((0, -0.19 * P.s, -0.06 * P.s))
    for sd in "LR":
        P.arm(sd, *DOWN, None, RELAX_PALM)
    if j > 0:
        W = {sd: P.wp(f"hand_fk.{sd}") for sd in "LR"}
        P.palms_together(C, P.chest_q() @ Vector((0, -0.25, 1)), P.chest_q() @ Vector((0, -1, 0)))
        if j < 1:
            for sd in "LR":
                T = P.wp(f"hand_fk.{sd}")
                P.reach(sd, W[sd].lerp(T, j), P._dir(sd, (0.8, 0.3, -0.5), "chest"))
                P.hand(sd, lerp((0.05, -0.12, -1), (-0.05, -0.25, 1), j), lerp(RELAX_PALM, (-1, 0, 0), j))
    for sd in "LR":
        P.fingers(sd, lerp(22, 2, j), thumb=lerp(10, 0, j))
    sh = ease(t, 1.0, 1.3) * (1 - ease(t, 2.0, 2.3))
    P.face(blink_L=0.9 * sh, blink_R=0.9 * sh, smile_L=0.2, smile_R=0.2)


def emote_laugh(P, t):
    """a belly laugh: the head goes back, the shoulders pump on each 'ha', the left hand on the belly, the right slaps
    the thigh, then he bends forward with it"""
    on = K(t, [(0, 0), (0.25, 1, "o"), (2.0, 1), (2.4, 0.3)])
    ha = abs(math.sin(2 * math.pi * 2.6 * t)) * on
    fwd = K(t, [(0.9, 0), (1.4, 1), (2.4, 0.5)])
    P.trunk(cog=(0, 0, -0.03 - 0.03 * fwd), hips=(3 * fwd, 0, 0), chest=(-10 * on * (1 - fwd) + 18 * fwd + 3 * ha, 0, 0),
           neck=(-4 * on, 0, 0), head=(-14 * on * (1 - fwd) + 4 * fwd + 2 * ha, 3 * on, 0))
    P.foot("L"); P.foot("R"); P.legfix()
    P.shrug("L", 4 + 6 * ha); P.shrug("R", 4 + 6 * ha)
    B = P.wp("DEF-spine.001") + P.chest_q() @ Vector((0.03 * P.s, -0.16 * P.s, 0.02 * P.s))
    P.arm("L", *DOWN, None, RELAX_PALM)
    W = P.wp("hand_fk.L")
    P.reach("L", W.lerp(B, on), P._dir("L", (0.9, 0.2, -0.4), "chest"))
    P.hand("L", lerp((0.05, -0.12, -1), (-0.9, -0.2, -0.3), on), lerp(RELAX_PALM, (0, 1, 0), on))
    P.fingers("L", 15, thumb=10)
    slap = K(t, [(0.5, 0), (0.8, 1), (0.95, 0.2, "i"), (1.5, 1), (1.65, 0.2, "i"), (2.2, 0)])
    P.arm("R", lerp(DOWN[0], (0.35, 0.05, -0.92), slap), lerp(DOWN[1], (0.5, -0.5, 0.2), slap), None, (0, 0.3, -1))
    P.fingers("R", 10, thumb=10)
    P.face(smile_L=1.0 * on, smile_R=1.0 * on, jaw_open=0.25 + 0.45 * ha, mouth_wide=0.4 * on, blink_L=0.5 * on, blink_R=0.5 * on,
           brow_up=0.3 * on)


def emote_contemplate(P, t):
    """weight on one leg, left arm across the waist holding the right elbow, right fingers at the chin; the head
    tilts and the eyes drift down and aside, a slow blink, a small nod as a thought lands"""
    j = K(t, [(0, 0), (0.8, 1)])
    b = breath(t, 3.0)
    nod = math.sin(math.pi * ease(t, 2.2, 2.7))
    P.trunk(cog=(-0.035 * j, 0, -0.02), hips=(0, 5 * j, -4 * j), chest=(4 * j - b, -3 * j, 4 * j), neck=(4 * j, 0, 0),
           head=(10 * j + 6 * nod, -8 * j, -14 * j + 4 * math.sin(math.pi * ease(t, 1.0, 2.0))))
    P.foot("L", (0.02 * j, -0.04 * j, 0), yaw=12 * j, pitch=10 * j, pivot="ball")
    P.foot("R"); P.legfix()
    for sd in "LR":
        P.arm(sd, *DOWN, None, RELAX_PALM)
    F, q = _face_point(P, 0.12, -0.06)
    W = P.wp("hand_fk.R")
    P.reach("R", W.lerp(F + q @ Vector((0, -0.05 * P.s, -0.08 * P.s)), j), P._dir("R", (0.5, -0.3, -0.8), "chest"))
    P.hand("R", lerp((0.05, -0.12, -1), (0.35, -0.3, 0.9), j), lerp(RELAX_PALM, (0.6, 0.2, 0.1), j))
    P.fingers("R", lerp(20, 50, j), point=j > 0.5, thumb=10)
    E = P.wp("forearm_fk.R")
    W = P.wp("hand_fk.L")
    P.reach("L", W.lerp(E + P.chest_q() @ Vector((0.02 * P.s, -0.02 * P.s, -0.05 * P.s)), j), P._dir("L", (0.7, 0.4, -0.6), "chest"))
    P.hand("L", lerp((0.05, -0.12, -1), (-1, -0.2, 0.1), j), lerp(RELAX_PALM, (0, 0.4, 1), j))
    P.fingers("L", lerp(20, 45, j), thumb=20)
    P.face(brow_angry=0.25 * j, brow_up=0.2 * nod, mouth_press=0.35 * j, frown=0.15 * j, blink_L=0.3 * j + blink(t, (1.6,), 0.35),
           blink_R=0.3 * j + blink(t, (1.6,), 0.35))


def emote_shame_turn_away(P, t):
    """the eyes drop first, then the head and chest turn away to his right, the shoulders fold in and the right hand
    rises to shade the eyes while the right foot steps back to open the turn"""
    e = K(t, [(0, 0), (0.3, 1)])
    turn = K(t, [(0.3, 0), (1.2, 1, "s")])
    hide = K(t, [(0.6, 0), (1.4, 1, "s")])
    P.trunk(cog=(-0.03 * turn, 0.04 * turn, -0.04 * turn), hips=(2 * turn, 0, -14 * turn), chest=(12 * turn, 3 * turn, -24 * turn),
           neck=(8 * turn, 0, -6 * turn), head=(18 * e + 6 * turn, -6 * turn, -18 * turn))
    P.foot("L", (0, 0, 0), yaw=-6 * turn, pitch=12 * turn, pivot="ball")
    stp = ease(t, 0.35, 0.8)
    P.foot("R", (-0.05 * stp, 0.16 * stp, 0.07 * math.sin(math.pi * stp)), yaw=-25 * stp)
    P.legfix()
    for sd in "LR":
        P.shrug(sd, 4 * turn, 14 * turn)
    P.arm("L", lerp(DOWN[0], (0.08, -0.2, -1), turn), lerp(DOWN[1], (-0.25, -0.5, -0.85), turn), None, RELAX_PALM)
    P.fingers("L", 30)
    P.arm("R", *DOWN, None, RELAX_PALM)
    if hide > 0:
        F, q = _face_point(P, 0.12, 0.1)
        W = P.wp("hand_fk.R")
        P.reach("R", W.lerp(F + q @ Vector((-0.05 * P.s, -0.06 * P.s, -0.06 * P.s)), hide), P._dir("R", (0.6, 0.1, -0.8), "chest"))
        P.orient_hand("R", (q @ Vector((0.7, -0.2, 0.7))).lerp(P.wp("hand_fk.R") - P.wp("forearm_fk.R"), 1 - hide), q @ Vector((0, 1, 0)))
    P.fingers("R", lerp(22, 15, hide))
    P.face(brow_sad=0.8 * e, frown=0.5 * turn, blink_L=0.45 * e + 0.4 * hide, blink_R=0.45 * e + 0.4 * hide, mouth_press=0.3 * turn)


def emote_bless(P, t):
    """abhaya mudra: the right hand rises, palm out, fingers up; the left hand opens low (varada); a calm nod"""
    u = K(t, [(0.2, 0), (1.1, 1, "s")])
    nod = math.sin(math.pi * ease(t, 1.5, 2.1))
    b = breath(t, 3.0)
    P.trunk(cog=(0, 0, -0.01), chest=(-2 * u - b, 0, 3 * u), neck=(0, 0, 0), head=(5 * nod - 2 * u, -5 * u, 4 * u))
    P.foot("L"); P.foot("R"); P.legfix()
    P.shrug("R", 4 * u)
    P.arm("R", lerp(DOWN[0], (0.4, -0.4, -0.82), u), lerp(DOWN[1], (0.12, -0.32, 0.94), u),
          lerp((0.05, -0.12, -1), (0.02, 0.05, 1), u), lerp(RELAX_PALM, (0, -1, 0.05), u))
    P.fingers("R", lerp(22, 0, u), spread=lerp(0, 1.5, u), thumb=lerp(10, 5, u))
    P.arm("L", lerp(DOWN[0], (0.35, -0.2, -0.9), u), lerp(DOWN[1], (0.3, -0.75, -0.55), u),
          lerp((0.05, -0.12, -1), (0.2, -0.6, -0.8), u), lerp(RELAX_PALM, (0, -1, 0.3), u))
    P.fingers("L", lerp(22, 3, u), thumb=5)
    sm = ease(t, 0.3, 1.2)
    P.face(smile_L=0.55 * sm, smile_R=0.55 * sm, brow_up=0.2 * sm, mouth_press=0.2, blink_L=blink(t, (0.5, 1.9)), blink_R=blink(t, (0.5, 1.9)))


# ==== registry: name -> (category, seconds, loop, root motion note, function, props for previews) ============================
CLIPS = {
    "bow_draw": ("fight", 1.67, False, None, bow_draw, ["bow"]),
    "bow_release": ("fight", 0.83, False, None, bow_release, ["bow"]),
    "bow_rapid_fire": ("fight", 3.1, False, None, bow_rapid_fire, ["bow"]),
    "sword_slash_combo": ("fight", 2.5, False, None, sword_slash_combo, ["sword"]),
    "sword_thrust": ("fight", 1.4, False, None, sword_thrust, ["sword"]),
    "gada_overhead": ("fight", 2.0, False, None, gada_overhead, ["gada"]),
    "gada_swing_side": ("fight", 1.8, False, None, gada_swing_side, ["gada"]),
    "spear_thrust": ("fight", 1.45, False, None, spear_thrust, ["spear"]),
    "chakra_throw": ("fight", 1.4, False, None, chakra_throw, ["chakra"]),
    "unarmed_punch_combo": ("fight", 1.6, False, None, unarmed_punch_combo, []),
    "wrestle_grapple": ("fight", 1.6, False, None, wrestle_grapple, []),
    "block_high": ("fight", 1.0, False, None, block_high, []),
    "block_low": ("fight", 1.0, False, None, block_low, []),
    "dodge_left": ("fight", 1.0, False, None, dodge_left, []),
    "dodge_right": ("fight", 1.0, False, None, dodge_right, []),
    "hit_react_front": ("fight", 1.0, False, None, hit_react_front, []),
    "hit_react_back": ("fight", 1.0, False, None, hit_react_back, []),
    "knockdown_fall": ("fight", 1.6, False, "torso ends lying on his back, pelvis 0.72 m (scaled) behind the start", knockdown_fall, []),
    "get_up": ("fight", 2.4, False, "starts from the end pose of knockdown_fall, ends standing on the start spot", get_up, []),
    "death_fall": ("fight", 2.2, False, "torso ends lying face down, chest about 0.4 m ahead of the start", death_fall, []),
    "battle_cry": ("fight", 2.2, False, None, battle_cry, []),
    "chariot_stance_archer": ("fight", 3.0, True, None, chariot_stance_archer, ["bow"]),
    "idle_breathe": ("locomotion", 4.0, True, None, idle_breathe, []),
    "idle_battle_ready": ("locomotion", 3.0, True, None, idle_battle_ready, []),
    "walk": ("locomotion", WALK_T, True, "root", walk, []),
    "run": ("locomotion", RUN_T, True, "root", run, []),
    "sprint": ("locomotion", SPRINT_T, True, "root", sprint, []),
    "turn_180": ("locomotion", 1.5, False, "root turns 180 degrees about Z (ends facing +Y)", turn_180, []),
    "emote_grief_collapse": ("emotion", 3.5, False, None, emote_grief_collapse, []),
    "emote_rage": ("emotion", 2.4, False, None, emote_rage, []),
    "emote_triumph": ("emotion", 2.2, False, None, emote_triumph, []),
    "emote_fear_recoil": ("emotion", 1.8, False, None, emote_fear_recoil, []),
    "emote_prayer_namaste": ("emotion", 3.0, False, None, emote_prayer_namaste, []),
    "emote_bow_respect": ("emotion", 2.8, False, None, emote_bow_respect, []),
    "emote_laugh": ("emotion", 2.4, False, None, emote_laugh, []),
    "emote_contemplate": ("emotion", 3.0, False, None, emote_contemplate, []),
    "emote_shame_turn_away": ("emotion", 2.4, False, None, emote_shame_turn_away, []),
    "emote_bless": ("emotion", 2.4, False, None, emote_bless, []),
}
FLOOR_CLIPS = {"knockdown_fall", "get_up", "death_fall", "emote_grief_collapse"}   # skin kept above the floor
MP4_CLIPS = ["bow_draw", "sword_slash_combo", "gada_overhead", "walk", "run", "knockdown_fall", "emote_grief_collapse"]


# ==== baking =================================================================================================================
def frames_of(sec, loop):
    n = int(round(sec * FPS))
    return n + 1 if loop else max(n, 2)                                # loops repeat the first pose on the last frame


def bake_clip(P, name, spec):
    cat, sec, loop, travel, fn, _ = spec
    n = frames_of(sec, loop)
    rec, fx, checks = {}, {}, dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0, lift=0.0)
    prev_ball = {}
    floor = name in FLOOR_CLIPS and getattr(P, "ground_meshes", None)
    if floor:
        for o, idx, arm in P.ground_meshes:
            for m in arm:
                m.show_viewport = True
    lifts = []
    for f in range(n):
        t = f / FPS
        P.begin()
        fn(P, t)
        lifts.append(P.ground() if floor and P.ground_on else 0.0)
        P.apply_face()
        bpy.context.view_layer.update()
        for b in P.touched:
            pb = P.pb[b]
            rec.setdefault(b, {})[f] = (tuple(pb.location), tuple(pb.rotation_quaternion))
        for k, v in P.fx.items():
            fx.setdefault(k, {})
        if P.kb is not None:
            for kb in P.kb[1:]:
                if kb.value > 1e-4 or kb.name in fx:
                    fx.setdefault(kb.name, {})[f] = kb.value
        _measure(P, checks, prev_ball, f)
    if floor:
        for o, idx, arm in P.ground_meshes:
            for m in arm:
                m.show_viewport = False
    checks["lift"] = max(lifts)
    return n, rec, fx, checks


def _measure(P, c, prev, f):
    s = P.s
    for sd in "LR":
        ball = P.wp(f"DEF-toe.{sd}"); heel = P.wp(f"DEF-foot.{sd}"); tip = P.wp(f"DEF-toe.{sd}", tail=True)
        c["ground"] = min(c["ground"], tip.z - P.L[sd]["tip_z"], ball.z - P.L[sd]["ball_z"])
        planted = ball.z < P.L[sd]["ball_z"] + 0.006 * s and tip.z < P.L[sd]["tip_z"] + 0.006 * s
        if sd in prev and planted and prev[sd].z < P.L[sd]["ball_z"] + 0.006 * s:
            v = (ball.xy - prev[sd].xy).length * FPS
            c["slide"] = max(c["slide"], v)
            if v > 0.25:
                c["slide_frames"] += 1
        prev[sd] = ball
        c["knee"] = min(c.get("knee", 9.0), P.wp(f"DEF-shin.{sd}").z)
        hip = P.wp(f"DEF-thigh.{sd}"); ank = P.wp(f"DEF-foot.{sd}")
        if (ank - hip).length > P.L[sd]["leg"] * 1.005:
            c["overstretch"] += 1
    a, b = P.body_capsule()
    ab = b - a
    for sd in "LR":
        for p in (P.wp(f"DEF-hand.{sd}"), P.wp(f"DEF-hand.{sd}", tail=True), (P.wp(f"DEF-forearm.{sd}") + P.wp(f"DEF-hand.{sd}")) / 2):
            u = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            if (p - (a + ab * u)).length < 0.1 * s:
                c["hand_in_body"] += 1
                break


def _fcurve(cb, path, idx, group, vals, tol):
    n = len(vals)
    keep = [0]
    i = 0
    while i < n - 1:
        j = i + 2
        while j < n:
            ok = True
            for m in range(i + 1, j):
                u = (m - i) / (j - i)
                if abs(vals[i] + (vals[j] - vals[i]) * u - vals[m]) > tol:
                    ok = False; break
            if not ok:
                break
            j += 1
        i = j - 1
        keep.append(i)
    fc = cb.fcurves.new(path, index=idx, group_name=group)
    fc.keyframe_points.add(len(keep))
    co = []
    for k in keep:
        co += [k + 1, vals[k]]
    fc.keyframe_points.foreach_set("co", co)
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
    fc.update()
    return fc, len(keep)


def build_action(P, name, n, rec, fx, loop, travel):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=P.rig.name)
    layer = act.layers.new("Layer"); strip = layer.strips.new(type="KEYFRAME")
    cb = strip.channelbag(slot, ensure=True)
    keys = 0
    for b in sorted(rec):
        fr = rec[b]
        locs = [fr.get(f, ((0, 0, 0), (1, 0, 0, 0)))[0] for f in range(n)]
        qs = [fr.get(f, ((0, 0, 0), (1, 0, 0, 0)))[1] for f in range(n)]
        for i in range(1, n):                                           # keep quaternions on one hemisphere
            if sum(a * c for a, c in zip(qs[i], qs[i - 1])) < 0:
                qs[i] = tuple(-x for x in qs[i])
        base = f'pose.bones["{b}"]'
        if any(abs(v) > 1e-6 for l in locs for v in l):
            for i in range(3):
                fc, k = _fcurve(cb, base + ".location", i, b, [l[i] for l in locs], 0.0004)
                keys += k
                if loop:
                    m = fc.modifiers.new("CYCLES")
                    if travel == "root" and b == "root":
                        m.mode_before = m.mode_after = "REPEAT_OFFSET"
        for i in range(4):
            fc, k = _fcurve(cb, base + ".rotation_quaternion", i, b, [q[i] for q in qs], 0.0006)
            keys += k
            if loop:
                fc.modifiers.new("CYCLES")
    for sd in "LR":                                                     # FK arms, IK legs without stretch, in every clip
        for bone, prop, v in ((f"upper_arm_parent.{sd}", "IK_FK", 1.0), (f"thigh_parent.{sd}", "IK_FK", 0.0),
                              (f"thigh_parent.{sd}", "IK_Stretch", 0.0)):
            _fcurve(cb, f'pose.bones["{bone}"]["{prop}"]', 0, bone, [v, v], 1)
    kslot = None
    if fx and P.kb is not None:
        key = P.kb[0].id_data
        kslot = act.slots.new(id_type="KEY", name=key.name)
        kcb = strip.channelbag(kslot, ensure=True)
        for k in sorted(fx):
            vals = [fx[k].get(f, 0.0) for f in range(n)]
            if max(vals) < 1e-3:
                continue
            fc, c = _fcurve(kcb, f'key_blocks["{k}"].value', 0, "face", vals, 0.003)
            keys += c
            if loop:
                fc.modifiers.new("CYCLES")
    act.frame_range = (1, n)
    act.use_frame_range = True
    act.use_cyclic = loop
    return act, slot, kslot, keys


# ==== preview renders ========================================================================================================
def make_props(P, names):
    """simple proxy weapons for previews, parented to the hand bones; returns {prop: object}"""
    out = {}
    s = P.s
    mat = bpy.data.materials.new("prop_metal"); mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.85, 0.85, 0.9, 1); bsdf.inputs["Metallic"].default_value = 0.6
        bsdf.inputs["Roughness"].default_value = 0.35
    wood = bpy.data.materials.new("prop_wood"); wood.use_nodes = True
    b2 = wood.node_tree.nodes.get("Principled BSDF")
    if b2:
        b2.inputs["Base Color"].default_value = (0.12, 0.05, 0.02, 1); b2.inputs["Roughness"].default_value = 0.6

    def cyl(name, r, z0, z1, m):
        bpy.ops.mesh.primitive_cylinder_add(radius=r * s, depth=(z1 - z0) * s, location=(0, 0, (z0 + z1) / 2 * s), vertices=12)
        o = bpy.context.object; o.name = name; o.data.materials.append(m); return o

    def join(objs, name):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join(); o = bpy.context.object; o.name = name
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)     # origin at the grip
        return o
    for nm in names:
        if nm == "sword":
            bl = cyl("blade", 0.018, 0.06, 0.86, mat); bl.scale = (1.0, 0.25, 1.0)
            o = join([bl, cyl("hilt", 0.016, -0.12, 0.05, wood), cyl("guard", 0.045, 0.045, 0.065, wood)], "PREVIEW_sword")
            guard = o
            out[nm] = (o, "R")
        elif nm == "gada":
            sh = cyl("shaft", 0.02, -0.12, 0.78, wood)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13 * s, location=(0, 0, 0.86 * s), segments=16, ring_count=10)
            hd = bpy.context.object; hd.data.materials.append(mat)
            out[nm] = (join([sh, hd], "PREVIEW_gada"), "R")
        elif nm == "spear":
            sh = cyl("shaft", 0.016, -0.75, 1.55, wood)
            bpy.ops.mesh.primitive_cone_add(radius1=0.035 * s, depth=0.25 * s, location=(0, 0, 1.67 * s), vertices=8)
            tip = bpy.context.object; tip.data.materials.append(mat)
            out[nm] = (join([sh, tip], "PREVIEW_spear"), "R")
        elif nm == "bow":
            bpy.ops.curve.primitive_bezier_curve_add()
            c = bpy.context.object
            sp = c.data.splines[0]; sp.bezier_points.add(1)
            pts = [(0, 0, -0.85), (0, -0.14, 0.0), (0, 0, 0.85)]
            for bp, p in zip(sp.bezier_points, pts):
                bp.co = Vector(p) * s; bp.handle_left_type = bp.handle_right_type = "AUTO"
            c.data.bevel_depth = 0.016 * s; c.data.materials.append(wood)
            bpy.ops.object.convert(target="MESH"); c = bpy.context.object; c.name = "PREVIEW_bow"
            out[nm] = (c, "L")
        elif nm == "chakra":
            bpy.ops.mesh.primitive_torus_add(major_radius=0.13 * s, minor_radius=0.018 * s, location=(0, 0, 0))
            o = bpy.context.object; o.name = "PREVIEW_chakra"; o.data.materials.append(mat)
            out[nm] = (o, "R")
    return out


def attach_props(P, props):
    """place each prop in the fist at the rest pose and bone-parent it to the deform hand"""
    P.begin()
    for nm, (o, sd) in props.items():
        P.fingers(sd, 85)
        bpy.context.view_layer.update()
        Rh = P.wm(f"hand_fk.{sd}").to_3x3().normalized()
        b = Rh @ P.L[sd]["t_loc"]; y = Rh @ Vector((0, 1, 0)); n = Rh @ P.L[sd]["p_loc"]
        G = P.grip_point(sd)
        if nm == "chakra":
            tip = P.wp(f"f_index.03.{sd}", tail=True)
            R = Matrix((n.cross(y), n, y)).transposed()   # disc spins about the pointing finger
            M = R.to_4x4(); M.translation = tip + y * 0.0
        else:
            x = y.cross(b)
            R = Matrix((x, y, b)).transposed()
            M = R.to_4x4(); M.translation = G
        o.matrix_world = M
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = P.rig; o.parent_type = "BONE"; o.parent_bone = f"DEF-hand.{sd}"
        bpy.context.view_layer.update()
        o.matrix_world = mw
    P.begin()


def preview(P, name, out, clips, reel, mp4_clips):
    import numpy as np
    chk = out / "checks"; chk.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path("/tmp/prod/anim") / name; tmp.mkdir(parents=True, exist_ok=True)
    sc = common.studio_scene(target_height=P.H, size=240, samples=8)
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    for o in bpy.data.objects:
        for m in getattr(o, "modifiers", []):
            if m.type == "SUBSURF":
                m.show_render = False
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.object; g.name = "PREVIEW_ground"
    gm = bpy.data.materials.new("ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.36, 0.3, 1)
    g.data.materials.append(gm)
    cam_d = bpy.data.cameras.new("pcam"); cam_d.lens = 50
    cam = bpy.data.objects.new("pcam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    txt_d = bpy.data.curves.new("label", "FONT"); txt_d.size = 0.032
    txt = bpy.data.objects.new("label", txt_d); sc.collection.objects.link(txt)
    tm = bpy.data.materials.new("label"); tm.use_nodes = True
    em = tm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 1, 0.85, 1)
    tm.node_tree.links.new(em.outputs[0], tm.node_tree.nodes["Material Output"].inputs[0]); txt_d.materials.append(tm)
    txt.parent = cam; txt.location = (-0.17, 0.2, -1.0)
    props = make_props(P, sorted({p for c in clips for p in CLIPS[c][5]}))
    attach_props(P, props)

    def frame_cam(f, spread=1.0):
        bpy.context.scene.frame_set(f)
        c = P.wp("DEF-spine")
        tgt = Vector((c.x, c.y, P.H * 0.45))
        cam.location = tgt + Vector((1.7, -3.0, 0.35)).normalized() * 3.5 * P.s * spread
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()

    def show_props(clip):
        for nm, (o, sd) in props.items():
            o.hide_render = nm not in CLIPS[clip][5]

    cells = []
    for c in clips:
        r0, n = reel[c]
        show_props(c)
        for i in range(5):
            f = 1 + round((n - 1) * i / 4)
            frame_cam(r0 + f - 1, 1.15 if c in ("knockdown_fall", "get_up", "death_fall", "emote_grief_collapse") else 1.0)
            txt_d.body = f"{c}  f{f}"
            p = tmp / f"cell_{c}_{f:03d}.png"; sc.render.filepath = str(p)
            bpy.ops.render.render(write_still=True); cells.append(str(p))
    sheets = []
    per = 6 * 5
    for k in range(0, len(cells), per):
        sheets.append(str(common.contact_sheet(cells[k:k + per], chk / f"{name}_anim_sheet_{k // per + 1:02d}.jpg", cols=5)))
    mp4s = []
    sc.render.resolution_x, sc.render.resolution_y = 480, 640
    txt_d.size = 0.04
    for c in [c for c in mp4_clips if c in clips]:
        r0, n = reel[c]
        show_props(c)
        d = tmp / f"mp4_{c}"; d.mkdir(exist_ok=True)
        for i, f in enumerate(range(1, n + 1, 2)):
            frame_cam(r0 + f - 1, 1.15 if c in ("knockdown_fall", "emote_grief_collapse") else 1.0)
            txt_d.body = f"{name} {c} f{f}"
            sc.render.filepath = str(d / f"{i:04d}.png"); bpy.ops.render.render(write_still=True)
        mp4 = common.no_overwrite(chk / f"{name}_{c}.mp4")
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(d / "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(mp4)], check=False)
        mp4s.append(str(mp4))
    for nm, (o, sd) in props.items():
        bpy.data.objects.remove(o)
    return sheets, mp4s


# ==== main ===================================================================================================================
def main():
    a = common.argv()
    flags = {"--preview": False, "--no-mp4": False}
    opts = {"--clips": "all", "--out": None}
    pos = []
    i = 0
    while i < len(a):
        if a[i] in opts:
            opts[a[i]] = a[i + 1]; i += 2
        elif a[i] in flags:
            flags[a[i]] = True; i += 1
        else:
            pos.append(a[i]); i += 1
    if len(pos) < 2:
        raise SystemExit(__doc__)
    src, NAME = pos[0], pos[1].upper()
    name = NAME.lower()
    out = pathlib.Path(opts["--out"]) if opts["--out"] else common.out_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    clips = list(CLIPS) if opts["--clips"] == "all" else [c.strip() for c in opts["--clips"].split(",") if c.strip()]
    for c in clips:
        if c not in CLIPS:
            raise SystemExit(f"unknown clip {c}; known: {', '.join(CLIPS)}")
    t0 = time.time()
    common.load(src)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.render.fps_base = 1
    rig = bpy.data.objects.get(f"{NAME}_rig") or next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_rig"))
    tag = rig.name[:-4]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    faces = [o for o in meshes if o.data.shape_keys and len(o.data.shape_keys.key_blocks) > 1]
    face_obj = next((o for o in faces if o.name.startswith(tag + "_head")), faces[0] if faces else None)
    # depsgraph speed while baking: the rig alone is evaluated
    saved = []
    for o in meshes:
        for m in o.modifiers:
            if m.show_viewport:
                saved.append(m); m.show_viewport = False
    if rig.animation_data:
        rig.animation_data.action = None
    P = Poser(rig, face_obj)
    P.ground_setup([o for o in meshes if o.name.startswith((tag + "_body", tag + "_head"))])
    print(f"rig {rig.name}  height {P.H:.3f}  scale {P.s:.3f}  arm {P.arm_len:.3f}  face {face_obj.name if face_obj else None}")
    report = dict(input=str(src), name=NAME, rig=rig.name, fps=FPS, hero_height=round(P.H, 3),
                  arm_length=round(P.arm_len, 3), leg_length=round(P.L["L"]["leg"], 3), clips=[])
    built = {}
    for c in clips:
        tc = time.time()
        n, rec, fx, chk = bake_clip(P, c, CLIPS[c])
        built[c] = (n, rec, fx, chk)
        print(f"  {c:24s} {n:4d} f  {time.time() - tc:5.1f} s  slide {chk['slide']:.3f} m/s ({chk['slide_frames']} f)  "
              f"ground {chk['ground']:+.3f}  floor lift {chk['lift']:.3f}  knee {chk['knee']:.3f}  hand_in_body {chk['hand_in_body']}  overstretch {chk['overstretch']}", flush=True)
    P.begin(); P.apply_face(); bpy.context.view_layer.update()
    for m in saved:
        m.show_viewport = True
    # actions and the NLA reel
    rig.animation_data_create()
    key = P.kb[0].id_data if P.kb is not None else None
    if key is not None:
        key.animation_data_create()
    reel, start, total_keys = {}, 1, 0
    for c in clips:
        n, rec, fx, chk = built[c]
        cat, sec, loop, travel, fn, props = CLIPS[c]
        act, slot, kslot, nk = build_action(P, c, n, rec, fx, loop, travel)
        total_keys += nk
        tr = rig.animation_data.nla_tracks.new(); tr.name = c
        st = tr.strips.new(c, start, act); st.action_slot = slot; st.extrapolation = "NOTHING"
        if kslot is not None and key is not None:
            kt = key.animation_data.nla_tracks.new(); kt.name = c
            ks = kt.strips.new(c, start, act); ks.action_slot = kslot; ks.extrapolation = "NOTHING"
        reel[c] = (start, n)
        root_speed = None
        if travel == "root":
            T, S = {"walk": (WALK_T, WALK_STEP), "run": (RUN_T, RUN_STEP), "sprint": (SPRINT_T, SPRINT_STEP)}[c]
            root_speed = round(2 * S * P.s / T, 3)
        report["clips"].append(dict(name=c, category=cat, frames=[1, n], seconds=round((n - 1) / FPS, 3), loop=loop,
                                    reel=[start, start + n - 1], root_motion=(f"root moves -Y at {root_speed} m/s" if root_speed else travel or "in place"),
                                    keys=nk, face_keys=sorted(k for k in fx if any(v > 1e-3 for v in fx[k].values())),
                                    foot_slide_max_mps=round(chk["slide"], 3), foot_slide_frames=chk["slide_frames"],
                                    toe_below_rest_m=round(chk["ground"], 3), min_knee_joint_z=round(chk["knee"], 3), hand_in_body_frames=chk["hand_in_body"],
                                    leg_overstretch_frames=chk["overstretch"]))
        start += n + 12
    sc.frame_start, sc.frame_end = 1, start
    report["keys_total"] = total_keys
    report["actions"] = len(clips)
    blend = common.save(out / f"{name}_anim.blend")
    report["blend"] = str(blend)
    # glTF: deform bones, body and head, every action
    try:
        bpy.ops.object.select_all(action="DESELECT")
        exp = [rig] + [o for o in meshes if o.name.startswith(tag + "_body") or o.name.startswith(tag + "_head")]
        for o in exp:
            o.hide_set(False); o.select_set(True)
        bpy.context.view_layer.objects.active = rig
        glb = common.no_overwrite(out / f"{name}_anim.glb")
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_def_bones=True,
                                  export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
                                  export_image_format="NONE", export_apply=False, export_yup=True,
                                  export_morph_animation=True, export_optimize_animation_size=True,
                                  export_anim_slide_to_zero=True)
        report["glb"] = str(glb); report["glb_mb"] = round(glb.stat().st_size / 1e6, 2)
    except Exception as e:                                             # noqa: BLE001 (report, do not lose the blend)
        report["glb_error"] = repr(e)
        print("glb export failed", e)
    if flags["--preview"]:
        sheets, mp4s = preview(P, name, out, clips, reel, [] if flags["--no-mp4"] else MP4_CLIPS)
        report["sheets"], report["mp4"] = sheets, mp4s
    report["seconds"] = round(time.time() - t0, 1)
    common.report(common.no_overwrite(out / f"{name}_anim.json"), report)


if __name__ == "__main__":
    main()
