"""SHALYA body-animation demo (assignment A07, group characters): idle -> walk -> spear thrust -> gada side swing, one reel.

Shalya is the older king of Madra, Karna's charioteer, who also fights with spear and mace. The reel reuses the clip
functions of production/anim_library.py (idle_battle_ready, walk, spear_thrust, gada_swing_side) and layers an older,
heavier body on top of them, the way a studio animator layers a character pass over library mocap/keys:

  * slower timing: every clip runs through a monotone (PCHIP) time warp: long, laboured wind-ups, strikes kept fast,
    slow heavy recoveries; the walk cycle runs at 0.8x with an eased start and a decelerating stop (a time warp of a
    world-planted gait keeps the feet planted, so slowing it adds no slide)
  * more weight shift: a lower, slightly stooped trunk, a wider side-to-side weight transfer over the standing foot
  * heavier settles: damped dips of the pelvis and chest after the stop, the spear impact and the mace follow-through
  * the spear doubles as an old man's staff in the idle and walk: its butt is a third contact, planted on the ground
    with the left foot and swung forward with it (the right arm reaches the shaft by two-bone IK, the shaft tilts)
  * transitions are crossfades with overlapping action (pelvis leads, chest +1 f, shoulders/neck +2 f, forearms and
    hands +3 f, head +4 f) and the feet step one after the other, lifted, in world space, so they never slide
  * secondary motion: the beard (a child object of the head) swings as a damped pendulum driven by the head's
    acceleration; the spear is dropped before the mace is drawn and falls, lands and bounces to rest; the mace rides
    on his back until the hand draws it

  python3 -I char_shalya.py [--src BLEND] [--out DIR] [--no-render] [--step 2]

Outputs in /mnt/project-files/body-anim/characters/SHALYA/: SHALYA_demo.blend (rig, reel action, per-segment actions,
props, camera, lights), SHALYA_demo.mp4 (480x640, rendered on twos, 12 fps, H.264), SHALYA_key.png, SHALYA_demo.json.
"""
import json, math, pathlib, shutil, subprocess, sys, time

PROD = "/home/claude/mahabharat/studio/tools/blender/production"
sys.path.insert(0, PROD)
sys.path.insert(0, "/home/claude/mahabharat/studio/tools/blender")

import bpy
from mathutils import Vector, Matrix, Quaternion

import common
import anim_library as AL
from anim_lib import ease

FPS = 24
NAME = "SHALYA"
SRC = "/home/claude/mahabharat/studio/cast/shalya/model/rig/shalya_hero_v1.blend"
OUT = "/mnt/project-files/body-anim/characters/SHALYA"


# ==== small maths ============================================================================================================
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def pchip(knots):
    """monotone cubic (Fritsch-Carlson) through [(x, y)]: a smooth time warp with no overshoot"""
    xs = [k[0] for k in knots]; ys = [k[1] for k in knots]
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        h = xs[i + 1] - xs[i]; u = (x - xs[i]) / h
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
        return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]
    return f


def settle(tau, amp, freq=1.8, decay=4.5):
    """a heavy settle after an impact or a stop: dips first, one small rebound, dies out"""
    if tau <= 0:
        return 0.0
    return -amp * math.exp(-decay * tau) * math.sin(2 * math.pi * freq * tau)


# ==== timeline (seconds) =====================================================================================================
WALK_T, WALK_STEP = AL.WALK_T, AL.WALK_STEP
WALK_SPEED = 0.8                       # older man: the cycle runs at 0.8x (40 frames)
ACC, DEC = 0.3, 0.6                    # eased start and stop of the walk
TW_END = 1.05 * WALK_T                 # stop in double support (left foot just struck, right toeing off)
STEADY = (TW_END - WALK_SPEED * (ACC + DEC) * 0.5) / WALK_SPEED

SPEAR_WARP = pchip([(0, 0), (0.5, 0.4), (0.75, 0.6), (0.92, 0.75), (1.6, 1.45)])        # long wind-up, fast strike, slow recovery
GADA_WARP = pchip([(0, 0), (0.65, 0.5), (0.9, 0.72), (1.13, 0.92), (1.95, 1.8)])

SEG = []                                # (name, t0, t1)
_t = 0.0
for nm, d in (("idle", 0.7), ("t_idle_walk", 0.45), ("walk", ACC + STEADY + DEC), ("t_walk_spear", 0.5),
              ("spear", 1.6), ("t_spear_gada", 0.55), ("gada", 1.95), ("hold", 0.2)):
    SEG.append((nm, _t, _t + d)); _t += d
T_END = _t
SEGT = {nm: (a, b) for nm, a, b in SEG}


