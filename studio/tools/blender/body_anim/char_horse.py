"""A08 body animation: HST_WHITE_HORSE  idle -> 4-beat walk -> 2-beat diagonal trot, hooves planted.

    python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/char_horse.py            # build + render
    python3 -I .../char_horse.py --no-render                                                   # build, measure, save
    python3 -I .../char_horse.py --test-frame 150                                              # time one frame

Source rig: studio/assets/hastinapur/hst_white_horse_rig.blend (HORSE_rig, 20 bones, HORSE_body 90k tris,
19 deform vertex groups, made by horse_rig.py). Usable as is: no re-rig needed.

Why horse_gaits.py is not reused: it swings every leg about local X, but horse_rig.align_roll() points local Z
(not X) at world X, so on this rig an X turn splays a leg sideways (measured: fore_upper.L +30 deg X moves the
hoof 0.61 m in X). The sagittal axis is local Z (+angle sends a down-pointing tip back, +Y). horse_gaits also
gallops in place, so its hooves would slide once the body travels. Its timing ideas (phase offsets, stance share,
rocking) are kept below; the swing axis and the foot contact are new.

Process (film-studio body pipeline, applied procedurally and baked to keys):
1. Rig layers: FK bones of the source rig driven by an analytic IK layer. Each leg is a 3-bone planar chain;
   the upper bone follows the hip->hoof line, the lower two are solved exactly (2-bone IK) with the knee
   direction fixed (carpus folds back, hock folds forward). IK results are baked to FK keys, the way a
   Rigify IK->FK bake works, so the .blend plays with no constraints.
2. Blocking -> spline -> polish: blocking = the gait timing chart (per-hoof stance/swing intervals and the
   planted hoof positions, written to <id>_timing.json); spline = eased swing arcs (smootherstep travel,
   front-loaded lift), eased speed ramps and gait blend; polish = overlap down the neck/head chain (2 and 4 frame
   offsets), damped spring on tail.1/tail.2 (pitch + lateral swish), settle, moving holds in the idle.
3. Weight and contact: anticipation (weight rocks back, head dips) before the first step; stance hooves are
   fixed world points (no slide by construction, then measured from the evaluated rig); body bob/pitch follow
   the gait (2 dips per stride, lowest at diagonal mid-stance in trot).
4. Secondary motion: tail spring lag (no mane bones exist on this rig; the mane rides neck.1/neck.2).
5. Demo: tracking camera, 3 sun lights (key/fill/rim), neutral ground with a faint 1 m grid so slide shows,
   Cycles 640x360, rendered on twos, 12 fps mp4 with the asset id and gait labels burned in.
Gaits: walk = 4-beat lateral sequence LH, LF, RH, RF (25% apart, duty 0.62); trot = 2-beat diagonal pairs
(LH+RF, RH+LF, duty 0.44, short suspension).
"""
import sys, math, json, time, pathlib, subprocess, shutil
import bpy
import numpy as np
from mathutils import Vector

ASSET = "HST_WHITE_HORSE"
SRC = "/home/claude/mahabharat/studio/assets/hastinapur/hst_white_horse_rig.blend"
OUT = pathlib.Path("/mnt/project-files/body-anim/characters/HST_WHITE_HORSE")
FPS = 24
DUR = 6.5                      # seconds
NF = int(DUR * FPS)            # frames 1..NF
T_GO, T_TR, TR_LEN = 2.0, 3.9, 0.9
V_WALK, V_TROT = 1.3, 3.0
HOOF_Z = 0.03                  # cannon tail height at rest (hoof sole on z=0)

