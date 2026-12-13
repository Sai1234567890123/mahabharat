"""props_ritual.py - body-animation pass A20, group `props_ritual`.

Rigs and animates the movable ritual / household / dice props of
studio/assets/india_pack/props_vessels_ritual/glb/ and renders a short demo per asset.

Process applied (see body_anim_brief.md):
  1. Rig layer: every GLB is one fused mesh, so parts are picked per vertex by material,
     loose-part (connected component) and position; an armature `<ASSET>_rig` gets a `root`
     bone at the base/grip/hook plus one bone per moving part (clapper, chain, lamp, sling,
     pot, rod, pestle, rice, die.N, feather.N, tassel.N, garland.N). Chains are weighted
     smoothly along their length, rigid parts get weight 1.
  2. Blocking -> spline -> polish: the primary motion of each asset is authored as key poses.
     Action `prop_<move>_blocking` keeps only those key poses with CONSTANT interpolation
     (fake user, saved in the .blend for review). The final action `prop_<move>` is the
     splined (eased in/out) primary plus the polish pass baked per frame: overlap offsets of
     1-3 frames down chains, follow-through, settle, moving holds.
  3. Weight and contact: anticipation before every heavy move (pestle hang, bell pull-back,
     dice shake, winnow dip); impacts are accelerating (ease-in) into contact; dice height is
     solved from the rotated box so the lowest corner touches z=0 exactly at contact; contact
     and drift are measured on the evaluated mesh and written to metrics.json.
  4. Secondary: clappers, lamp bowl, butter pot, rice, tassel, feather and garland chains use
     damped-spring simulations driven by the primary's acceleration, baked to keys.
  5. Demo: 400x400 Cycles, threads=1, rendered on twos, 12 fps mp4 with asset id overlay,
     plus key still and the .blend.

Run (one Blender process, assets batched to save load time):
  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_ritual.py [ASSET ...]
  python3 -I .../props_ritual.py --static-only      # only writes static_list.csv
  python3 -I .../props_ritual.py --no-render ASSET  # rig + blend only
"""
import sys, os, math, json, time, csv, subprocess, shutil, random
import bpy
import numpy as np
from mathutils import Matrix, Vector, Quaternion

SRC = '/home/claude/mahabharat/studio/assets/india_pack/props_vessels_ritual/glb/'
OUT = '/mnt/project-files/body-anim/props_ritual/'
FPS = 24
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

MOVABLE = ['IPK_Rit_Ghanta_Hand', 'IPK_Rit_Ghanta_Temple', 'IPK_Rit_HangingLamp',
           'IPK_Rit_Garland_Hanging', 'IPK_Hh_Chheenka_ButterPot', 'IPK_Hh_ButterChurn',
           'IPK_Hh_Ulukhal_Musal', 'IPK_Hh_Winnow_Soop', 'IPK_Hh_Winnow_Soop_Rice',
           'IPK_Dice_Pasa_Single', 'IPK_Dice_Pasa_Set3', 'IPK_Dice_Pasa_Shakuni',
           'IPK_Rit_PeacockFeather', 'IPK_Rit_Bansuri_Tassel', 'IPK_Rit_AartiThali']

# ----------------------------------------------------------------------------- math helpers
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)

def ease_in(u):
    u = min(max(u, 0.0), 1.0)
    return u * u

def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) * (1 - u)