def walk_time(t):
    """walk clock (s of the 1x cycle) for local time t in the walk segment"""
    v = WALK_SPEED
    if t <= 0:
        return 0.0
    if t < ACC:                         # speed ramps 0 -> v with smoothstep; integral of 3u^2-2u^3
        u = t / ACC
        return v * ACC * (u ** 3 - 0.5 * u ** 4)
    tw = v * ACC * 0.5
    if t < ACC + STEADY:
        return tw + v * (t - ACC)
    tw += v * STEADY
    u = min((t - ACC - STEADY) / DEC, 1.0)
    return tw + v * DEC * (u - (u ** 3 - 0.5 * u ** 4))


# impacts that get a heavy settle: (global time, pelvis dip m, chest pitch deg)
def _impacts():
    return [(SEGT["t_idle_walk"][1] - 0.05, 0.010, 1.5),
            (SEGT["walk"][1] - 0.1, 0.018, 3.0),                       # the stop
            (SEGT["t_walk_spear"][1] - 0.08, 0.012, 2.0),              # feet set in the fight stance
            (SEGT["spear"][0] + 0.75, 0.026, 4.0),                     # spear impact
            (SEGT["gada"][0] + 1.13, 0.03, 5.0)]                        # mace follow-through
IMPACTS = _impacts()


# ==== the poser layers ======================================================================================================
OVERLAP = [("head", 4), ("neck", 2), ("forearm", 3), ("hand", 3), ("f_", 3), ("thumb", 3), ("palm", 3), ("upper_arm", 2),
           ("shoulder", 2), ("chest", 1), ("tweak_spine", 1), ("spine_fk", 1)]


def delay_of(bone):
    for k, d in OVERLAP:
        if bone.startswith(k):
            return d
    return 0


def add_move(P, name, off):
    pb = P.pb[name]
    M = P.wm(name).copy(); M.translation = M.translation + Vector(off)
    P.touched.add(name)
    P._set(pb, M)


def old_body(P, t, walk_u=None):
    """the older, heavier body laid over any library pose: lower and stooped, more weight over the standing foot,
    heavy settles after impacts"""
    s = P.s
    dz = -0.016 * s; cp = 3.0; hp = 0.0
    for ti, a, c in IMPACTS:
        dz += settle(t - ti, a * s); cp += settle(t - ti, -c)
        hp += settle(t - ti - 2 / FPS, c * 0.5)                       # the head counters two frames late
    dx = 0.0; tilt = 0.0
    if walk_u is not None:                                              # wider weight transfer in the walk
        c = math.cos(2 * math.pi * (walk_u - 0.3))
        dx = 0.016 * s * c; tilt = -2.2 * c
    add_move(P, "torso", (dx, 0.0, dz))
    if tilt:
        P.turn("hips", "Y", tilt, keep=True)
    P.turn("chest", "X", cp, keep=True)                                # + pitches forward (anim_library convention)
    P.turn("head", "X", -0.6 * cp + hp, keep=True)                     # the eyes stay up while the back stoops
    P.legfix()


# ---- the spear as a staff: its butt is a contact planted with the left foot --------------------------------------------------
SPEAR_BACK = 0.93                       # m (scaled) from the grip to the butt
STAFF_X = -0.34


def staff_butt_walk(P, tw):
    s = P.s
    v = 2 * WALK_STEP * s / WALK_T
    ph = tw / WALK_T; n = math.floor(ph); u = ph - n
    ya = -v * n * WALK_T - 0.6 * WALK_STEP * s - 0.05 * s
    if u < 0.6:
        return Vector((STAFF_X * s, ya, 0.0))
    a = (u - 0.6) / 0.4
    y = ya + (-v * WALK_T) * smooth(a)
    return Vector((STAFF_X * s, y, 0.09 * s * math.sin(math.pi * a) ** 1.2))


def staff_butt_idle(P):
    return Vector((STAFF_X * P.s, -0.12 * P.s, 0.0))


def staff_arm(P, butt):
    """the right hand on the staff: the shaft leans from the planted butt toward the hand, the grip slides to fit"""
    s = P.s
    r = P.wp("root")
    H = Vector((r.x - 0.25 * s, r.y + 0.5 * (butt.y - r.y) - 0.06 * s, 0.98 * s))
    axis = (H - butt).normalized()
    G = butt + axis * SPEAR_BACK * s
    T = G.copy()
    hint = P._dir("R", (0.55, 0.65, -0.5), "chest")
    for _ in range(4):
        P.reach("R", T, hint, avoid=False)
        P.grip("R", axis)
        err = G - P.grip_point("R")
        if err.length < 0.003:
            break
        T = T + err
    P.fingers("R", 88, thumb=45)
    P.shrug("R", 3, 2)