LEGS = {  # name: (upper, middle, lower, parent of upper, front?)
    "hL": ("hind_thigh.L", "hind_gaskin.L", "hind_cannon.L", "hips", False),
    "hR": ("hind_thigh.R", "hind_gaskin.R", "hind_cannon.R", "hips", False),
    "fL": ("fore_upper.L", "fore_arm.L", "fore_cannon.L", "chest", True),
    "fR": ("fore_upper.R", "fore_arm.R", "fore_cannon.R", "chest", True),
}
WALK = dict(T=1.00, duty=0.62, off=dict(hL=0.00, fL=0.75, hR=0.50, fR=0.25), lift=0.13, bob=0.015, pitch=1.2, low=0.08)
TROT = dict(T=0.66, duty=0.42, off=dict(hL=0.00, fR=0.00, hR=0.50, fL=0.50), lift=0.22, bob=0.030, pitch=1.0, low=0.10)
NEUTRAL = dict(fL=-0.01, fR=-0.01, hL=-0.10, hR=-0.10)   # plant point vs rest hoof y: under shoulder / closer to hip
START_SPREAD = 0.7     # walk offsets start compressed so all four hooves are down at the first step


def sstep(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def sstep5(x):
    x = min(1.0, max(0.0, x)); return x ** 3 * (x * (6 * x - 15) + 10)


def lerp(a, b, w):
    return a + (b - a) * w


def ang(y, z):
    """planar angle in the YZ plane: 0 = pointing straight down, + = tip toward +Y (back)"""
    return math.atan2(y, -z)


def vdir(phi):
    return np.array([math.sin(phi), -math.cos(phi)])


# ----------------------------------------------------------------------------------------------- planning
def gait_w(t):
    return sstep((t - T_TR) / TR_LEN)


def speed(t):
    if t < T_GO:
        return 0.0
    return V_WALK * sstep((t - T_GO) / 0.8) + (V_TROT - V_WALK) * sstep((t - T_TR) / TR_LEN)


def gparams(t):
    w = gait_w(t)
    c = lerp(START_SPREAD, 1.0, sstep((t - T_GO) / 1.2))
    return dict(T=lerp(WALK["T"], TROT["T"], w), duty=lerp(WALK["duty"], TROT["duty"], w),
                off={k: lerp(WALK["off"][k] * c, TROT["off"][k], w) for k in LEGS}, low=lerp(WALK["low"], TROT["low"], w),
                lift=lerp(WALK["lift"], TROT["lift"], w), bob=lerp(WALK["bob"], TROT["bob"], w),
                pitch=lerp(WALK["pitch"], TROT["pitch"], w), w=w)


def plan(rest_hoof, dt=1 / 240):
    """blocking pass: integrate body travel and gait phase, derive per-hoof contact intervals and plant points"""
    tmax = DUR + 2.0
    ts = np.arange(0, tmax + dt, dt)
    n = len(ts)
    body_y = np.zeros(n); p = np.zeros(n)
    # s_k = p + off_k lands at s=0, i.e. p = 1 - off_k: LH 0, LF .25, RH .5, RF .75 (lateral walk sequence)
    p0 = WALK["duty"] - WALK["off"]["fL"] * START_SPREAD + 0.001   # left fore lifts first, at T_GO; rest stay down
    for i in range(1, n):
        t = ts[i]
        v = speed(t)
        body_y[i] = body_y[i - 1] - v * dt                 # travel toward -Y
        if t >= T_GO:
            g = gparams(t)
            p[i] = p[i - 1] + dt / g["T"] * (0.55 + 0.45 * min(1.0, v / V_WALK))
        else:
            p[i] = p0
    p[ts < T_GO] = p0
    duty = np.array([gparams(t)["duty"] for t in ts])
    legs = {}
    i_go = int(round(T_GO / dt))
    for k in LEGS:
        off = np.array([gparams(t)["off"][k] for t in ts])
        s = (p + off) % 1.0
        st = s < duty
        lift_i = None
        for i in range(i_go, n):
            if not st[i] and (st[i - 1] or (i == i_go and s[i] - duty[i] < 0.03)):
                lift_i = i; break
        contact = st.copy(); contact[:lift_i] = True
        # runs
        runs = []; i = 0
        while i < n:
            j = i
            while j < n and contact[j] == contact[i]:
                j += 1
            runs.append([bool(contact[i]), i, j - 1]); i = j
        plants = []
        for c, a, b in runs:
            if not c:
                continue
            if a == 0:
                y = rest_hoof[k][0]
            else:
                tm = (a + b) // 2
                y = body_y[tm] + rest_hoof[k][0] + NEUTRAL[k]
            plants.append((a, b, y))
        legs[k] = dict(contact=contact, runs=runs, plants=plants, s=s)
    return dict(ts=ts, dt=dt, body_y=body_y, p=p, legs=legs)


def hoof_target(P, k, t, rest_hoof):
    """spline pass: planted point in stance, eased arc in swing. returns (y, z, in_contact)"""
    L = P["legs"][k]; i = min(int(round(t / P["dt"])), len(P["ts"]) - 1)
    plants = L["plants"]
    for a, b, y in plants:
        if a <= i <= b:
            return y, HOOF_Z, True
    prev = max((pl for pl in plants if pl[1] < i), key=lambda q: q[1])
    nxt = min((pl for pl in plants if pl[0] > i), key=lambda q: q[0])
    u = (i - prev[1]) / max(1, nxt[0] - prev[1])
    g = gparams(t)
    y = lerp(prev[2], nxt[2], sstep5(u))
    front = LEGS[k][4]
    h = g["lift"] * (1.15 if front else 0.9) * min(1.0, abs(nxt[2] - prev[2]) / 0.6 + 0.35)
    z = HOOF_Z + h * math.sin(math.pi * u ** (0.75 if front else 0.9))
    return y, z, False


# ----------------------------------------------------------------------------------------------- springs
def spring(target, k=60.0, c=7.0, x0=None, dt=1 / FPS, sub=8):
    x = target[0] if x0 is None else x0; v = 0.0; out = []
    h = dt / sub
    for tg in target:
        for _ in range(sub):
            a = k * (tg - x) - c * v
            v += a * h; x += v * h
        out.append(x)
    return np.array(out)


def delay(sig, n):
    return np.concatenate([np.full(n, sig[0]), sig[:-n]]) if n > 0 else sig


# ----------------------------------------------------------------------------------------------- IK layer
class LegIK:
    def __init__(self, rig, k):
        self.rig = rig; self.k = k
        up, mid, lo, par, front = LEGS[k]
        self.names = (up, mid, lo); self.par = par; self.front = front
        B = rig.data.bones
        self.len = [B[n].length for n in self.names]
        self.rest = [ang(B[n].matrix_local.col[1].y, B[n].matrix_local.col[1].z) for n in self.names]
        self.prest = ang(B[par].matrix_local.col[1].y, B[par].matrix_local.col[1].z)
        hd = B[up].head_local; tl = B[lo].tail_local
        self.rest_line = ang(tl.y - hd.y, tl.z - hd.z)
        self.rl = self.rest[2] - self.rest[1]                          # rest relative angle at lower joint

    def solve(self, T):
        """T: target (y,z) in armature space. sets the three bones' rotation_euler.z; returns reach error (m)"""
        pb = self.rig.pose.bones
        m = pb[self.par].matrix
        dpar = ang(m.col[1].y, m.col[1].z) - self.prest
        H = np.array([pb[self.names[0]].head.y, pb[self.names[0]].head.z])
        T = np.array(T, float)
        pref = self.rest[0] + (ang(*(T - H)) - self.rest_line)
        a, b = self.len[1], self.len[2]

        def two_bone(pu):
            K = H + self.len[0] * vdir(pu)
            D = T - K; d = float(np.hypot(*D))
            if not (abs(a - b) + 1e-4 < d < a + b - 1e-4):
                return None
            base = ang(*D); c = math.acos((a * a + d * d - b * b) / (2 * a * d))
            best = None
            for sgn in (1, -1):
                pm = base + sgn * c
                M = K + a * vdir(pm)
                pl = ang(*(T - M))
                flex = (pl - pm) - self.rl
                flex = (flex + math.pi) % (2 * math.pi) - math.pi
                rel = ((pl - pm) + math.pi) % (2 * math.pi) - math.pi      # bend side vs straight, not vs rest
                ok = rel >= -math.radians(14) if self.front else rel <= math.radians(3)
                if ok and (best is None or abs(flex) < abs(best[2])):
                    best = (pm, pl, flex)
            return best

        sol = two_bone(pref); pu = pref
        if sol is None:
            for step in np.arange(0.25, 50.0, 0.25):
                for sg in (1, -1):
                    cand = pref + sg * math.radians(step)
                    s2 = two_bone(cand)
                    if s2:
                        sol, pu = s2, cand; break
                if sol:
                    break
        if sol is None:                                     # out of reach: straighten toward the target
            pu = pm = pl = ang(*(T - H)); sol = (pm, pl, 0)
        pm, pl, _ = sol
        th = [pu - self.rest[0] - dpar, (pm - self.rest[1]) - (pu - self.rest[0]), (pl - self.rest[2]) - (pm - self.rest[1])]
        for n, v in zip(self.names, th):
            pb[n].rotation_euler.z = v
        end = H + self.len[0] * vdir(pu) + a * vdir(pm) + b * vdir(pl)
        return float(np.hypot(*(end - T)))


# ----------------------------------------------------------------------------------------------- build
def build():
    bpy.ops.wm.open_mainfile(filepath=SRC)
    sc = bpy.context.scene
    rig = bpy.data.objects["HORSE_rig"]; body = bpy.data.objects["HORSE_body"]
    for b in rig.pose.bones:
        b.rotation_mode = "XYZ"; b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    bpy.context.view_layer.update()
    B = rig.data.bones
    rest_hoof = {k: (B[LEGS[k][2]].tail_local.y, B[LEGS[k][2]].tail_local.z) for k in LEGS}
    P = plan(rest_hoof)
    iks = {k: LegIK(rig, k) for k in LEGS}

    ts = np.array([(f - 1) / FPS for f in range(1, NF + 1)])
    idx = np.clip(np.round(ts / P["dt"]).astype(int), 0, len(P["ts"]) - 1)
    by = P["body_y"][idx]; ph = P["p"][idx]
    G = [gparams(t) for t in ts]
    moving = np.array([sstep((t - T_GO) / 0.6) for t in ts])

    # --- body channels (blocking values, then eased) ---
    breath = np.sin(2 * math.pi * ts / 3.4)
    wshift = 0.025 * np.sin(2 * math.pi * ts / 2.6 - 0.6) * (1 - np.array([sstep((t - (T_GO - 0.9)) / 0.6) for t in ts]))
    antic = 0.035 * np.exp(-((ts - (T_GO - 0.25)) / 0.18) ** 2)            # rock back before the first step
    body_y = by + wshift + antic
    bob = np.array([-g["bob"] * math.cos(4 * math.pi * (p - g["duty"] / 2)) for g, p in zip(G, ph)]) * moving
    body_z = bob + 0.004 * breath * (1 - moving) - 0.012 * np.exp(-((ts - (T_GO - 0.2)) / 0.25) ** 2) - np.array([g["low"] + 0.03 * math.sin(math.pi * g["w"]) for g in G]) * moving   # dip through the gait change
    pitch = np.radians(np.array([g["pitch"] * math.sin(4 * math.pi * p) for g, p in zip(G, ph)]) * moving
                       + 0.5 * breath * (1 - moving) + 1.5 * np.exp(-((ts - (T_GO - 0.2)) / 0.25) ** 2))
    # --- neck/head: counter-motion to the body pitch + walk nod (2 per stride) + idle look/toss ---
    nod = np.radians(np.array([lerp(4.0, 1.0, g["w"]) * math.cos(4 * math.pi * (p - 0.12)) for g, p in zip(G, ph)])) * moving
    idle_look = np.radians(9) * np.array([sstep((t - 0.2) / 0.6) - sstep((t - 1.1) / 0.6) for t in ts])
    toss = np.radians(np.array([-7 * math.exp(-((t - 1.40) / 0.16) ** 2) + 5 * math.exp(-((t - 1.68) / 0.2) ** 2) for t in ts]))
    head_dip = np.radians(6) * np.exp(-((ts - (T_GO - 0.15)) / 0.25) ** 2)
    trot_carry = np.radians(-5) * np.array([g["w"] for g in G])               # neck lifts a bit at trot
    neck_src = -0.7 * pitch + nod + toss + head_dip + trot_carry
    neck1 = spring(neck_src, k=140, c=16)
    neck2 = spring(delay(neck_src, 2), k=110, c=13) * 0.7
    head = spring(delay(-0.55 * (pitch + neck_src * 1.7) + toss * 0.6, 4), k=90, c=10)
    yaw1 = spring(idle_look * 0.55, k=40, c=9); yaw2 = spring(delay(idle_look * 0.45, 3), k=40, c=8)
    # --- tail: spring lag on pitch (driven by body vertical accel + speed) and lateral swish ---
    acc = np.gradient(np.gradient(body_z, 1 / FPS), 1 / FPS)
    spd = np.array([speed(t) for t in ts])
    tail_p_tgt = np.radians(4 + 7 * spd / V_TROT) - np.radians(0.6) * np.clip(acc, -25, 25)
    swish = np.radians(28) * np.array([math.exp(-((t - 0.75) / 0.14) ** 2) - 0.5 * math.exp(-((t - 1.05) / 0.16) ** 2) for t in ts])
    sway = np.radians(np.array([lerp(6.0, 3.0, g["w"]) * math.sin(2 * math.pi * p) for g, p in zip(G, ph)])) * moving
    tail1_p = spring(tail_p_tgt, k=70, c=6); tail2_p = spring(delay(tail1_p, 2) * 0.9, k=45, c=4)
    tail1_x = spring(swish + sway, k=55, c=5); tail2_x = spring(delay(tail1_x, 3) * 1.2, k=35, c=3.2)

    frames = []
    errs = []
    for f in range(1, NF + 1):
        i = f - 1; t = ts[i]
        pb = rig.pose.bones
        rig.location = (0, body_y[i], body_z[i])
        pb["root"].rotation_euler.z = pitch[i]
        pb["chest"].rotation_euler.z = math.radians(0.4) * breath[i] * (1 - moving[i])
        pb["hips"].rotation_euler.z = -0.4 * pitch[i]
        pb["neck.1"].rotation_euler = (yaw1[i], 0, neck1[i])
        pb["neck.2"].rotation_euler = (yaw2[i], 0, neck2[i])
        pb["head"].rotation_euler = (0, 0, head[i])
        pb["tail.1"].rotation_euler = (tail1_x[i], 0, tail1_p[i])
        pb["tail.2"].rotation_euler = (tail2_x[i], 0, tail2_p[i])
        bpy.context.view_layer.update()
        rec = {}
        for k, ik in iks.items():
            y, z, c = hoof_target(P, k, t, rest_hoof)
            e = ik.solve((y - body_y[i], z - body_z[i]))
            rec[k] = (y, z, c)
            if c:
                errs.append(e)
        frames.append(rec)
        for b in pb:
            b.keyframe_insert("rotation_euler", frame=f)
        rig.keyframe_insert("location", frame=f)
    act = rig.animation_data.action; act.name = "horse_idle_walk_trot"
    sc.frame_start, sc.frame_end = 1, NF; sc.render.fps = FPS

    # clip actions (one Action per clip, keys copied from the take, start at frame 1)
    clips = {"horse_idle": (1, int(T_GO * FPS)), "horse_walk": (int(T_GO * FPS) + 1, int(T_TR * FPS)),
             "horse_trot": (int((T_TR + TR_LEN) * FPS) + 1, NF)}
    for name, (a, b) in clips.items():
        new = bpy.data.actions.new(name); new.use_fake_user = True
        rig.animation_data.action = act
        for f in range(a, b + 1):
            sc.frame_set(f)              # evaluates the full take...
            vals = [(pbn.name, tuple(pbn.rotation_euler)) for pbn in rig.pose.bones]; loc = tuple(rig.location)
            rig.animation_data.action = new
            for n, v in vals:
                rig.pose.bones[n].rotation_euler = v
                rig.pose.bones[n].keyframe_insert("rotation_euler", frame=f - a + 1)
            rig.location = (loc[0], loc[1] - body_y[a - 1], loc[2])
            rig.keyframe_insert("location", frame=f - a + 1)
            rig.animation_data.action = act
        rig.animation_data.action = act
    act.use_fake_user = True
    rig.animation_data.action = act
    return rig, body, P, frames, ts, body_y, errs


def measure(rig, frames, ts):
    """evaluate the baked keys: per stance run, horizontal drift of the cannon tail (hoof) in world space"""
    sc = bpy.context.scene
    pos = {k: [] for k in LEGS}
    for f in range(1, NF + 1):
        sc.frame_set(f)
        for k in LEGS:
            w = rig.matrix_world @ rig.pose.bones[LEGS[k][2]].tail
            pos[k].append((w.x, w.y, w.z))
    rep = {}
    for k in LEGS:
        P_ = np.array(pos[k]); c = np.array([frames[i][k][2] for i in range(NF)])
        runs = []; i = 0
        while i < NF:
            j = i
            while j < NF and c[j] == c[i]:
                j += 1
            if c[i] and j - i >= 2:
                seg = P_[i:j]
                drift = float(np.max(np.hypot(seg[:, 0] - seg[0, 0], seg[:, 1] - seg[0, 1])))
                fr = np.hypot(np.diff(seg[:, 0]), np.diff(seg[:, 1]))
                runs.append(dict(f0=i + 1, f1=j, drift_mm=round(drift * 1000, 3), max_step_mm=round(float(fr.max()) * 1000, 3),
                                 z_err_mm=round(float(np.max(np.abs(seg[:, 2] - HOOF_Z))) * 1000, 3)))
            i = j
        rep[k] = runs
    allr = [r for k in rep for r in rep[k]]
    summ = dict(stance_runs=len(allr), max_drift_mm=max(r["drift_mm"] for r in allr),
                mean_drift_mm=round(float(np.mean([r["drift_mm"] for r in allr])), 3),
                max_contact_z_err_mm=max(r["z_err_mm"] for r in allr))
    # walk/trot gait check: footfall frames per leg after T_GO
    falls = {k: [r["f0"] for r in rep[k] if r["f0"] > 1] for k in LEGS}
    return rep, summ, falls, pos


# ----------------------------------------------------------------------------------------------- stage
def stage(body_y):
    sc = bpy.context.scene
    # ground: neutral grey, faint 1 m grid so any slide would read
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -6, 0)); g = bpy.context.object
    g.name = "GROUND"; g.scale = (30, 40, 1)
    m = bpy.data.materials.new("M_ground"); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = 0.12
    ck.inputs["Color1"].default_value = (0.16, 0.15, 0.135, 1); ck.inputs["Color2"].default_value = (0.125, 0.118, 0.108, 1)
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], mx.inputs["A"]); nt.links.new(nz.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.85
    # checker scale is in object space (scaled plane) -> use generated scale per metre
    ck.inputs["Scale"].default_value = 1.0
    tc_map = nt.nodes.new("ShaderNodeMapping"); tc_map.inputs["Scale"].default_value = (30, 40, 1)
    nt.links.new(tc.outputs["Object"], tc_map.inputs["Vector"]); nt.links.new(tc_map.outputs["Vector"], ck.inputs["Vector"])
    g.data.materials.append(m)
    w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.47, 0.55, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    for name, rot, e, ang_ in (("KEY", (math.radians(50), 0, math.radians(125)), 2.6, 3.0),
                               ("FILL", (math.radians(65), 0, math.radians(-35)), 0.9, 12.0),
                               ("RIM", (math.radians(35), 0, math.radians(195)), 2.4, 2.0)):
        ld = bpy.data.lights.new(name, "SUN"); ld.energy = e; ld.angle = math.radians(ang_)
        if name == "FILL":
            ld.color = (0.85, 0.9, 1.0)
        if name == "RIM":
            ld.color = (1.0, 0.93, 0.82)
        o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.rotation_euler = rot
    # camera: tracks the centred moving average of the body (no lag, no bob), 3/4 front-left view
    cam_d = bpy.data.cameras.new("CAM"); cam_d.lens = 32
    cam = bpy.data.objects.new("CAM", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    aim = bpy.data.objects.new("CAM_AIM", None); sc.collection.objects.link(aim)
    tc_ = cam.constraints.new("TRACK_TO"); tc_.target = aim; tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
    win = FPS // 2
    pad = np.concatenate([np.full(win, body_y[0]), body_y, body_y[-1] + (body_y[-1] - body_y[-2]) * np.arange(1, win + 1)])
    sm = np.convolve(pad, np.ones(2 * win + 1) / (2 * win + 1), mode="valid")
    for f in range(1, NF + 1):
        y = sm[f - 1]
        cam.location = (6.6, y - 2.6, 1.75); cam.keyframe_insert("location", frame=f)
        aim.location = (0, y - 0.15, 1.05); aim.keyframe_insert("location", frame=f)
    r = sc.render
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
    sc.cycles.transparent_max_bounces = 2; sc.cycles.transmission_bounces = 1
    r.threads_mode = "FIXED"; r.threads = 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 360, 100
    r.image_settings.file_format = "PNG"
    r.use_persistent_data = True
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        pass


def render(frames_list, outdir):
    sc = bpy.context.scene; outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for n, f in enumerate(frames_list):
        sc.frame_set(f); sc.render.filepath = str(outdir / f"f{n:04d}.png")
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:          # OIDN missing -> no denoise
            print("render error, retry without denoise:", e); sc.cycles.use_denoising = False
            bpy.ops.render.render(write_still=True)
        print(f"frame {f} ({n + 1}/{len(frames_list)}) {time.time() - t0:.1f}s", flush=True)
    return time.time() - t0


def label_filter():
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    a, b = T_GO, T_TR + TR_LEN * 0.5
    base = f"fontfile={font}:fontcolor=white:borderw=2:bordercolor=black@0.7"
    return (f"drawtext={base}:fontsize=20:x=14:y=12:text='{ASSET}',"
            f"drawtext={base}:fontsize=15:x=14:y=h-30:text='IDLE  weight shift / breath / tail swish':enable='lt(t,{a})',"
            f"drawtext={base}:fontsize=15:x=14:y=h-30:text='WALK  4-beat  LH-LF-RH-RF':enable='between(t,{a},{b})',"
            f"drawtext={base}:fontsize=15:x=14:y=h-30:text='TROT  2-beat diagonal':enable='gte(t,{b})'")


def main():
    args = sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rig, body, P, frames, ts, body_y, errs = build()
    rep, summ, falls, pos = measure(rig, frames, ts)
    summ["ik_reach_err_max_mm"] = round(max(errs) * 1000, 3)
    summ["travel_m"] = round(float(-body_y[-1]), 2)
    print("SLIDE", json.dumps(summ)); print("FOOTFALL frames", json.dumps(falls))
    timing = dict(asset=ASSET, fps=FPS, frames=NF, t_go=T_GO, t_trot=[T_TR, T_TR + TR_LEN], walk=WALK, trot=TROT,
                  footfalls=falls, stance_runs=rep, summary=summ)
    (OUT / f"{ASSET}_timing.json").write_text(json.dumps(timing, indent=1))
    stage(body_y)
    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{ASSET}_demo.blend"), compress=True)
    print(f"built in {time.time() - t0:.1f}s")
    if "--test-frame" in args:
        f = int(args[args.index("--test-frame") + 1])
        dt = render([f, f + 2], OUT / "test"); print("TEST 2 frames time", dt); return
    if "--no-render" in args:
        return
    frs = list(range(1, NF + 1, 2))
    tmp = OUT / "frames"
    if tmp.exists():
        shutil.rmtree(tmp)
    rt = render(frs, tmp)
    mp4 = OUT / f"{ASSET}_demo.mp4"
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(tmp / "f%04d.png"),
                    "-vf", label_filter(), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
    key_f = int((T_TR + TR_LEN + 0.8) * FPS) | 1
    ki = frs.index(key_f) if key_f in frs else len(frs) * 5 // 6
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp / f"f{ki:04d}.png"),
                    "-vf", label_filter().split(",drawtext")[0] + f",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:fontcolor=white:borderw=2:bordercolor=black@0.7:fontsize=15:x=14:y=h-30:text='TROT  2-beat diagonal'",
                    str(OUT / f"{ASSET}_key.png")], check=True)
    timing["render_seconds"] = round(rt, 1); timing["rendered_frames"] = len(frs)
    (OUT / f"{ASSET}_timing.json").write_text(json.dumps(timing, indent=1))
    print(f"RENDER {rt:.1f}s for {len(frs)} frames -> {mp4}")


if __name__ == "__main__":
    main()