def keyed(keys, f):
    """Spline pass: interpolate key poses [(frame, value), ...] with slow-in/slow-out."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * smooth((f - f0) / (f1 - f0))
    return keys[-1][1]

def stepped(keys, f):
    """Blocking pass: hold each key pose until the next one."""
    v = keys[0][1]
    for k, val in keys:
        if f >= k:
            v = val
    return v

def rot(axis, ang_deg):
    return Matrix.Rotation(math.radians(ang_deg), 4, Vector(axis))

def about(pivot, M):
    p = Vector(pivot)
    return Matrix.Translation(p) @ M @ Matrix.Translation(-p)

def trans(v):
    return Matrix.Translation(Vector(v))

def spring(drive, omega, zeta, clamp=None, rest=0.4, sub=8):
    """Damped spring phi'' = -w^2 phi - 2 z w phi' - drive(t); optional hard stops
    (+-clamp, restitution `rest`) model a clapper hitting the bell wall. Returns phi per frame
    and the list of frames where a stop was hit."""
    n = len(drive)
    dt = 1.0 / FPS / sub
    phi = vel = 0.0
    out, hits = [], []
    for i in range(n):
        a_drive = drive[i]
        for _ in range(sub):
            acc = -omega * omega * phi - 2 * zeta * omega * vel - a_drive
            vel += acc * dt
            phi += vel * dt
            if clamp is not None and abs(phi) > clamp:
                phi = math.copysign(clamp, phi)
                if abs(vel) > 0.05:
                    hits.append(i + 1)
                vel = -vel * rest
        out.append(phi)
    return out, sorted(set(hits))

def second_deriv(vals):
    v = np.array(vals, dtype=float)
    d = np.zeros_like(v)
    d[1:-1] = (v[2:] - 2 * v[1:-1] + v[:-2]) * FPS * FPS
    return list(d)

def delay(vals, k):
    return [vals[max(0, i - k)] for i in range(len(vals))]

# ----------------------------------------------------------------------------- scene helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def import_asset(asset):
    bpy.ops.import_scene.gltf(filepath=SRC + asset + '.glb')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in bpy.data.objects:
        o.select_set(o.type == 'MESH')
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    ob.name = asset
    return ob

def mesh_arrays(ob):
    me = ob.data
    n = len(me.vertices)
    co = np.zeros(n * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(n, 3)
    mat = np.full(n, '', dtype=object)
    for p in me.polygons:
        name = me.materials[p.material_index].name if me.materials else ''
        for vi in p.vertices:
            mat[vi] = name
    # connected components (loose parts)
    ne = len(me.edges)
    ed = np.zeros(ne * 2, dtype=np.int64)
    me.edges.foreach_get('vertices', ed)
    ed = ed.reshape(ne, 2)
    parent = np.arange(n)
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b in ed:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    comp = np.array([find(i) for i in range(n)])
    return co, mat, comp

def build_rig(asset, ob, bones):
    """bones: list of (name, head, tail, parent)."""
    arm = bpy.data.armatures.new(asset + '_rig')
    rig = bpy.data.objects.new(asset + '_rig', arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    for o in bpy.data.objects:
        o.select_set(o == rig)
    bpy.ops.object.mode_set(mode='EDIT')
    for name, h, t, par in bones:
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = Vector(h), Vector(t)
        eb.roll = 0.0
        if par:
            eb.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'
    rig.show_in_front = True
    ob.parent = rig
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return rig

def assign_weights(ob, weights):
    """weights: dict bone -> np.array(n) of weights."""
    total = sum(weights.values())
    total[total == 0] = 1.0
    for name, w in weights.items():
        vg = ob.vertex_groups.new(name=name)
        w = w / total
        for val in np.unique(np.round(w[w > 1e-4], 3)):
            idx = np.nonzero(np.abs(np.round(w, 3) - val) < 1e-9)[0].tolist()
            if idx:
                vg.add(idx, float(val), 'REPLACE')

def chain_weights(s, edges):
    """Smooth weights along a chain parameter s. edges = bone boundaries (len nbones+1)
    ascending. Returns list of arrays, one per bone, blending linearly between bone centres."""
    nb = len(edges) - 1
    centers = [(edges[i] + edges[i + 1]) / 2 for i in range(nb)]
    ws = [np.zeros_like(s) for _ in range(nb)]
    sc = np.clip(s, centers[0], centers[-1])
    for i in range(nb - 1):
        c0, c1 = centers[i], centers[i + 1]
        m = (sc >= c0) & (sc <= c1)
        u = (sc[m] - c0) / (c1 - c0)
        ws[i][m] += 1 - u
        ws[i + 1][m] += u
    if nb == 1:
        ws[0][:] = 1
    return ws

def pose_T(rig, name, T):
    """Pose bone so the rest geometry it carries undergoes rigid transform T (rest space,
    relative to its parent's effect)."""
    pb = rig.pose.bones[name]
    Mr = pb.bone.matrix_local
    B = Mr.inverted() @ T @ Mr
    loc, q, _ = B.decompose()
    pb.location = loc
    pb.rotation_quaternion = q

def bake(rig, action_name, frames, posefn, interp='BEZIER', keep=False):
    rig.animation_data_create()
    act = bpy.data.actions.new(action_name)
    rig.animation_data.action = act
    for f in frames:
        for name, T in posefn(f).items():
            pose_T(rig, name, T)
            pb = rig.pose.bones[name]
            pb.keyframe_insert('location', frame=f)
            pb.keyframe_insert('rotation_quaternion', frame=f)
    try:
        fcs = act.fcurves
    except AttributeError:  # layered actions (Blender 4.4+)
        fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = interp
    act.use_fake_user = True
    return act

# ----------------------------------------------------------------------------- asset specs
# Each spec(ob, co, mat, comp) returns dict:
#  bones, weights, move, frames, block_keys (frames), pose(f) -> {bone: T}, blocking(f), notes,
#  metrics(callback) optional, cam (view dir)

def spec_ghanta_hand(co, mat, comp):
    clap = (mat == 'M_iron')
    bones = [('root', (0, 0, 0.20), (0, 0, 0.24), None),
             ('clapper', (0, 0, 0.08), (0, 0, 0.017), 'root')]
    w = {'root': (~clap).astype(float), 'clapper': clap.astype(float)}
    N = 60
    lift_k = [(1, 0), (5, 0), (12, 0.14), (60, 0.14)]
    ang_k = [(1, 0), (12, 0), (16, -10), (23, 32), (31, -30), (39, 28), (47, -14), (53, 5), (60, 0)]
    lift = [keyed(lift_k, f) for f in range(1, N + 1)]
    ang = [keyed(ang_k, f) for f in range(1, N + 1)]
    # clapper: pendulum (L=6cm) in the bell frame driven by the bell's angular accel,
    # hard stop at the bell wall (+-17 deg) -> strikes
    drv = second_deriv([math.radians(a) for a in ang])
    phi, hits = spring(drv, 2 * math.pi * 2.0, 0.12, clamp=math.radians(17), rest=0.35)
    grip = Vector((0, 0, 0.20))
    def root_T(l, a):
        return trans((0, 0, l)) @ about(grip, rot((0, 1, 0), a))
    def pose(f):
        i = f - 1
        return {'root': root_T(lift[i], ang[i]),
                'clapper': about((0, 0, 0.08), rot((0, 1, 0), math.degrees(phi[i])))}
    def blocking(f):
        return {'root': root_T(stepped(lift_k, f), stepped(ang_k, f)), 'clapper': Matrix()}
    return dict(bones=bones, weights=w, move='bell_ring', frames=N,
                block_keys=[k for k, _ in ang_k], pose=pose, blocking=blocking,
                info={'clapper_strike_frames': hits},
                notes='Bell+handle rigid on root (grip at handle). Clapper = M_iron rod inside bell '
                      '(4 mm, barely visible from outside); lag+strikes simulated vs bell wall.')

def spec_ghanta_temple(co, mat, comp):
    clap = (mat == 'M_iron') & (co[:, 2] < 0.33)
    top = co[:, 2] > 0.93
    bones = [('root', (0, 0, 0.949), (0, 0, 1.0), None),
             ('bell', (0, 0, 0.949), (0, 0, 0.04), 'root'),
             ('clapper', (0, 0, 0.265), (0, 0, 0.0), 'bell')]
    w = {'root': top.astype(float), 'bell': (~top & ~clap).astype(float), 'clapper': clap.astype(float)}
    N = 60
    t0 = 12
    om = 2 * math.pi / 1.55
    def theta(f):
        if f < t0:
            return -4.0 * smooth((f - 1) / (t0 - 1))
        tau = (f - t0) / FPS
        return math.exp(-0.9 * tau) * (-4 * math.cos(om * tau) + 22 * math.sin(om * tau))
    ang = [theta(f) for f in range(1, N + 1)]
    drv = second_deriv([math.radians(a) for a in ang])
    phi, hits = spring(drv, 2 * math.pi * 1.1, 0.08, clamp=math.radians(9), rest=0.3)
    piv = (0, 0, 0.949)
    def pose(f):
        i = f - 1
        return {'root': Matrix(), 'bell': about(piv, rot((1, 0, 0), ang[i]) @ rot((0, 1, 0), 0.25 * ang[i])),
                'clapper': about((0, 0, 0.265), rot((1, 0, 0), math.degrees(phi[i])))}
    bk = [1, 12, 20, 29, 38, 47, 60]
    def blocking(f):
        k = max(x for x in bk if x <= f)
        return {'root': Matrix(), 'bell': about(piv, rot((1, 0, 0), theta(k))), 'clapper': Matrix()}
    return dict(bones=bones, weights=w, move='bell_swing', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={'clapper_strike_frames': hits},
                notes='Hook/top link static on root, bell+chain swing on `bell` (pivot at hook), '
                      'clapper (M_iron below z 0.33) lags as damped pendulum with wall strikes.')

def pendulum_spec(co, mat, top_z, split_z, low_name, move, amp, L, notes, twist=0.0, flame_note=False):
    topm = co[:, 2] > top_z
    low = co[:, 2] < split_z
    bones = [('root', (0, 0, top_z + 0.02), (0, 0, top_z + 0.06), None),
             ('chain', (0, 0, top_z), (0, 0, split_z), 'root'),
             (low_name, (0, 0, split_z), (0, 0, 0.0), 'chain')]
    w = {'root': topm.astype(float), 'chain': (~topm & ~low).astype(float), low_name: (low & ~topm).astype(float)}
    N = 60
    om = 2 * math.pi / (2 * math.pi * math.sqrt(L / 9.81))
    t0 = 10
    def th(f):  # anticipation: pulled back, released at t0, damped free swing
        if f < t0:
            return -0.35 * amp * smooth((f - 1) / (t0 - 1))
        tau = (f - t0) / FPS
        return math.exp(-0.5 * tau) * (-0.35 * amp * math.cos(om * tau) + amp * math.sin(om * tau))
    ang = [th(f) for f in range(1, N + 1)]
    side = [0.25 * a for a in delay(ang, 6)]  # slight elliptical path
    tw = [twist * math.exp(-0.4 * (f / FPS)) * math.sin(2 * math.pi * 0.45 * f / FPS) for f in range(1, N + 1)]
    drv = second_deriv([math.radians(a) for a in ang])
    lag, _ = spring(drv, 2 * math.pi * 2.0, 0.2)
    lag = delay(lag, 2)
    piv = (0, 0, top_z)
    def pose(f):
        i = f - 1
        return {'root': Matrix(),
                'chain': about(piv, rot((0, 1, 0), ang[i]) @ rot((1, 0, 0), side[i]) @ rot((0, 0, 1), tw[i])),
                low_name: about((0, 0, split_z), rot((0, 1, 0), 0.5 * math.degrees(lag[i])))}
    bk = [1, 10, 18, 29, 40, 51, 60]
    def blocking(f):
        k = max(x for x in bk if x <= f)
        return {'root': Matrix(), 'chain': about(piv, rot((0, 1, 0), th(k))), low_name: Matrix()}
    return dict(bones=bones, weights=w, move=move, frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={'pendulum_period_s': round(2 * math.pi / om, 2)}, notes=notes)

def spec_hanging_lamp(co, mat, comp):
    return pendulum_spec(co, mat, 0.93, 0.12, 'lamp', 'pendulum_sway', 16.0, 0.81,
                         'Hook static on root; chain swings as damped pendulum (period from L=0.81 m); '
                         'lamp bowl lags 2 frames (spring). Flames (M_lamp_flame) only ride along rigidly: '
                         'flame flicker is FX-team work.', twist=6.0)

def spec_chheenka(co, mat, comp):
    s = pendulum_spec(co, mat, 0.945, 0.23, 'pot', 'sling_sway', 13.0, 0.72,
                      'Iron hook static on root; rope sling swings with twist about the hook; '
                      'butter pot lags on a spring (overlap 2 f).', twist=18.0)
    return s

def spec_garland(co, mat, comp):
    ztop, zbot = 1.11, 0.085
    s = (ztop - co[:, 2]) / (ztop - zbot)
    nb = 5
    edges = list(np.linspace(0, 1, nb + 1))
    ws = chain_weights(s, edges)
    bones = [('root', (0, 0, ztop), (0, 0, ztop + 0.05), None)]
    zs = [ztop - e * (ztop - zbot) for e in edges]
    for i in range(nb):
        bones.append(('garland.%03d' % (i + 1), (0, 0, zs[i]), (0, 0, zs[i + 1]),
                      'root' if i == 0 else 'garland.%03d' % i))
    w = {'root': np.zeros(len(s))}
    for i in range(nb):
        w['garland.%03d' % (i + 1)] = ws[i]
    N = 60
    gust = [smooth((f - 1) / 14) * (1 - 0.55 * smooth((f - 30) / 30)) for f in range(1, N + 1)]
    def ang(i, f, axis_amp, phase0):
        g = gust[max(0, f - 1 - 2 * i)]  # 2-frame overlap per link
        return axis_amp * (0.6 + 0.25 * i) * g * math.sin(2 * math.pi * 0.7 * (f - 2 * i) / FPS + phase0)
    def pose(f):
        d = {'root': Matrix()}
        for i in range(nb):
            hz = zs[i]
            d['garland.%03d' % (i + 1)] = about((0, 0, hz), rot((1, 0, 0), ang(i, f, 7.0, 0.0)) @
                                                rot((0, 1, 0), ang(i, f, 2.5, 1.3)))
        return d
    bk = [1, 12, 23, 34, 45, 60]
    def blocking(f):
        k = max(x for x in bk if x <= f)
        d = {'root': Matrix()}
        for i in range(nb):
            d['garland.%03d' % (i + 1)] = about((0, 0, zs[i]), rot((1, 0, 0), 7.0 * gust[k - 1] *
                                                math.sin(2 * math.pi * 0.7 * k / FPS)) if i == 0 else Matrix())
        return d
    return dict(bones=bones, weights=w, move='garland_sway', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={}, notes='5-bone chain weighted smoothly along height; breeze gust '
                'with offset sine (2 f per link) and amplitude growing down the chain, decaying settle.')

def spec_churn(co, mat, comp):
    r = np.hypot(co[:, 0], co[:, 1])
    rod = (mat == 'M_wood_pale').astype(float)
    rope = (mat == 'M_rope')
    rw = np.where(rope, np.clip((0.115 - r) / 0.04, 0, 1), 0)
    w_rod = np.maximum(rod, rw)
    bones = [('root', (0, 0, 0), (0, 0, 0.1), None), ('rod', (0, 0, 0.04), (0, 0, 1.08), 'root')]
    w = {'root': 1 - w_rod, 'rod': w_rod}
    N = 60
    k = [(1, 0), (6, -25), (17, 190), (29, -190), (41, 190), (53, -20), (60, 0)]
    def pose(f):
        return {'root': Matrix(), 'rod': rot((0, 0, 1), keyed(k, f))}
    def blocking(f):
        return {'root': Matrix(), 'rod': rot((0, 0, 1), stepped(k, f))}
    return dict(bones=bones, weights=w, move='churn_twist', frames=N, block_keys=[a for a, _ in k],
                pose=pose, blocking=blocking, info={},
                notes='Pot, curd, post and rope ends static on root; churn rod (M_wood_pale) + rope wraps '
                      '(weights fade 7.5-11.5 cm from axis) twist +-190 deg, eased reversals, anticipation counter-twist.')

def spec_musal(co, mat, comp):
    p0 = np.array([0.0, 0.0, 0.262])
    p1 = np.array([0.0, 0.352, 1.677])
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    rel = co - p0
    t = rel @ d
    dist = np.linalg.norm(rel - np.outer(t, d), axis=1)
    near = (dist < 0.04) & (t > -0.02)
    # whole loose parts only
    pest = np.zeros(len(co), bool)
    for c in np.unique(comp[near]):
        m = comp == c
        if near[m].all():
            pest |= m
    bones = [('root', (0, 0, 0), (0, 0, 0.1), None), ('pestle', tuple(p0), tuple(p1), 'root')]
    w = {'root': (~pest).astype(float), 'pestle': pest.astype(float)}
    up = Vector(d).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    upright_deg = math.degrees(math.acos(d[2]))
    # upright, the pestle's lowest point sits higher than when leaning: seat it back on the
    # mortar floor (asset rest contact z) so impacts make true contact
    pr = co[pest] - p0
    upm = np.array(up.to_3x3())
    seat = float((pr @ upm.T)[:, 2].min() + p0[2] - co[pest, 2].min())
    N = 60
    # key poses: (frame, uprightness 0..1, lift m)
    ku = [(1, 0), (9, 1), (44, 1), (56, 0), (60, 0)]
    kl = [(1, 0), (9, 0.30), (14, 0.36), (18, 0.0), (20, 0.025), (22, 0.0), (28, 0.30), (32, 0.36),
          (36, 0.0), (38, 0.02), (40, 0.0), (44, 0.0), (60, 0)]
    impacts = [18, 22, 36, 40]
    def lift(f):
        # drops (14->18, 32->36) accelerate into contact (ease-in = gravity), rest splined
        for a, b, h in ((14, 18, 0.36), (32, 36, 0.36)):
            if a <= f <= b:
                return h * (1 - ease_in((f - a) / (b - a)))
        return keyed(kl, f)
    def T_of(u, l):
        q = Quaternion().slerp(up.to_quaternion(), u).to_matrix().to_4x4()
        return trans((0, 0, l - seat * u)) @ about(tuple(p0), q)
    def pose(f):
        return {'root': Matrix(), 'pestle': T_of(keyed(ku, f), lift(f))}
    def blocking(f):
        return {'root': Matrix(), 'pestle': T_of(stepped(ku, f), stepped(kl, f))}
    return dict(bones=bones, weights=w, move='pestle_pound', frames=N, block_keys=[a for a, _ in kl],
                pose=pose, blocking=blocking, info={'impact_frames': impacts, 'upright_rotation_deg': round(upright_deg, 1)},
                notes='Mortar static on root; pestle (loose parts within 4 cm of its axis) straightens, lifts, '
                      'hangs (anticipation), drops with ease-in to contact, small recoil, repeats, returns to lean.',
                contact_part='pestle', contact_floor=0.262)

def spec_soop(co, mat, comp, rice):
    ricem = (mat == 'M_rice') if rice else np.zeros(len(co), bool)
    grip = (0, 0.21, 0.03)
    bones = [('root', grip, (0, 0.21, 0.09), None)]
    w = {'root': (~ricem).astype(float)}
    if rice:
        bones.append(('rice', (0, 0, 0.02), (0, 0, 0.06), 'root'))
        w['rice'] = ricem.astype(float)
    N = 60
    kz = [(1, 0), (9, 0.16)]
    kp = [(1, 0), (9, 0)]
    f0 = 12
    for c in range(3):  # toss cycles: dip (anticipation) -> flick -> fall -> moving hold
        b = f0 + c * 15
        kz += [(b, 0.16), (b + 4, 0.13), (b + 7, 0.20), (b + 12, 0.155)]
        kp += [(b, 0), (b + 4, 4), (b + 7, -14), (b + 12, 1)]
    kz += [(60, 0.16)]
    kp += [(60, 0)]
    Z = [keyed(kz, f) for f in range(1, N + 1)]
    P = [keyed(kp, f) for f in range(1, N + 1)]
    def root_T(z, p):
        return trans((0, 0, z)) @ about(grip, rot((1, 0, 0), p))
    # rice: point mass with gravity resting on the tray (one-sided contact) -> airtime
    off = []
    hz, vz = 0.0, 0.0
    tray_prev = Z[0]
    for i in range(N):
        tray = Z[i]
        tray_v = (tray - tray_prev) * FPS
        tray_prev = tray
        rel = hz - tray
        for _ in range(8):
            vz -= 9.81 / FPS / 8
            hz += vz / FPS / 8
        if hz <= tray:
            hz, vz = tray, max(vz, tray_v)
        off.append(max(0.0, hz - tray))
    air = [i + 1 for i, o in enumerate(off) if o > 0.002]
    def pose(f):
        d = {'root': root_T(Z[f - 1], P[f - 1])}
        if rice:
            d['rice'] = trans((0, 0, off[f - 1])) @ about((0, 0, 0.02), rot((1, 0, 0), -0.6 * P[max(0, f - 3)] + 0.6 * P[f - 1]))
        return d
    def blocking(f):
        d = {'root': root_T(stepped(kz, f), stepped(kp, f))}
        if rice:
            d['rice'] = Matrix()
        return d
    info = {'rice_airborne_frames': air, 'rice_max_air_m': round(max(off), 3)} if rice else {}
    return dict(bones=bones, weights=w, move='winnow_toss', frames=N, block_keys=[a for a, _ in kz],
                pose=pose, blocking=blocking, info=info,
                notes='Tray rigid on root (grip at back rim); lift then 3 toss cycles (dip anticipation, flick, '
                      'fall, moving hold).' + (' Rice is a separate bone driven by a gravity point-mass with one-'
                      'sided tray contact, so it leaves the tray on the flick and lands back (no penetration).' if rice else ''))

def spec_dice(co, mat, comp, seed):
    # cluster loose parts into dice by bbox overlap
    comps = np.unique(comp)
    boxes = {c: (co[comp == c].min(0), co[comp == c].max(0)) for c in comps}
    par = {c: c for c in comps}
    def f_(a):
        while par[a] != a:
            a = par[a]
        return a
    cl = list(comps)
    for i, a in enumerate(cl):
        for b in cl[i + 1:]:
            (amin, amax), (bmin, bmax) = boxes[a], boxes[b]
            if np.all(amin <= bmax + 0.002) and np.all(bmin <= amax + 0.002):
                ra, rb = f_(a), f_(b)
                if ra != rb:
                    par[ra] = rb
    groups = {}
    for c in comps:
        groups.setdefault(f_(c), []).append(c)
    dice = []
    for g in groups.values():
        m = np.isin(comp, g)
        if m.sum() > 50:
            dice.append(m)
    dice.sort(key=lambda m: co[m, 0].mean())
    bones = [('root', (0, 0, 0), (0, 0, 0.03), None)]
    w = {'root': np.zeros(len(co))}
    dinfo = []
    for i, m in enumerate(dice):
        pts = co[m]
        c = (pts.min(0) + pts.max(0)) / 2
        u, s, vt = np.linalg.svd(pts - pts.mean(0), full_matrices=False)
        ax = vt[0]
        ax[2] = 0
        ax = ax / np.linalg.norm(ax)
        name = 'die.%03d' % (i + 1)
        bones.append((name, tuple(c), tuple(c + ax * 0.03), 'root'))
        w[name] = m.astype(float)
        # half-extents in the die's own frame (long, short, up)
        sh = np.cross([0, 0, 1], ax)
        rel = pts - c
        corners = np.array([rel @ ax, rel @ sh, rel[:, 2]]).T
        dinfo.append(dict(name=name, c=c, ax=ax, sh=sh, ext=np.abs(corners).max(0), pts=rel))
    leftover = ~np.any(dice, axis=0) if dice else np.ones(len(co), bool)
    w['root'] = leftover.astype(float)
    N = 60
    rng = random.Random(seed)
    plans = []
    for i, d in enumerate(dinfo):
        o = i * 2  # overlap: dice leave the hand 2 frames apart
        plans.append(dict(
            off=o, start=Vector((-0.24 + rng.uniform(-0.015, 0.015), 0.06 + rng.uniform(-0.02, 0.02), 0.0)),
            roll=180 * rng.choice([4, 5, 6]) * rng.choice([-1, 1]), yaw0=rng.uniform(-120, 120),
            pitch0=rng.uniform(-50, 50)))
    def die_T(d, p, f, block=False):
        o = p['off']
        fr, land, b1, b2, stop = 10 + o, 24 + o, 33 + o, 39 + o, 47 + o
        if f < fr:  # shake in the hand: anticipation jiggle, raised
            sh = 0.01 * math.sin(2 * math.pi * 3 * f / FPS) * smooth(f / 5)
            h = 0.13 + sh
            u = 0.0
        else:
            u = ease_out((f - fr) / (stop - fr))
            if f < land:  # ballistic flight (parabola from release height to contact)
                s_ = (f - fr) / (land - fr)
                h = 0.13 * (1 - s_) + 0.06 * 4 * s_ * (1 - s_)
            elif f < b1:
                s_ = (f - land) / (b1 - land)
                h = 0.025 * 4 * s_ * (1 - s_)
            elif f < b2:
                s_ = (f - b1) / (b2 - b1)
                h = 0.010 * 4 * s_ * (1 - s_)
            else:
                h = 0.0
        if block:
            u = round(u * 3) / 3
        pos = p['start'].lerp(Vector((0, 0, 0)), u)
        roll = p['roll'] * u
        yaw = p['yaw0'] * (1 - u)
        pitch = p['pitch0'] * (1 - smooth((f - fr) / (land - fr))) if f < land + 1 else 0.0
        if f >= stop:  # settle: tiny rock about long axis, decaying
            roll += 3.0 * math.exp(-(f - stop) / 2.5) * math.sin(2 * math.pi * 0.9 * (f - stop) / 3)
        A = Matrix.Rotation(math.radians(roll), 3, Vector(d['ax']))
        B = Matrix.Rotation(math.radians(pitch), 3, Vector(d['sh']))
        C = Matrix.Rotation(math.radians(yaw), 3, Vector((0, 0, 1)))
        R = C @ B @ A
        Rn = np.array(R)
        low = (d['pts'] @ Rn.T)[:, 2].min()
        rest_low = d['pts'][:, 2].min()
        dz = h + (rest_low - low)
        c = Vector(d['c'])
        return trans(pos + Vector((0, 0, dz))) @ about(tuple(c), R.to_4x4())
    def pose(f):
        r = {'root': Matrix()}
        for d, p in zip(dinfo, plans):
            r[d['name']] = die_T(d, p, f)
        return r
    bk = [1, 10, 17, 24, 33, 39, 47, 60]
    def blocking(f):
        k = max(x for x in bk if x <= f)
        r = {'root': Matrix()}
        for d, p in zip(dinfo, plans):
            r[d['name']] = die_T(d, p, k, block=True)
        return r
    contact = []
    for p in plans:
        o = p['off']
        contact += [24 + o, 33 + o, 39 + o]
    return dict(bones=bones, weights=w, move='dice_throw', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={'dice_count': len(dinfo), 'contact_frames': sorted(set(contact))},
                notes='Each die (loose parts clustered by bbox) on its own bone; shake (anticipation), '
                      'ballistic arc, 2 decaying bounces, roll ends on a 180-deg multiple, settle rock. '
                      'Height solved from the rotated vertex set so the lowest point is exactly at the floor on contact.',
                contact_part='dice', settle_from=50)

def spec_feather(co, mat, comp):
    y0, y1 = -0.466, 0.466
    root_y = -0.40
    nb = 5
    edges = list(np.linspace(root_y, y1, nb + 1))
    s = co[:, 1]
    ws = chain_weights(s, edges)
    base = s < root_y + 0.03
    fade = np.clip((s - root_y) / 0.06, 0, 1)
    bones = [('root', (0, y0, 0.008), (0, root_y, 0.008), None)]
    w = {'root': 1 - fade}
    for i in range(nb):
        nm = 'feather.%03d' % (i + 1)
        bones.append((nm, (0, edges[i], 0.008), (0, edges[i + 1], 0.008), 'root' if i == 0 else 'feather.%03d' % i))
        w[nm] = ws[i] * fade
    N = 60
    piv = (0, y0, 0.0)
    kup = [(1, 0), (14, 92), (19, 88), (24, 90), (60, 90)]  # stand up, overshoot, settle
    def root_T(a):
        return about(piv, rot((1, 0, 0), a)) @ trans((0, 0, 0))
    upv = [keyed(kup, f) for f in range(1, N + 1)]
    drv = second_deriv([math.radians(a) for a in upv])
    lag, _ = spring(drv, 2 * math.pi * 1.3, 0.18)
    def pose(f):
        d = {'root': root_T(upv[f - 1])}
        for i in range(nb):
            hy = edges[i]
            g = smooth((f - 14) / 10)
            k = max(0, f - 1 - 2 * i)
            sway = g * (1.2 + 0.7 * i) * math.sin(2 * math.pi * 0.55 * (f - 2 * i) / FPS)
            out = 0.1 * (1 + 0.2 * i) * math.degrees(lag[k])
            d['feather.%03d' % (i + 1)] = about((0, hy, 0.008), rot((0, 0, 1), sway) @ rot((1, 0, 0), out))
        return d
    bk = [a for a, _ in kup]
    def blocking(f):
        d = {'root': root_T(stepped(kup, f))}
        for i in range(nb):
            d['feather.%03d' % (i + 1)] = Matrix()
        return d
    return dict(bones=bones, weights=w, move='feather_sway', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={},
                notes='Feather lies flat in the GLB; root at quill tip raises it upright (overshoot+settle), '
                      '5-bone vane chain lags the raise (spring) then sways gently with 2 f offsets per link.')

def spec_bansuri(co, mat, comp):
    tas = (co[:, 1] < -0.014) & (co[:, 0] > -0.175) & (co[:, 0] < -0.13)
    yA, yB = -0.014, -0.115
    nb = 3
    edges = list(np.linspace(yA, yB, nb + 1))
    s = -co[:, 1]
    ws = chain_weights(s, [-e for e in edges])
    bones = [('root', (0, 0, 0.013), (0.06, 0, 0.013), None)]
    w = {'root': (~tas).astype(float)}
    for i in range(nb):
        nm = 'tassel.%03d' % (i + 1)
        bones.append((nm, (-0.152, edges[i], 0.012), (-0.152, edges[i + 1], 0.012), 'root' if i == 0 else 'tassel.%03d' % i))
        w[nm] = ws[i] * tas
    N = 60
    kz = [(1, 0), (5, 0.0), (16, 0.22), (60, 0.22)]
    kr = [(1, 0), (5, -6), (16, 90), (60, 90)]
    kx = [(1, 0), (16, 0), (26, 0.05), (38, -0.05), (50, 0.04), (60, 0)]
    Z = [keyed(kz, f) for f in range(1, N + 1)]
    Rr = [keyed(kr, f) for f in range(1, N + 1)]
    X = [keyed(kx, f) for f in range(1, N + 1)]
    ctr = (0, 0, 0.013)
    def root_T(x, z, r):
        return trans((x, 0, z)) @ about(ctr, rot((1, 0, 0), r))
    L = 0.1
    d_roll = second_deriv([math.radians(a) for a in Rr])
    d_x = [a / L for a in second_deriv(X)]
    sims = []
    for i in range(nb):
        a, _ = spring(delay(d_roll, i), 2 * math.pi * 1.6, 0.15)
        b, _ = spring(delay(d_x, i), 2 * math.pi * 1.6, 0.15)
        sims.append((a, b))
    def pose(f):
        d = {'root': root_T(X[f - 1], Z[f - 1], Rr[f - 1])}
        for i in range(nb):
            a, b = sims[i]
            sc = 0.6 + 0.3 * i
            d['tassel.%03d' % (i + 1)] = about((-0.152, edges[i], 0.012),
                                               rot((1, 0, 0), sc * math.degrees(a[f - 1])) @
                                               rot((0, 0, 1), -sc * math.degrees(b[f - 1])))
        return d
    bk = sorted(set([a for a, _ in kz] + [a for a, _ in kx]))
    def blocking(f):
        d = {'root': root_T(stepped(kx, f), stepped(kz, f), stepped(kr, f))}
        for i in range(nb):
            d['tassel.%03d' % (i + 1)] = Matrix()
        return d
    return dict(bones=bones, weights=w, move='lift_tassel_sway', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={},
                notes='Flute rigid on root: picked up (anticipation press), rolled 90 deg so the tassel hangs, '
                      'then swayed side to side; 3-bone tassel chain driven by springs on the roll and sway '
                      'accelerations with 1 f delay per link (follow-through).')

def spec_aarti(co, mat, comp):
    bones = [('root', (0, 0, 0), (0, 0, 0.05), None)]
    w = {'root': np.ones(len(co))}
    N = 60
    def phase(f):  # angular progress with ease-in/out (2 full circles between f12 and f54)
        return 2 * 2 * math.pi * smooth((f - 12) / 42)
    kz = [(1, 0), (5, 0.0), (12, 0.32), (60, 0.32)]
    R = 0.10
    def P(f):
        a = phase(f)
        lift = keyed(kz, f)
        return Vector((R * math.sin(a), 0, lift + R * (math.cos(a) - 1) * smooth((f - 10) / 4)))
    pts = [P(f) for f in range(1, N + 1)]
    vel = [(pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]) * FPS / 2 for i in range(N)]
    def pose(f):
        v = vel[max(0, f - 3)]  # tilt follows velocity 2 frames late (overlap)
        tilt_y = max(-8, min(8, -v.x * 25))
        tilt_x = max(-8, min(8, v.z * 25))
        return {'root': trans(pts[f - 1]) @ rot((0, 1, 0), tilt_y) @ rot((1, 0, 0), tilt_x)}
    bk = [1, 5, 12, 22, 33, 43, 54, 60]
    def blocking(f):
        k = max(x for x in bk if x <= f)
        return {'root': trans(P(k))}
    return dict(bones=bones, weights=w, move='aarti_circle', frames=N, block_keys=bk, pose=pose,
                blocking=blocking, info={},
                notes='Plate and everything on it rigid on root (no separable moving parts needed); lifted with '
                      'anticipation dip, 2 clockwise vertical circles with eased angular speed, plate tilt follows '
                      'velocity 2 f late. Diya flames ride along rigidly; flame flicker/trail is FX-team work.')