# ---- clip samplers (each poses the whole rig from the reset pose) --------------------------------------------------------
def s_idle(P, t, butt):
    AL.idle_battle_ready(P, 0.75 * t)                                  # slower breathing and bob
    old_body(P, t)
    staff_arm(P, butt)


def s_walk(P, t, tw, butt):
    AL.walk(P, tw)
    old_body(P, t, walk_u=tw / WALK_T)
    staff_arm(P, butt)


def root_end():
    return -(2 * WALK_STEP / WALK_T) * TW_END                         # m, scaled by P.s at use


def s_spear(P, t, ct):
    P.root((0, root_end() * P.s, 0))
    AL.spear_thrust(P, ct)
    old_body(P, t)


def s_gada(P, t, ct):
    P.root((0, root_end() * P.s, 0))
    AL.gada_swing_side(P, ct)
    old_body(P, t)
    if ct >= 1.8:                                                      # moving hold: breath through the trunk
        P.turn("chest", "X", 1.2 * AL.wave(t, 2.6), keep=True); P.legfix()


# ---- crossfades with overlap and stepping feet ----------------------------------------------------------------------------
FEET = ("foot_ik.L", "foot_ik.R")


def snap(P):
    bpy.context.view_layer.update()
    basis = {}
    for n in P.ctrl:
        l, q, _ = P.pb[n].matrix_basis.decompose()
        basis[n] = (l, q)
    return basis, {f: P.wm(f).copy() for f in FEET}


def write_basis(P, basis):
    for n, (l, q) in basis.items():
        pb = P.pb[n]
        pb.rotation_mode = "QUATERNION"; pb.location = l; pb.rotation_quaternion = q
    bpy.context.view_layer.update()


def crossfade(P, A, B, u_lin, dur, order="LR"):
    """blend sample A into B; u_lin 0..1 across the transition of dur seconds. Bones lag by their overlap delay but all
    land at u=1; the feet blend in world space one after the other, lifted while they move"""
    (ba, fa), (bb, fb) = A, B
    out = {}
    for n in P.ctrl:
        d = delay_of(n) / FPS / dur
        w = smooth((u_lin - d) / (1 - d)) if d < 1 else (1.0 if u_lin >= 1 else 0.0)
        la, qa = ba[n]; lb, qb = bb[n]
        if qa.dot(qb) < 0:
            qb = -qb
        out[n] = (la.lerp(lb, w), qa.slerp(qb, w))
    write_basis(P, out)
    first, second = ("foot_ik." + order[0], "foot_ik." + order[1])
    for f, (a, b) in ((first, (0.0, 0.58)), (second, (0.42, 1.0))):
        w = smooth((u_lin - a) / (b - a))
        Ma, Mb = fa[f], fb[f]
        dist = (Mb.translation.xy - Ma.translation.xy).length
        p = Ma.translation.lerp(Mb.translation, w)
        p.z += 0.075 * P.s * math.sin(math.pi * w) * min(1.0, dist / 0.04)
        qa, qb = Ma.to_quaternion(), Mb.to_quaternion()
        if qa.dot(qb) < 0:
            qb = -qb
        q = qa.slerp(qb, w)
        lift_pitch = Quaternion((1, 0, 0), math.radians(10 * math.sin(math.pi * w) * min(1.0, dist / 0.04)))
        M = (q @ lift_pitch).to_matrix().to_4x4(); M.translation = p
        P._set(P.pb[f], M)
    P.legfix()


def sample(P, fn):
    P.begin(); fn(); return snap(P)


def pose_at(P, t):
    """the whole reel: returns the segment name"""
    for nm, a, b in SEG:
        if t < b or nm == SEG[-1][0]:
            break
    lt = t - a; dur = b - a; u = min(lt / dur, 1.0)
    if nm == "idle":
        P.begin(); s_idle(P, t, staff_butt_idle(P))
    elif nm == "t_idle_walk":
        bi = staff_butt_idle(P); bw = staff_butt_walk(P, 0.0)
        w = smooth(u); butt = bi.lerp(bw, w); butt.z += 0.08 * P.s * math.sin(math.pi * w)
        A = sample(P, lambda: s_idle(P, t, butt))
        B = sample(P, lambda: s_walk(P, t, 0.0, butt))
        crossfade(P, A, B, u, dur, "LR")
        staff_arm(P, butt)
    elif nm == "walk":
        tw = walk_time(lt)
        P.begin(); s_walk(P, t, tw, staff_butt_walk(P, tw))
    elif nm == "t_walk_spear":
        butt = staff_butt_walk(P, TW_END)
        A = sample(P, lambda: s_walk(P, t, TW_END, butt))
        B = sample(P, lambda: s_spear(P, t, 0.0))
        crossfade(P, A, B, u, dur, "RL")                               # the right foot was toeing off: it steps first
    elif nm == "spear":
        P.begin(); s_spear(P, t, SPEAR_WARP(lt))
    elif nm == "t_spear_gada":
        A = sample(P, lambda: s_spear(P, t, 1.45))
        B = sample(P, lambda: s_gada(P, t, 0.0))
        crossfade(P, A, B, u, dur, "LR")
    elif nm == "gada":
        P.begin(); s_gada(P, t, GADA_WARP(lt))
    else:
        P.begin(); s_gada(P, t, 1.8)
    return nm


# ==== props ==================================================================================================================
def mat(name, col, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col; b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    return m


def make_props(s):
    wood = mat("shalya_wood", (0.16, 0.08, 0.035, 1), 0, 0.55)
    iron = mat("shalya_iron", (0.62, 0.6, 0.56, 1), 0.85, 0.32)
    gold = mat("shalya_gold", (0.8, 0.55, 0.18, 1), 0.9, 0.3)
    col = bpy.data.collections.new("SHALYA_props"); bpy.context.scene.collection.children.link(col)

    def cyl(r, z0, z1, m, v=12):
        bpy.ops.mesh.primitive_cylinder_add(radius=r * s, depth=(z1 - z0) * s, location=(0, 0, (z0 + z1) / 2 * s), vertices=v)
        o = bpy.context.object; o.data.materials.append(m); return o

    def join(objs, name):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join(); o = bpy.context.object; o.name = name
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
        o.rotation_mode = "QUATERNION"
        return o
    parts = [cyl(0.017, -SPEAR_BACK, 1.38, wood), cyl(0.021, -SPEAR_BACK, -SPEAR_BACK + 0.06, iron),
             cyl(0.022, 1.36, 1.42, gold)]
    bpy.ops.mesh.primitive_cone_add(radius1=0.034 * s, depth=0.26 * s, location=(0, 0, 1.55 * s), vertices=8)
    tip = bpy.context.object; tip.scale = (1, 0.35, 1); tip.data.materials.append(iron)
    spear = join(parts + [tip], "SHALYA_spear")
    sh = cyl(0.022, -0.14, 0.78, wood)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13 * s, location=(0, 0, 0.88 * s), segments=16, ring_count=10)
    hd = bpy.context.object; hd.data.materials.append(iron)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.12 * s, minor_radius=0.02 * s, location=(0, 0, 0.88 * s))
    ring = bpy.context.object; ring.data.materials.append(gold)
    gada = join([sh, hd, ring, cyl(0.03, 0.74, 0.79, gold)], "SHALYA_gada")
    return spear, gada


def hand_frame(P, sd="R"):
    """the held prop's frame: z along the thumb side of the fist (the shaft), origin at the grip"""
    Rh = P.wm(f"hand_fk.{sd}").to_3x3().normalized()
    b = (Rh @ P.L[sd]["t_loc"]).normalized(); y = Rh @ Vector((0, 1, 0))
    y = (y - b * y.dot(b)).normalized(); x = y.cross(b)
    M = Matrix((x, y, b)).transposed().to_4x4(); M.translation = P.grip_point(sd)
    return M


def blend_mat(Ma, Mb, w):
    qa, qb = Ma.to_quaternion(), Mb.to_quaternion()
    if qa.dot(qb) < 0:
        qb = -qb
    M = qa.slerp(qb, w).to_matrix().to_4x4(); M.translation = Ma.translation.lerp(Mb.translation, w)
    return M


def spear_drop(M0, vel, frames, s):
    """the released spear: falls with gravity, tips over to lie flat along its heading, lands and bounces to rest"""
    out = []
    p = M0.translation.copy(); v = vel.copy(); q0 = M0.to_quaternion()
    z_axis = M0.to_3x3().col[2]; head = Vector((z_axis.x, z_axis.y, 0))
    head = head.normalized() if head.length > 1e-3 else Vector((0, -1, 0))
    flat_z = head; flat_x = Vector((0, 0, 1)).cross(flat_z).normalized(); flat_y = flat_z.cross(flat_x)
    q_flat = Matrix((flat_x, flat_y, flat_z)).transposed().to_quaternion()
    if q0.dot(q_flat) < 0:
        q_flat = -q_flat
    rest_z = 0.025 * s; landed = None; g = 9.81; dt = 1 / FPS
    for i in range(frames):
        if landed is None:
            v.z -= g * dt; p = p + v * dt
            v.xy = v.xy * 0.9
            fall = min(1.0, max(0.0, (M0.translation.z - p.z) / max(M0.translation.z - rest_z, 1e-3)))
            q = q0.slerp(q_flat, smooth(fall ** 0.7))
            if p.z <= rest_z:
                p.z = rest_z; landed = i
        if landed is not None:
            tau = (i - landed) * dt
            p.z = rest_z + 0.05 * s * math.exp(-7 * tau) * abs(math.sin(2 * math.pi * 2.6 * tau))
            q = q_flat.copy()
            roll = 10 * math.exp(-6 * tau) * math.sin(2 * math.pi * 1.7 * tau)
            q = q @ Quaternion((0, 0, 1), math.radians(roll))
        M = q.to_matrix().to_4x4(); M.translation = p.copy()
        out.append(M)
    return out