SPECS = {
    'IPK_Rit_Ghanta_Hand': spec_ghanta_hand,
    'IPK_Rit_Ghanta_Temple': spec_ghanta_temple,
    'IPK_Rit_HangingLamp': spec_hanging_lamp,
    'IPK_Rit_Garland_Hanging': spec_garland,
    'IPK_Hh_Chheenka_ButterPot': spec_chheenka,
    'IPK_Hh_ButterChurn': spec_churn,
    'IPK_Hh_Ulukhal_Musal': spec_musal,
    'IPK_Hh_Winnow_Soop': lambda co, m, c: spec_soop(co, m, c, False),
    'IPK_Hh_Winnow_Soop_Rice': lambda co, m, c: spec_soop(co, m, c, True),
    'IPK_Dice_Pasa_Single': lambda co, m, c: spec_dice(co, m, c, 1),
    'IPK_Dice_Pasa_Set3': lambda co, m, c: spec_dice(co, m, c, 3),
    'IPK_Dice_Pasa_Shakuni': lambda co, m, c: spec_dice(co, m, c, 7),
    'IPK_Rit_PeacockFeather': spec_feather,
    'IPK_Rit_Bansuri_Tassel': spec_bansuri,
    'IPK_Rit_AartiThali': spec_aarti,
}