# ==== beard: damped pendulum on the head's acceleration ===================================================================
def beard_offsets(heads, pivots, fps=FPS, omega=2 * math.pi * 2.4, zeta=0.5, L=0.3, lim=12.0):
    """heads: world 3x3 of the head per frame; pivots: world pivot per frame. Returns (pitch, side) degrees per frame"""
    n = len(heads); dt = 1 / fps
    vel = [Vector()] * n; acc = [Vector()] * n
    for i in range(1, n - 1):
        acc[i] = (pivots[i + 1] - 2 * pivots[i] + pivots[i - 1]) / (dt * dt)
    acc = [sum(acc[max(0, i - 1): i + 2], Vector()) / len(acc[max(0, i - 1): i + 2]) for i in range(n)]   # 3-frame smoothing
    ang = []                                                           # head pitch/side angles to get angular accel
    for R in heads:
        fwd = R @ Vector((0, -1, 0)); up = R @ Vector((0, 0, 1))
        ang.append((math.atan2(-fwd.z, -fwd.y), math.atan2(up.x, up.z)))
    out = []; x = [0.0, 0.0]; xv = [0.0, 0.0]
    for i in range(n):
        Rinv = heads[i].transposed()
        al = Rinv @ acc[i]
        aa = [0.0, 0.0]
        if 0 < i < n - 1:
            aa = [(ang[i + 1][k] - 2 * ang[i][k] + ang[i - 1][k]) / (dt * dt) for k in range(2)]
        drive = [(al.y / L) - aa[0], (-al.x / L) - aa[1]]               # a forward jerk swings the beard back
        for _ in range(4):
            h = dt / 4
            for k in range(2):
                a = -omega * omega * x[k] - 2 * zeta * omega * xv[k] + drive[k]
                xv[k] += a * h; x[k] += xv[k] * h
        out.append(tuple(max(-lim, min(lim, math.degrees(v))) for v in x))
    return out