# ----------------------------------------------------------------------------- staging/render
def eval_coords(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    n = len(me.vertices)
    a = np.zeros(n * 3)
    me.vertices.foreach_get('co', a)
    oe.to_mesh_clear()
    a = a.reshape(n, 3)
    M = np.array(ob.matrix_world)
    return a @ M[:3, :3].T + M[:3, 3]

HANGING = ('IPK_Rit_Ghanta_Temple', 'IPK_Rit_HangingLamp', 'IPK_Hh_Chheenka_ButterPot', 'IPK_Rit_Garland_Hanging')

def stage(ob, N, floor_z=0.0):
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, N
    mn, mx = np.full(3, 1e9), np.full(3, -1e9)
    for f in range(1, N + 1, 3):
        sc.frame_set(f)
        c = eval_coords(ob)
        mn = np.minimum(mn, c.min(0))
        mx = np.maximum(mx, c.max(0))
    ctr = Vector(((mn + mx) / 2).tolist())
    size = float(np.linalg.norm(mx - mn))
    # ground
    bpy.ops.mesh.primitive_plane_add(size=max(6, size * 8), location=(0, 0, floor_z))
    g = bpy.context.active_object
    gm = bpy.data.materials.new('M_ground')
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.42, 0.40, 0.37, 1)
    bsdf.inputs['Roughness'].default_value = 0.85
    g.data.materials.append(gm)
    # camera: 3/4 front view
    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens = 50
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    view = Vector((0.45, -1.0, 0.42)).normalized()
    fov = 2 * math.atan(cam_d.sensor_width / 2 / cam_d.lens)
    dist = (size / 2) / math.tan(fov / 2) * 1.08 + 0.05
    cam.location = ctr + view * dist
    cam.rotation_euler = (-view).to_track_quat('-Z', 'Y').to_euler()
    cam_d.clip_start = 0.01
    sc.camera = cam
    # 3-point light
    def area(name, loc, energy, sz):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy * max(size, 0.3) ** 2
        ld.size = sz * max(size, 0.3)
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.location = ctr + Vector(loc) * max(size, 0.3) * 2.2
        lo.rotation_euler = (ctr - lo.location).to_track_quat('-Z', 'Y').to_euler()
    area('key', (1.0, -1.1, 1.3), 260, 0.8)
    area('fill', (-1.3, -0.8, 0.6), 70, 1.2)
    area('rim', (-0.3, 1.4, 1.2), 200, 0.6)
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.055, 0.06, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    sc.world = w
    r = sc.render
    r.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = int(os.environ.get('PR_SAMPLES', '6'))
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 3
    r.threads_mode = 'FIXED'
    r.threads = 1
    r.resolution_x = r.resolution_y = 400
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    return dict(bbox_min=mn.round(3).tolist(), bbox_max=mx.round(3).tolist())

def render(asset, odir, N):
    sc = bpy.context.scene
    fdir = os.path.join(odir, 'frames')
    os.makedirs(fdir, exist_ok=True)
    step = int(os.environ.get('PR_STEP', '2'))
    frames = list(range(1, N + 1, step))
    t0 = time.time()
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(fdir, 'f_%04d.png' % f)
        try:
            bpy.ops.render.render(write_still=True)
        except Exception as e:
            print('render error, disabling denoise:', e)
            sc.cycles.use_denoising = False
            bpy.ops.render.render(write_still=True)
    rt = time.time() - t0
    # key still: mid-action frame
    mid = frames[len(frames) // 2]
    shutil.copy(os.path.join(fdir, 'f_%04d.png' % mid), os.path.join(odir, asset + '_key.png'))
    lst = os.path.join(fdir, 'list.txt')
    with open(lst, 'w') as fh:
        for f in frames:
            fh.write("file 'f_%04d.png'\nduration %f\n" % (f, step / FPS))
        fh.write("file 'f_%04d.png'\n" % frames[-1])
    mp4 = os.path.join(odir, asset + '_demo.mp4')
    vf = ("drawtext=fontfile=%s:text='%s':x=10:y=h-th-10:fontsize=16:fontcolor=white:"
          "box=1:boxcolor=black@0.55:boxborderw=5" % (FONT, asset))
    subprocess.run(['/usr/bin/ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-vf', vf, '-r', str(FPS // step), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-threads', '1', mp4],
                   check=True)
    shutil.rmtree(fdir, ignore_errors=True)
    return rt, mid

def measure(ob, rig, sp, N):
    sc = bpy.context.scene
    m = {}
    # pivot / root-bone drift for assets whose root should stay planted
    co0 = None
    mins = []
    for f in range(1, N + 1):
        sc.frame_set(f)
        c = eval_coords(ob)
        mins.append(float(c[:, 2].min()))
        if f == 1:
            co0 = c
        if f == N:
            cN = c
    m['min_z_over_clip_m'] = round(min(mins), 4)
    m['ground_penetration_m'] = round(max(0.0, -min(mins)), 4)
    rw = sp['weights']['root']
    tot = sum(sp['weights'].values())
    fixed = (rw / np.where(tot == 0, 1, tot)) > 0.999
    if fixed.any() and sp['move'] not in ('bell_ring', 'winnow_toss', 'lift_tassel_sway', 'aarti_circle', 'feather_sway'):
        drift = 0.0
        for f in range(1, N + 1, 4):
            sc.frame_set(f)
            c = eval_coords(ob)
            drift = max(drift, float(np.abs(c[fixed] - co0[fixed]).max()))
        m['static_root_part_max_drift_m'] = round(drift, 5)
    if sp.get('contact_part') == 'pestle':
        pm = sp['weights']['pestle'] > 0.5
        vals = {}
        for f in sp['info']['impact_frames']:
            sc.frame_set(f)
            c = eval_coords(ob)
            vals[f] = round(float(c[pm, 2].min()), 4)
        m['pestle_bottom_z_at_impacts'] = vals
        m['mortar_floor_rest_z'] = sp['contact_floor']
    if sp.get('contact_part') == 'dice':
        names = [k for k in sp['weights'] if k.startswith('die.')]
        cz = {}
        for f in sp['info']['contact_frames']:
            sc.frame_set(f)
            c = eval_coords(ob)
            cz[f] = round(min(float(c[sp['weights'][n] > 0.5, 2].min()) for n in names), 4)
        m['dice_lowest_z_at_contact_frames'] = cz
        sc.frame_set(sp['settle_from'])
        a = eval_coords(ob)
        sc.frame_set(N)
        b = eval_coords(ob)
        m['dice_slide_after_settle_m'] = round(float(np.linalg.norm(a - b, axis=1).max()), 5)
        m['dice_final_vs_rest_offset_m'] = round(float(np.linalg.norm(b - co0 * 0 - b, axis=1).max()), 5)
    return m

def do_asset(asset, do_render=True):
    t_start = time.time()
    reset()
    ob = import_asset(asset)
    co, mat, comp = mesh_arrays(ob)
    rest_co = co.copy()
    sp = SPECS[asset](co, mat, comp)
    rig = build_rig(asset, ob, sp['bones'])
    assign_weights(ob, sp['weights'])
    N = sp['frames']
    name = 'prop_' + sp['move']
    bake(rig, name + '_blocking', sp['block_keys'], sp['blocking'], interp='CONSTANT')
    act = bake(rig, name, list(range(1, N + 1)), sp['pose'], interp='BEZIER')
    rig.animation_data.action = act
    odir = os.path.join(OUT, asset)
    os.makedirs(odir, exist_ok=True)
    # hanging props are authored with their lowest point at z=0; drop the floor so they read as hung
    framing = stage(ob, N, -0.45 if asset in HANGING else 0.0)
    met = measure(ob, rig, sp, N)
    if 'dice_final_vs_rest_offset_m' in met:
        bpy.context.scene.frame_set(N)
        met['dice_final_vs_rest_offset_m'] = round(float(np.abs(eval_coords(ob) - rest_co).max()), 5)
    bpy.context.scene.frame_set(1)
    blend = os.path.join(odir, asset + '_demo.blend')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    rt, mid = (None, None)
    if do_render:
        rt, mid = render(asset, odir, N)
    rec = dict(asset=asset, source=SRC + asset + '.glb', rig=asset + '_rig',
               bones=[b[0] for b in sp['bones']], actions=[name, name + '_blocking'],
               frames=N, fps=FPS, rendered_on='every %s frames, Cycles %s spp' % (os.environ.get('PR_STEP', '2'), os.environ.get('PR_SAMPLES', '6')), notes=sp['notes'], info=sp['info'],
               metrics=met, framing=framing, key_frame=mid,
               render_s=None if rt is None else round(rt, 1), total_s=round(time.time() - t_start, 1))
    with open(os.path.join(odir, 'metrics.json'), 'w') as fh:
        json.dump(rec, fh, indent=1, default=str)
    print('DONE', asset, json.dumps(rec, default=str))
    return rec

def write_static():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith('.glb'):
            continue
        a = fn[:-4]
        if a in MOVABLE:
            continue
        reason = 'static prop: no moving parts (vessel/furniture/textile/mat); N/A for body animation'
        if any(k in a for k in ('Diya', 'Lit', 'Samai', 'KuthuVilakku', 'DhoopDani', 'IncenseStand', 'HavanKund')):
            reason = 'static prop; flame/smoke is FX-team work, not a rig'
        elif any(k in a for k in ('Cushion', 'Bolster', 'Gaddi', 'Chaupar_Cloth', 'KushaMat')):
            reason = 'static soft furnishing; cloth sim (if ever needed) is FX/CFX work, N/A for rigging'
        elif a.startswith('IPK_Ves_'):
            reason = 'static vessel; carried by characters as a hand prop, no internal moving parts'
        rows.append((a, 'static', 'N/A', reason))
    with open(os.path.join(OUT, 'static_list.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['asset_id', 'class', 'body_anim', 'reason'])
        wr.writerows(rows)
    print('static rows', len(rows))

if __name__ == '__main__':
    args = sys.argv[1:]
    if '--' in args:
        args = args[args.index('--') + 1:]
    do_r = '--no-render' not in args
    args = [a for a in args if not a.startswith('--')]
    write_static()
    if '--static-only' in sys.argv:
        sys.exit(0)
    for a in (args or MOVABLE):
        try:
            do_asset(a, do_r)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print('FAILED', a, e)