# ==== main ===================================================================================================================
def main():
    a = common.argv()
    src = a[a.index("--src") + 1] if "--src" in a else SRC
    out = pathlib.Path(a[a.index("--out") + 1] if "--out" in a else OUT); out.mkdir(parents=True, exist_ok=True)
    step = int(a[a.index("--step") + 1]) if "--step" in a else 2
    render = "--no-render" not in a
    t_start = time.time()
    common.load(src)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.render.fps_base = 1
    rig = bpy.data.objects.get(f"{NAME}_rig")
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent == rig or o.find_armature() == rig)]
    saved = []
    for o in meshes:
        for m in o.modifiers:
            if m.show_viewport:
                saved.append(m); m.show_viewport = False
    if rig.animation_data:
        rig.animation_data.action = None
    P = AL.Poser(rig, None)                                            # body only: no face keys
    for n in P.ctrl:
        P.pb[n].rotation_mode = "QUATERNION"
    s = P.s
    print(f"rig {rig.name} H {P.H:.3f} s {s:.3f}  reel {T_END:.2f} s  segments " + ", ".join(f"{n} {a:.2f}-{b:.2f}" for n, a, b in SEG), flush=True)

    # ---- bake the reel ----------------------------------------------------------------------------------------------------
    N = int(round(T_END * FPS)) + 1
    rec = {n: [] for n in P.ctrl}
    checks = dict(slide=0.0, slide_frames=0, ground=0.0, hand_in_body=0, overstretch=0)
    prev = {}
    seg_of, hands, heads, pivots, roots, staff = [], [], [], [], [], []
    beard = bpy.data.objects.get(f"{NAME}_beard")
    bpy.context.view_layer.update()
    tb = time.time()
    staff_prev = None; staff_slide = 0.0
    for f in range(N):
        t = f / FPS
        nm = pose_at(P, t)
        bpy.context.view_layer.update()
        for n in P.ctrl:
            l, q, _ = P.pb[n].matrix_basis.decompose(); rec[n].append((tuple(l), tuple(q)))
        AL._measure(P, checks, prev, f)
        seg_of.append(nm); hands.append(hand_frame(P)); roots.append(P.wp("root").copy())
        Hm = P.wm("DEF-spine.006"); heads.append(Hm.to_3x3().normalized()); pivots.append(Hm.translation.copy())
        Hs = hands[-1]; butt = Hs.translation - Hs.to_3x3().col[2] * SPEAR_BACK * s
        staff.append(butt)
        if nm in ("idle", "walk") and staff_prev is not None and butt.z < 0.01 and staff_prev.z < 0.01:
            staff_slide = max(staff_slide, (butt.xy - staff_prev.xy).length * FPS)
        staff_prev = butt
        if f % 24 == 0:
            print(f"  f{f + 1:4d} {nm:14s} {time.time() - tb:6.1f} s", flush=True)
    print(f"baked {N} frames in {time.time() - tb:.1f} s; foot slide max {checks['slide']:.3f} m/s ({checks['slide_frames']} f), "
          f"staff slide {staff_slide:.3f} m/s, toe below rest {checks['ground']:+.3f} m, hand_in_body {checks['hand_in_body']}, "
          f"overstretch {checks['overstretch']}", flush=True)
    staff_z = [round(b.z, 3) for b, nm in zip(staff, seg_of) if nm in ("idle", "walk")]

    # ---- actions: the whole reel, plus one per segment -------------------------------------------------------------------
    def build(name, f0, f1):
        act = bpy.data.actions.new(name); act.use_fake_user = True
        slot = act.slots.new(id_type="OBJECT", name=rig.name)
        cb = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        nk = 0
        for n in P.ctrl:
            fr = rec[n][f0:f1]
            locs = [r[0] for r in fr]; qs = [list(r[1]) for r in fr]
            for i in range(1, len(qs)):
                if sum(x * y for x, y in zip(qs[i], qs[i - 1])) < 0:
                    qs[i] = [-x for x in qs[i]]
            base = f'pose.bones["{n}"]'
            if any(abs(v) > 1e-6 for l in locs for v in l):
                for i in range(3):
                    nk += AL._fcurve(cb, base + ".location", i, n, [l[i] for l in locs], 0.0004)[1]
            if any(abs(q[0] - 1) > 1e-6 for q in qs):
                for i in range(4):
                    nk += AL._fcurve(cb, base + ".rotation_quaternion", i, n, [q[i] for q in qs], 0.0006)[1]
        for sd in "LR":
            for bone, prop, v in ((f"upper_arm_parent.{sd}", "IK_FK", 1.0), (f"thigh_parent.{sd}", "IK_FK", 0.0),
                                  (f"thigh_parent.{sd}", "IK_Stretch", 0.0)):
                AL._fcurve(cb, f'pose.bones["{bone}"]["{prop}"]', 0, bone, [v, v], 1)
        act.frame_range = (1, f1 - f0); act.use_frame_range = True
        return act, slot, nk
    reel, slot, nk = build("demo_shalya_reel", 0, N)
    rig.animation_data_create(); rig.animation_data.action = reel; rig.animation_data.action_slot = slot
    seg_actions = {}
    for nm, cat, a0, b0 in (("idle", "locomotion_idle_battle_ready_old", "idle", "idle"), ("walk", "locomotion_walk_old", "walk", "walk"),
                            ("spear", "fight_spear_thrust_old", "spear", "spear"), ("gada", "fight_gada_swing_side_old", "gada", "gada")):
        f0 = int(round(SEGT[a0][0] * FPS)); f1 = min(N, int(round(SEGT[b0][1] * FPS)) + 1)
        act, _, k = build(cat, f0, f1); seg_actions[cat] = [f0 + 1, f1]
    for m in saved:
        m.show_viewport = True
    for o in meshes:
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.show_render = False                                 # render speed; the cage is dense already
    sc.frame_start, sc.frame_end = 1, N
    for nm, a0, b0 in SEG:
        sc.timeline_markers.new(nm, frame=int(round(a0 * FPS)) + 1)

    # ---- props: spear (staff -> thrust -> dropped), gada (on his back -> drawn -> swung) ---------------------------------
    spear, gada = make_props(s)
    f_drop = int(round(SEGT["t_spear_gada"][0] * FPS)) + 3                # both hands open just after the transition starts
    f_g0 = int(round((SEGT["t_spear_gada"][0] + 0.25) * FPS))             # the hand meets the mace
    f_g1 = int(round(SEGT["t_spear_gada"][1] * FPS))
    sp = [hands[f] for f in range(f_drop)]
    vel = (hands[f_drop - 1].translation - hands[f_drop - 3].translation) * (FPS / 2)
    sp += spear_drop(hands[f_drop - 1], vel, N - f_drop, s)
    # the slot on his back: where the drawn mace sits at the clip's first frame, pushed back off the shoulder
    P.begin(); s_gada(P, SEGT["gada"][0], 0.0); bpy.context.view_layer.update()
    chest0 = P.wm("DEF-spine.003"); cq = P.chest_q()                  # hero-frame rotation of the chest
    zb = (cq @ Vector((-0.4, 0.18, 0.9))).normalized()                 # shaft slung across his back, head out by the right shoulder
    xb = cq @ Vector((1, 0, 0)); xb = (xb - zb * xb.dot(zb)).normalized()
    slot_w = Matrix((xb, zb.cross(xb), zb)).transposed().to_4x4()
    slot_w.translation = P.wp("DEF-spine") + cq @ (Vector((0.05, 0.17, -0.08)) * s)
    rel = chest0.inverted() @ slot_w
    arc = cq @ (Vector((0, 0.16, 0.22)) * s)                            # drawn up and over the shoulder, not through him
    chest_frames = []
    for f in range(N):
        sc.frame_set(f + 1)
        chest_frames.append(P.wm("DEF-spine.003").copy())
    gd = []
    for f in range(N):
        on_back = chest_frames[f] @ rel
        w = smooth((f - f_g0) / max(f_g1 - f_g0, 1))
        if f_g0 <= f < f_g1:
            M = blend_mat(on_back, hands[f], w); M.translation = M.translation + arc * math.sin(math.pi * w)
            gd.append(M)
        else:
            gd.append(on_back if f < f_g0 else hands[f])
    for o, Ms in ((spear, sp), (gada, gd)):
        for f, M in enumerate(Ms):
            o.matrix_world = M
            o.keyframe_insert("location", frame=f + 1); o.keyframe_insert("rotation_quaternion", frame=f + 1)
    spear_rest_z = round(min(M.translation.z for M in sp[f_drop:]), 3)

    # ---- beard secondary -------------------------------------------------------------------------------------------------
    beard_peak = 0.0
    if beard is not None:
        sc.frame_set(1)
        bb = [beard.matrix_world @ Vector(c) for c in beard.bound_box]
        top = Vector((sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb) - 0.01 * s))
        rest_head = P.wm("DEF-spine.006")
        piv_head = rest_head.inverted() @ top
        offs = beard_offsets(heads, [pv + h @ piv_head for pv, h in zip(pivots, heads)])
        Mp = beard.matrix_world @ beard.matrix_basis.inverted()
        p_b = Mp.inverted() @ top
        Rinv = Mp.to_3x3().normalized().inverted()
        ax_x = (Rinv @ (rest_head.to_3x3().normalized() @ Vector((1, 0, 0)))).normalized()
        ax_y = (Rinv @ (rest_head.to_3x3().normalized() @ Vector((0, 1, 0)))).normalized()
        B0 = beard.matrix_basis.copy(); beard.rotation_mode = "QUATERNION"
        for f, (px, py) in enumerate(offs):
            R = (Quaternion(ax_x, math.radians(px)) @ Quaternion(ax_y, math.radians(py))).to_matrix().to_4x4()
            beard.matrix_basis = Matrix.Translation(p_b) @ R @ Matrix.Translation(-p_b) @ B0
            beard.keyframe_insert("location", frame=f + 1); beard.keyframe_insert("rotation_quaternion", frame=f + 1)
        beard_peak = max(max(abs(a), abs(b)) for a, b in offs)
        print(f"beard secondary: peak {beard_peak:.1f} deg", flush=True)

    # ---- stage: ground, 3 lights, tracking camera, label -----------------------------------------------------------------
    had = {o.name for o in bpy.data.objects}
    sc2 = common.studio_scene(target_height=P.H, size=480, samples=12)
    sc2.render.resolution_x, sc2.render.resolution_y = 480, 640
    sc2.render.threads_mode = "FIXED"; sc2.render.threads = 1
    sc2.render.use_persistent_data = True
    c = sc2.cycles                                                      # 20 agents share 4 cores: lean light paths
    c.samples = 8; c.use_denoising = True; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 1
    c.transparent_max_bounces = 2; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False
    c.use_adaptive_sampling = True
    ymid = root_end() * s * 0.6
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name not in had]:
        o.location.y += ymid
        o.rotation_euler = (Vector((0, ymid, P.H * 0.55)) - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    g = bpy.context.object; g.name = "DEMO_ground"; g.data.materials.append(mat("ground", (0.4, 0.35, 0.29, 1), 0, 0.85))
    cam = bpy.data.objects.new("DEMO_cam", bpy.data.cameras.new("DEMO_cam")); cam.data.lens = 45
    sc.collection.objects.link(cam); sc.camera = cam
    ys = [r.y for r in roots]
    for f in range(N):
        win = ys[max(0, f - 12): f + 13]; yc = sum(win) / len(win) - 0.25 * s
        tgt = Vector((0.0, yc, P.H * 0.5))
        cam.location = tgt + Vector((2.0, -3.1, 0.45)).normalized() * 3.9 * s
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f + 1); cam.keyframe_insert("rotation_euler", frame=f + 1)
    txt_d = bpy.data.curves.new("label", "FONT"); txt_d.size = 0.026
    txt = bpy.data.objects.new("DEMO_label", txt_d); sc.collection.objects.link(txt)
    tm = bpy.data.materials.new("label"); tm.use_nodes = True
    em = tm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, 1, 0.85, 1)
    tm.node_tree.links.new(em.outputs[0], tm.node_tree.nodes["Material Output"].inputs[0]); txt_d.materials.append(tm)
    txt.parent = cam; txt.location = (-0.28, 0.36, -1.0)
    txt_d.body = "SHALYA  body animation demo"
    sc.frame_set(1)
    blend = common.save(out / f"{NAME}_demo.blend")

    report = dict(asset=NAME, source=src, rig=rig.name, rig_type="Rigify (IK legs no stretch, FK arms; IK_FK keyed)",
                  hero_height=round(P.H, 3), fps=FPS, frames=N, seconds=round((N - 1) / FPS, 2),
                  segments={nm: [int(round(a0 * FPS)) + 1, int(round(b0 * FPS)) + 1] for nm, a0, b0 in SEG},
                  actions=dict(demo_shalya_reel=[1, N], **seg_actions), keys=nk,
                  foot_slide_max_mps=round(checks["slide"], 3), foot_slide_frames=checks["slide_frames"],
                  toe_below_rest_m=round(checks["ground"], 3), hand_in_body_frames=checks["hand_in_body"],
                  leg_overstretch_frames=checks["overstretch"], staff_butt_slide_max_mps=round(staff_slide, 3),
                  staff_butt_z_range=[min(staff_z), max(staff_z)], spear_rest_z=spear_rest_z,
                  beard_peak_deg=round(beard_peak, 1), blend=str(blend), bake_seconds=round(time.time() - t_start, 1))
    print(json.dumps(report, indent=1), flush=True)

    # ---- render on twos ----------------------------------------------------------------------------------------------------
    if render:
        tmp = pathlib.Path("/tmp/shalya_demo_frames"); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        tr = time.time()
        frames = list(range(1, N + 1, step))
        labels = {"idle": "idle  (battle ready, spear as staff)", "t_idle_walk": "walk", "walk": "walk  (0.8x, heavy)",
                  "t_walk_spear": "spear thrust", "spear": "spear thrust", "t_spear_gada": "drops spear, draws gada",
                  "gada": "gada side swing", "hold": "gada side swing"}
        key_f = int(round((SEGT["spear"][0] + 0.85) * FPS)) + 1
        mp4 = out / f"{NAME}_demo.mp4"
        key_i = min(range(len(frames)), key=lambda i: abs(frames[i] - key_f))

        def encode(idx, fps):
            seq = tmp / f"seq{fps}"; shutil.rmtree(seq, ignore_errors=True); seq.mkdir()
            for k, i in enumerate(idx):
                (seq / f"{k:04d}.png").symlink_to(tmp / f"{i:04d}.png")
            subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(seq / "%04d.png"),
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
        # pass 1 renders every other frame of the twos (a 6 fps preview exists early), pass 2 fills in the rest
        order = list(range(0, len(frames), 2)) + list(range(1, len(frames), 2))
        if key_i not in order[:1]:
            order.remove(key_i); order.insert(0, key_i)
        done = set(); previewed = False
        for j, i in enumerate(order):
            f = frames[i]
            sc.frame_set(f)
            txt_d.body = f"SHALYA   {labels[seg_of[f - 1]]}   f{f}"
            sc.render.filepath = str(tmp / f"{i:04d}.png")
            bpy.ops.render.render(write_still=True); done.add(i)
            if i == key_i:
                shutil.copy(tmp / f"{i:04d}.png", out / f"{NAME}_key.png")
            if j in (2, 10, 30):
                per = (time.time() - tr) / (j + 1)
                print(f"render {j + 1}/{len(frames)} ~{per:.1f} s/frame, est total {per * len(frames) / 60:.1f} min", flush=True)
            if not previewed and all(k in done for k in range(0, len(frames), 2)) and j < len(frames) - 1:
                previewed = True
                encode(list(range(0, len(frames), 2)), FPS // step // 2)
                print(f"preview mp4 (6 fps) written after {time.time() - tr:.0f} s", flush=True)
        encode(list(range(len(frames))), FPS // step)
        report.update(mp4=str(mp4), key_png=str(out / f"{NAME}_key.png"), render_frames=len(frames),
                      render_seconds=round(time.time() - tr, 1))
    (out / f"{NAME}_demo.json").write_text(json.dumps(report, indent=1))
    print("done", round(time.time() - t_start, 1), "s", flush=True)


if __name__ == "__main__":
    main()
