"""Body-animation pass, group props_carts (assignment A12).

Bullock carts (Shakata), yokes (Yuga), loose chariot / temple-cart wheels and the tack rack.
Each asset gets a small mechanical rig (armature: root + one bone per moving part), a procedural
clip authored as blocking key poses -> eased spline -> polish (overlap, spring follow-through,
settle) and baked to per-frame keys, a contact/slide measurement, and a 400x400 Cycles demo.

Run (one asset per process, sequentially):
    python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_carts.py IPK_Veh_Shakata_Open
    python3 -I .../props_carts.py ALL          # every asset of the group, one after another
Optional: --no-render (rig + blend + measurements only), --step N (render every Nth frame, default 3).

Outputs: /mnt/project-files/body-anim/props_carts/<ASSET>/<ASSET>_demo.{mp4,blend}, _key.png, _report.json
"""
import sys, os, math, json, time, subprocess, shutil
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

SRC = '/home/claude/mahabharat/studio/assets/india_pack/props_vehicles/glb/'
OUT = '/mnt/project-files/body-anim/props_carts/'
FPS = 24

ASSETS = {
    'IPK_Veh_Shakata_Hooded': 'cart',
    'IPK_Veh_Shakata_Open': 'cart',
    'IPK_Veh_Yuga_Plain2': 'yoke',
    'IPK_Veh_Yuga_Royal4': 'yoke',
    'IPK_Prop_RathaWheel_Spare': 'coin',
    'IPK_Prop_TempleCartWheel': 'coin',
    'IPK_Prop_RathaWheel_Broken': 'topple',
    'IPK_Prop_TackRack_Harness': 'rack',
}


# ----------------------------------------------------------------------------------------------
# curve helpers: blocking keys -> eased spline
# ----------------------------------------------------------------------------------------------
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def spline(keys, f):
    """keys: [(frame, value)] blocking poses. Eased (slow-in/slow-out) interpolation between them."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * smooth((f - f0) / (f1 - f0))
    return keys[-1][1]


def spring_follow(target, k=0.35, c=0.25):
    """Damped spring that chases a target signal (per-frame list). Returns the lagging signal."""
    x, v, out = target[0], 0.0, []
    for tg in target:
        v += k * (tg - x) - c * v
        x += v
        out.append(x)
    return out


def pendulum(accel, length, damp=0.10, g=9.81):
    """Pendulum angle (rad) driven by horizontal pivot acceleration (m/s^2, per frame list)."""
    dt = 1.0 / FPS
    th, w, out = 0.0, 0.0, []
    for a in accel:
        for _ in range(4):  # substeps
            h = dt / 4
            al = -(g / length) * math.sin(th) - (a / length) * math.cos(th) - damp * 2 * math.sqrt(g / length) * w
            w += al * h
            th += w * h
        out.append(th)
    return out


# ----------------------------------------------------------------------------------------------
# scene helpers
# ----------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_asset(aid):
    bpy.ops.import_scene.gltf(filepath=SRC + aid + '.glb')
    mesh = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SM_')][0]
    for o in list(bpy.data.objects):  # bone-shape icospheres etc.
        if o.type == 'MESH' and o is not mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    arm = mesh.parent if (mesh.parent and mesh.parent.type == 'ARMATURE') else None
    if arm:
        arm.animation_data_clear()
    return mesh, arm


def world_verts(mesh):
    mw = mesh.matrix_world
    return [mw @ v.co for v in mesh.data.vertices]


def loose_parts(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bm.verts.ensure_lookup_table()
    seen, parts = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            x = st.pop()
            comp.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index)
                    st.append(y)
        parts.append(comp)
    bm.free()
    return parts


def vert_materials(mesh):
    vm = {}
    for p in mesh.data.polygons:
        n = mesh.data.materials[p.material_index].name
        for vi in p.vertices:
            vm[vi] = n
    return vm


def new_armature(name, bones):
    """bones: [(name, head, tail, parent)] in world (=armature) space."""
    ad = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        eb = ad.edit_bones.new(n)
        eb.head, eb.tail = Vector(h), Vector(t)
        if p:
            eb.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def add_bones(arm, bones):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    ad = arm.data
    for n, h, t, p in bones:
        eb = ad.edit_bones.new(n)
        eb.head, eb.tail = Vector(h), Vector(t)
        if p:
            eb.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')


def bind(mesh, arm, weights):
    """weights: {bone: {vi: w}}. Mesh is parented to the armature with an Armature modifier."""
    for g in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(g)
    for b, wd in weights.items():
        vg = mesh.vertex_groups.new(name=b)
        byw = {}
        for vi, w in wd.items():
            if w > 1e-4:
                byw.setdefault(round(w, 3), []).append(vi)
        for w, vis in byw.items():
            vg.add(vis, w, 'REPLACE')
    mw = mesh.matrix_world.copy()
    mesh.parent = arm
    mesh.matrix_world = mw
    if not any(m.type == 'ARMATURE' for m in mesh.modifiers):
        md = mesh.modifiers.new('Armature', 'ARMATURE')
        md.object = arm
    else:
        for m in mesh.modifiers:
            if m.type == 'ARMATURE':
                m.object = arm


def set_T(pb, T):
    """Pose bone so that its rest geometry is moved by armature-space transform T (relative to parent)."""
    Bl = pb.bone.matrix_local
    pb.rotation_mode = 'QUATERNION'
    pb.matrix_basis = Bl.inverted() @ T @ Bl


def rot_about(point, axis, ang):
    p = Vector(point)
    return Matrix.Translation(p) @ Matrix.Rotation(ang, 4, Vector(axis)) @ Matrix.Translation(-p)


def bake(arm, action_name, nframes, pose_fn):
    """pose_fn(frame) -> {bone: T}. Keys every frame (the splined + polished result)."""
    arm.animation_data_create()
    act = bpy.data.actions.new(action_name)
    arm.animation_data.action = act
    prev = {}
    for f in range(1, nframes + 1):
        for bn, T in pose_fn(f).items():
            pb = arm.pose.bones[bn]
            set_T(pb, T)
            q = pb.rotation_quaternion.copy()
            if bn in prev and prev[bn].dot(q) < 0:
                q.negate()
                pb.rotation_quaternion = q
            prev[bn] = q.copy()
            pb.keyframe_insert('location', frame=f)
            pb.keyframe_insert('rotation_quaternion', frame=f)
    return act


def make_blocking_action(arm, final_act, block_frames, name):
    """Copy the final clip's values at the blocking key frames into a stepped (CONSTANT) action,
    kept in the .blend as the blocking pass for review."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = 'CONSTANT'
    blk = bpy.data.actions.new(name)
    sc = bpy.context.scene
    vals = {}
    for f in block_frames:
        sc.frame_set(f)
        vals[f] = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy()) for pb in arm.pose.bones}
    arm.animation_data.action = blk
    for f in block_frames:
        for bn, (l, q) in vals[f].items():
            pb = arm.pose.bones[bn]
            pb.location, pb.rotation_quaternion = l, q
            pb.keyframe_insert('location', frame=f)
            pb.keyframe_insert('rotation_quaternion', frame=f)
    blk.use_fake_user = True
    final_act.use_fake_user = True
    arm.animation_data.action = final_act
    prefs.keyframe_new_interpolation_type = old
    return blk


def dangler_clusters(mesh, mats, gap=0.04, min_verts=12):
    """Group loose parts made of the given materials into clusters along X (overlapping X ranges).
    Returns [(vert_indices, xmin, xmax, zmin, zmax, ycen)]."""
    vm = vert_materials(mesh)
    wv = world_verts(mesh)
    parts = [p for p in loose_parts(mesh) if vm.get(p[0]) in mats and len(p) >= 4]
    boxes = []
    for p in parts:
        cs = [wv[i] for i in p]
        boxes.append(([min(c[k] for c in cs) for k in range(3)], [max(c[k] for c in cs) for k in range(3)]))
    par = list(range(len(parts)))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a in range(len(parts)):
        for b in range(a + 1, len(parts)):
            (m0, M0), (m1, M1) = boxes[a], boxes[b]
            if all(m0[k] <= M1[k] + gap and m1[k] <= M0[k] + gap for k in range(3)):
                par[find(a)] = find(b)
    groups = {}
    for a in range(len(parts)):
        groups.setdefault(find(a), []).extend(parts[a])
    clusters = []
    for vis in groups.values():
        xs = [wv[i].x for i in vis]
        clusters.append((min(xs), max(xs), vis))
    clusters.sort(key=lambda c: c[0])
    out = []
    for x0, x1, vis in clusters:
        zs = [wv[i].z for i in vis]
        if len(vis) < min_verts or max(zs) - min(zs) < 0.06:
            continue
        ys = [wv[i].y for i in vis]
        out.append((vis, x0, x1, min(zs), max(zs), sum(ys) / len(ys)))
    return out


# ----------------------------------------------------------------------------------------------
# measurement: wheel contact slide
# ----------------------------------------------------------------------------------------------
def measure_wheel_slide(arm, wheel_bones, radius, nframes):
    """Contact material point of each wheel: where it is at frame f (bottom of wheel) and where the
    same material point is at f+1. Horizontal displacement = slide for that frame."""
    sc = bpy.context.scene
    res = {}
    for bn in wheel_bones:
        tot, mx, dist = 0.0, 0.0, 0.0
        prev_c = None
        for f in range(1, nframes):
            sc.frame_set(f)
            M0 = arm.matrix_world @ arm.pose.bones[bn].matrix
            c0 = M0.translation.copy()
            contact = c0 - Vector((0, 0, radius))
            local = M0.inverted() @ contact
            sc.frame_set(f + 1)
            M1 = arm.matrix_world @ arm.pose.bones[bn].matrix
            p1 = M1 @ local
            d = Vector((p1.x - contact.x, p1.y - contact.y, 0)).length
            tot += d
            mx = max(mx, d)
            dist += Vector((M1.translation.x - c0.x, M1.translation.y - c0.y, 0)).length
        res[bn] = {'travel_m': round(dist, 4), 'slide_total_m': round(tot, 5),
                   'slide_max_per_frame_m': round(mx, 5),
                   'slide_pct_of_travel': round(100 * tot / dist, 3) if dist > 0 else 0}
    return res


def measure_contact_track(mesh, nframes, sample=400):
    """Rigid prop on the ground: per frame, lowest evaluated vertex; slide = horizontal motion of that
    same vertex to the next frame; also report min z (penetration)."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    nv = len(mesh.data.vertices)
    stepv = max(1, nv // 4000)
    tot, mx, minz = 0.0, 0.0, 9.0
    for f in range(1, nframes):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        mw = ev.matrix_world
        vs = ev.data.vertices
        P0 = [(i, mw @ vs[i].co) for i in range(0, nv, stepv)]
        bz = min(p.z for _, p in P0)
        minz = min(minz, bz)
        patch = [(i, p) for i, p in P0 if p.z < bz + 0.004]   # contact patch
        sc.frame_set(f + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        m1 = ev.matrix_world
        if bz < 0.01:  # only while touching: the patch vertex that moved least is the pivot
            d = min(math.hypot((m1 @ ev.data.vertices[i].co).x - p.x, (m1 @ ev.data.vertices[i].co).y - p.y) for i, p in patch)
            tot += d
            mx = max(mx, d)
    return {'contact_slide_total_m': round(tot, 4), 'contact_slide_max_per_frame_m': round(mx, 4),
            'min_z_m': round(minz, 4)}


# ----------------------------------------------------------------------------------------------
# per-type setups. Each returns dict(nframes, action, blocking, bounds_fn, follow, notes, measure)
# ----------------------------------------------------------------------------------------------
def setup_cart(aid, mesh, arm):
    """Existing GLB armature (root, wheel_L, wheel_R, weighted). Added: body (sway about axle) and a
    secondary bone for the canopy / load lagging with a spring."""
    nfr = 60
    wl = arm.data.bones['wheel_L']
    axle_z = (arm.matrix_world @ wl.head_local).z
    wv = world_verts(mesh)
    vm = vert_materials(mesh)
    # wheel radius from vertices weighted to wheel_L
    gi = mesh.vertex_groups['wheel_L'].index
    wvis = [v.index for v in mesh.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
    R = max(math.hypot(wv[i].y, wv[i].z - axle_z) for i in wvis)
    # rebuild weights: root -> body, add 'load' secondary
    sec_mats = {'M_bamboo', 'M_wicker'} if 'Hooded' in aid else {'M_jute', 'M_terracotta', 'M_thatch'}
    old = {g.index: g.name for g in mesh.vertex_groups}
    weights = {'body': {}, 'wheel_L': {}, 'wheel_R': {}, 'load': {}}
    sec = [i for i in range(len(wv)) if vm.get(i) in sec_mats]
    sec_zmin = min(wv[i].z for i in sec)
    sec_zmax = max(wv[i].z for i in sec)
    secset = set(sec)
    for v in mesh.data.vertices:
        for g in v.groups:
            n = old[g.group]
            if n == 'root':
                if v.index in secset:
                    weights['load'][v.index] = g.weight
                else:
                    weights['body'][v.index] = g.weight
            else:
                weights[n][v.index] = g.weight
    ys = [wv[i].y for i in sec]
    sec_y = (min(ys) + max(ys)) / 2
    add_bones(arm, [('body', (0, 0, axle_z), (0, -0.5, axle_z), 'root'),
                    ('load', (0, sec_y, sec_zmin), (0, sec_y, sec_zmax), 'body')])
    bind(mesh, arm, weights)
    hL = arm.matrix_world @ arm.data.bones['wheel_L'].head_local
    hR = arm.matrix_world @ arm.data.bones['wheel_R'].head_local

    # blocking: speed curve (m/s) -- rest, anticipation (cart rocks back as bullocks take the strain),
    # accelerate, cruise
    speed_keys = [(1, 0.0), (10, 0.0), (28, 1.05), (60, 1.15)]
    spd = [spline(speed_keys, f) for f in range(1, nfr + 1)]
    dist = [0.0]
    for f in range(1, nfr):
        dist.append(dist[-1] + 0.5 * (spd[f - 1] + spd[f]) / FPS)
    # body pitch: anticipation (pole presses down), then the yoke lifts the pole off its stand
    # (negative = front up) with overshoot + settle, then gait bob from the bullocks' necks, ~1.7 Hz
    antic = [spline([(1, 0), (5, 0.5), (13, -3.8), (19, -2.9), (24, -3.1)], f) for f in range(1, nfr + 1)]
    gait = [1.1 * math.sin(2 * math.pi * 1.7 * (f - 10) / FPS) * smooth((f - 8) / 14) for f in range(1, nfr + 1)]
    pitch = [math.radians(a + g) for a, g in zip(antic, gait)]
    # body roll: road unevenness, two sines, ramps in with speed
    roll = [math.radians((0.9 * math.sin(2 * math.pi * 0.85 * f / FPS + 0.4) + 0.4 * math.sin(2 * math.pi * 2.3 * f / FPS))
                         * min(1.0, spd[f - 1] / 0.8)) for f in range(1, nfr + 1)]
    # polish: secondary load lags body by spring (follow-through, overshoot, settle)
    lp = spring_follow(pitch, 0.28, 0.22)
    lr = spring_follow(roll, 0.28, 0.22)
    body_c = Vector((0, 0, axle_z))
    sec_piv = Vector((0, sec_y, sec_zmin))

    def pose(f):
        i = f - 1
        d = dist[i]
        ang = d / R
        T = {'root': Matrix.Translation((0, -d, 0))}
        T['wheel_L'] = rot_about(hL, (1, 0, 0), ang)
        T['wheel_R'] = rot_about(hR, (1, 0, 0), ang)
        T['body'] = rot_about(body_c, (1, 0, 0), pitch[i]) @ rot_about(body_c, (0, 1, 0), roll[i])
        T['load'] = rot_about(sec_piv, (1, 0, 0), 1.6 * (lp[i] - pitch[i])) @ rot_about(sec_piv, (0, 1, 0), 1.6 * (lr[i] - roll[i]))
        return T

    act = bake(arm, 'cart_pull', nfr, pose)
    blk = make_blocking_action(arm, act, [1, 5, 10, 13, 19, 28, 44, 60], 'cart_pull_blocking')
    meas = measure_wheel_slide(arm, ['wheel_L', 'wheel_R'], R, nfr)
    meas['wheel_radius_m'] = round(R, 4)
    return dict(nframes=nfr, actions=[act.name, blk.name], follow=lambda f: Vector((0, -dist[f - 1], 0)),
                measure=meas, rig='GLB armature reused (root, wheel_L, wheel_R, skinned) + added body (sway about axle) '
                                  '+ load (%s, spring lag)' % '/'.join(sorted(sec_mats)),
                ground_checker=True, cam_dir=Vector((1.0, -0.55, 0.42)))


def setup_yoke(aid, mesh, _arm):
    nfr = 60
    wv = world_verts(mesh)
    xs = [v.x for v in wv]
    span = max(xs) - min(xs)
    zc = sum(v.z for v in wv) / len(wv)
    mats = {'M_leather', 'M_rope'} | ({'M_bronze'} if 'Royal' in aid else set())
    cl = dangler_clusters(mesh, mats)
    bones = [('root', (0, 0, 0), (0, 0, 0.3), None), ('yoke', (0, 0.15, zc), (0, -0.35, zc), 'root')]
    weights = {'root': {}, 'yoke': {i: 1.0 for i in range(len(wv))}}
    dang = []
    for k, (vis, x0, x1, z0, z1, yc) in enumerate(cl):
        bn = 'strap.%03d' % (k + 1)
        piv = Vector(((x0 + x1) / 2, yc, z1))
        L = max(0.05, z1 - z0)
        bones.append((bn, tuple(piv), tuple(piv + Vector((0, 0, 0.08))), 'yoke'))
        weights[bn] = {}
        for i in vis:
            w = min(1.0, max(0.0, (z1 - wv[i].z) / L)) ** 0.8
            weights[bn][i] = w
            weights['yoke'][i] = 1.0 - w
        dang.append((bn, piv, L))
    arm = new_armature('RIG_' + aid, bones)
    bind(mesh, arm, weights)
    n_necks = 2 if span < 2.0 else 4
    neck_x = [(-span / 2 + span * (k + 0.5) / n_necks) * 0.85 for k in range(n_necks)]
    phases = [0.0, 0.55, 0.2, 0.75][:n_necks]
    spd_keys = [(1, 0.0), (18, 0.9), (60, 0.95)]
    spd = [spline(spd_keys, f) for f in range(1, nfr + 1)]
    dist = [0.0]
    for f in range(1, nfr):
        dist.append(dist[-1] + 0.5 * (spd[f - 1] + spd[f]) / FPS)
    lift = 0.06
    zb, rl, pt, yw = [], [], [], []
    for f in range(1, nfr + 1):
        ramp = smooth((f - 1) / 12)
        h = [0.035 * ramp * math.sin(2 * math.pi * (1.8 * f / FPS + ph)) for ph in phases]  # neck bob per animal
        mx = sum(neck_x) / n_necks
        mh = sum(h) / n_necks
        slope = sum((x - mx) * (y - mh) for x, y in zip(neck_x, h)) / sum((x - mx) ** 2 for x in neck_x)
        zb.append(lift + mh)
        rl.append(0.5 * math.atan(slope))
        pt.append(math.radians(1.2 * ramp * math.sin(2 * math.pi * 1.8 * f / FPS + 1.3)))  # nod with the gait
        yw.append(math.radians(1.0 * ramp * math.sin(2 * math.pi * 0.9 * f / FPS)))     # alternate shoulder push
    yc_ = Vector((0, 0, zc))
    # dangler pendulums driven by the pivot acceleration (fore-aft and side), polish: per-strap offset
    def piv_world(i, piv):
        T = Matrix.Translation((0, -dist[i], zb[i])) @ rot_about(yc_, (0, 0, 1), yw[i]) @ rot_about(yc_, (0, 1, 0), rl[i]) @ rot_about(yc_, (1, 0, 0), pt[i])
        return T @ piv
    swing = {}
    for bn, piv, L in dang:
        P = [piv_world(i, piv) for i in range(nfr)]
        ay = [0.0] + [(P[i + 1].y - 2 * P[i].y + P[i - 1].y) * FPS * FPS for i in range(1, nfr - 1)] + [0.0]
        ax = [0.0] + [(P[i + 1].x - 2 * P[i].x + P[i - 1].x) * FPS * FPS for i in range(1, nfr - 1)] + [0.0]
        swing[bn] = (pendulum(ay, L * 1.5, damp=0.18), pendulum(ax, L * 1.5, damp=0.18))

    def pose(f):
        i = f - 1
        T = {'root': Matrix.Translation((0, -dist[i], 0))}
        T['yoke'] = Matrix.Translation((0, 0, zb[i])) @ rot_about(yc_, (0, 0, 1), yw[i]) @ rot_about(yc_, (0, 1, 0), rl[i]) @ rot_about(yc_, (1, 0, 0), pt[i])
        for bn, piv, L in dang:
            sy, sx = swing[bn]
            # pendulum angle is in world; subtract parent tilt so the strap stays gravity-down
            T[bn] = rot_about(piv, (1, 0, 0), -sy[i] - pt[i]) @ rot_about(piv, (0, 1, 0), sx[i] - rl[i])
        return T

    act = bake(arm, 'yoke_bob', nfr, pose)
    blk = make_blocking_action(arm, act, [1, 10, 24, 40, 60], 'yoke_bob_blocking')
    meas = {'neck_contacts': n_necks, 'bob_amplitude_m': 0.035, 'max_roll_deg': round(math.degrees(max(abs(r) for r in rl)), 2),
            'max_strap_swing_deg': round(max([math.degrees(max(abs(a) for a in s[0] + s[1])) for s in swing.values()] or [0]), 2),
            'ground_contact': 'none (carried on animals; lifted %.2f m)' % lift}
    return dict(nframes=nfr, actions=[act.name, blk.name], follow=lambda f: Vector((0, -dist[f - 1], 0)), measure=meas,
                rig='new armature: root + yoke (rigid body) + %d strap/bell bones (%s, depth-weighted, pendulum)' % (len(dang), '/'.join(sorted(mats))),
                ground_checker=True, cam_dir=Vector((0.7, -1.0, 0.55)))


def setup_coin(aid, mesh, _arm):
    """Wheel standing on edge (axis = Y). Rolls along +X slowing down, leans, precesses like a coin
    (Euler's disk) and settles on rim + hub. Integrated by pivoting about the current contact vertex
    each frame (no-slip by construction), then dropped so the lowest vertex touches z=0."""
    nfr = 72
    wv = world_verts(mesh)
    zs = [v.z for v in wv]
    c_rest = Vector((0, 0, (min(zs) + max(zs)) / 2))
    R = (max(zs) - min(zs)) / 2
    loc = [v - c_rest for v in wv]
    step = 1
    hull = [loc[i] for i in range(0, len(loc), step)]
    rim = [p for p in hull if math.hypot(p.x, p.z) > 0.85 * R]
    # rest lean: largest lean at which the rim (not the hub) is still the lowest point
    def lowest(Rm, pts):
        return min((Rm @ p).z for p in pts)
    lean_rest = math.radians(60)
    for d in range(600, 900):
        a = math.radians(d / 10)
        Rm = Matrix.Rotation(a, 3, 'X')
        if lowest(Rm, hull) < lowest(Rm, rim) - 0.002:
            break
        lean_rest = a
    arm = new_armature('RIG_' + aid, [('root', (0, 0, 0), (0, 0, 0.3), None),
                                      ('wheel', tuple(c_rest), tuple(c_rest + Vector((0, 0.4, 0))), 'root')])
    bind(mesh, arm, {'wheel': {i: 1.0 for i in range(len(wv))}})
    # blocking keys --------------------------------------------------------------------------
    roll_speed = [(1, 2.2), (30, 0.9), (44, 0.15), (54, 0.0)]                 # m/s forward roll, decaying
    lean_keys = [(1, 0.0), (22, math.radians(4)), (40, math.radians(30)), (54, lean_rest * 0.9),
                 (60, lean_rest), (72, lean_rest)]
    prec_rate = [(1, 0.0), (32, 0.0), (44, 5.0), (56, 11.0), (62, 4.0), (68, 0.0)]  # yaw rad/s (Euler disk speeds up then stops)
    # polish: settle wobble on lean (bounce off the rim, decaying)
    def lean_at(f):
        b = spline(lean_keys, f)
        if f > 58:
            t = (f - 58) / FPS
            b -= math.radians(3.5) * math.exp(-7 * t) * abs(math.sin(2 * math.pi * 3.2 * t))
        return b
    c = Vector((-1.9, 0, R)) if R < 1 else Vector((-2.3, 0, R))
    yaw, spin = 0.0, 0.0
    Rm = Matrix.Identity(3)
    contact = None
    frames = []
    for f in range(1, nfr + 1):
        if f > 1:
            v = 0.5 * (spline(roll_speed, f - 1) + spline(roll_speed, f))
            dyaw = 0.5 * (spline(prec_rate, f - 1) + spline(prec_rate, f)) / FPS
            ln = lean_at(f)
            spin += v / FPS / R - dyaw * math.sin(ln)   # rolling + rim travel of the precessing disk
            yaw += dyaw
        else:
            ln = lean_at(1)
        Rn = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(ln, 3, 'X') @ Matrix.Rotation(spin, 3, 'Y'))
        if contact is not None:
            pw = c + Rm @ hull[contact]
            c = pw - Rn @ hull[contact]
        zs2 = [(Rn @ p).z for p in hull]
        k = min(range(len(hull)), key=lambda j: zs2[j])
        c = Vector((c.x, c.y, -zs2[k]))
        Rm, contact = Rn, k
        frames.append((c.copy(), Rm.copy()))

    def pose(f):
        cc, Rr = frames[f - 1]
        return {'root': Matrix.Identity(4),
                'wheel': Matrix.Translation(cc) @ Rr.to_4x4() @ Matrix.Translation(-c_rest)}

    act = bake(arm, 'wheel_roll_settle', nfr, pose)
    blk = make_blocking_action(arm, act, [1, 22, 30, 40, 44, 54, 60, 72], 'wheel_roll_settle_blocking')
    path = frames[-1][0] - frames[0][0]
    meas = measure_contact_track(mesh, nfr)
    meas.update({'radius_m': round(R, 3), 'rest_lean_deg': round(math.degrees(lean_rest), 1),
                 'roll_distance_m': round(math.hypot(path.x, path.y), 3),
                 'rotation_rule': 'spin += v*dt/R (+ precession rim travel); pivot about contact vertex each frame'})
    cen = [fr[0] for fr in frames]
    return dict(nframes=nfr, actions=[act.name, blk.name], follow=None, measure=meas,
                rig='new armature: root + wheel (whole GLB = one rigid part; hub/spokes/rim are separate loose parts '
                    'but all rotate together)', ground_checker=True, cam_dir=Vector((0.25, -1.0, 0.45)),
                path=cen)


def setup_topple(aid, mesh, _arm):
    """Broken wheel: starts standing on its rim, teeters (anticipation), topples about the tangent
    hinge, slams flat (ease-in impact) and bounces 3x with decay. Loose broken spoke stays on the ground."""
    nfr = 60
    wv = world_verts(mesh)
    vm = vert_materials(mesh)
    frag = [i for i in range(len(wv)) if vm.get(i) == 'M_teak']
    rest = [i for i in range(len(wv)) if vm.get(i) != 'M_teak']
    ymin = min(wv[i].y for i in rest)
    hinge = Vector((0, ymin, 0))
    hub = Vector((0, 0, 0.2))
    arm = new_armature('RIG_' + aid, [('root', (0, 0, 0), (0, 0, 0.3), None),
                                      ('wheel', tuple(hub), (0, 0, 0.6), 'root'),
                                      ('fragment', tuple(wv[frag[0]]), tuple(wv[frag[0]] + Vector((0, 0, 0.2)))
                                       , 'root')])
    bind(mesh, arm, {'wheel': {i: 1.0 for i in rest}, 'fragment': {i: 1.0 for i in frag}})
    # blocking angles (deg, 90 = standing on the rim, 0 = flat)
    teeter = [(1, 89.0), (7, 86.0), (13, 89.5), (18, 87.0)]
    # gravity fall: theta from 87 -> 0 with t^2 ease-in (accelerating to impact)
    fall0, fall1 = 18, 31
    bounces = [(31, 0.0), (35, 9.0), (39, 0.0), (42, 3.5), (45, 0.0), (47, 1.2), (49, 0.0)]
    def ang(f):
        if f <= fall0:
            return math.radians(spline(teeter, f))
        if f <= fall1:
            t = (f - fall0) / (fall1 - fall0)
            return math.radians(87.0 * (1 - t * t))
        # bounces: ballistic arcs (sin hump) between impacts
        for (f0, a0), (f1, a1) in zip(bounces, bounces[1:]):
            if f0 <= f <= f1 and a0 == 0 and a1 > 0:
                pass
        for k in range(0, len(bounces) - 2, 2):
            f0, f2, amp = bounces[k][0], bounces[k + 2][0], bounces[k + 1][1]
            if f0 <= f <= f2:
                return math.radians(amp * math.sin(math.pi * (f - f0) / (f2 - f0)))
        return 0.0
    # polish: tiny side rock on the bounces (offset 1 frame) so it doesn't read as one hinge only
    def side(f):
        if f < 32:
            return 0.0
        t = (f - 32) / FPS
        return math.radians(2.0 * math.exp(-5 * t) * math.sin(2 * math.pi * 2.6 * t))
    xmax = max(wv[i].x for i in rest)

    def pose(f):
        a = ang(f)
        s = side(f)
        hp = Vector((xmax, 0, 0)) if s > 0 else Vector((-xmax, 0, 0))
        return {'root': Matrix.Identity(4), 'fragment': Matrix.Identity(4),
                'wheel': rot_about(hinge, (1, 0, 0), a) @ rot_about(hp, (0, 1, 0), s)}

    act = bake(arm, 'wheel_topple', nfr, pose)
    blk = make_blocking_action(arm, act, [1, 7, 13, 18, 31, 35, 39, 42, 45, 49, 60], 'wheel_topple_blocking')
    meas = measure_contact_track(mesh, nfr)
    meas.update({'impact_frame': fall1, 'bounce_heights_deg': [9.0, 3.5, 1.2], 'hinge': 'rim tangent at y=%.2f' % ymin})
    return dict(nframes=nfr, actions=[act.name, blk.name], follow=None, measure=meas,
                rig='new armature: root + wheel (rigid; broken wheel body) + fragment (loose broken spoke, static)',
                ground_checker=False, cam_dir=Vector((1.0, -0.8, 0.6)))


def setup_rack(aid, mesh, _arm):
    """Hanging harness pieces (silk, fringe, leather, gold trappings, iron chain, rope coil) are
    separate loose parts: clustered along X into strap bones pivoting at their top, depth-weighted.
    A gust hits from the front; straps swing as damped pendulums with a travelling 1-3 frame offset."""
    nfr = 60
    wv = world_verts(mesh)
    mats = {'M_silk_red', 'M_fringe_gold', 'M_leather', 'M_gold', 'M_iron', 'M_rope', 'M_ruby'}
    cl = [c for c in dangler_clusters(mesh, mats, gap=0.02) if c[4] < 1.75]
    bones = [('root', (0, 0, 0), (0, 0, 0.4), None)]
    weights = {'root': {i: 1.0 for i in range(len(wv))}}
    dang = []
    for k, (vis, x0, x1, z0, z1, yc) in enumerate(cl):
        bn = 'strap.%03d' % (k + 1)
        piv = Vector(((x0 + x1) / 2, yc, z1))
        L = max(0.08, z1 - z0)
        bones.append((bn, tuple(piv), tuple(piv + Vector((0, 0, 0.1))), 'root'))
        weights[bn] = {}
        for i in vis:
            w = min(1.0, max(0.0, (z1 - wv[i].z) / L)) ** 0.7
            weights[bn][i] = w
            weights['root'][i] = 1.0 - w
        dang.append((bn, piv, L, (x0 + x1) / 2))
    arm = new_armature('RIG_' + aid, bones)
    bind(mesh, arm, weights)
    # gust: equivalent pivot acceleration (m/s^2), block keys then spline; travels along X (overlap)
    gust_keys = [(1, 0.0), (6, 0.0), (10, -3.2), (16, 1.0), (22, 0.0), (60, 0.0)]
    swings = {}
    for bn, piv, L, xc in dang:
        off = 1.5 * (xc + 1.0)  # 0..3 frames, left to right
        acc = [spline(gust_keys, f - off) for f in range(1, nfr + 1)]
        side = [0.35 * a for a in acc]
        swings[bn] = (pendulum(acc, L * 1.3, damp=0.08), pendulum(side, L * 1.3, damp=0.08))
    jolt = [math.radians(spline([(1, 0), (8, 0), (11, 0.6), (15, -0.25), (20, 0.08), (26, 0)], f)) for f in range(1, nfr + 1)]

    def pose(f):
        i = f - 1
        T = {'root': rot_about((0, 0, 0), (1, 0, 0), jolt[i])}
        for bn, piv, L, xc in dang:
            sy, sx = swings[bn]
            T[bn] = rot_about(piv, (1, 0, 0), -sy[i] - jolt[i]) @ rot_about(piv, (0, 1, 0), sx[i])
        return T

    act = bake(arm, 'rack_sway', nfr, pose)
    blk = make_blocking_action(arm, act, [1, 6, 10, 16, 22, 40, 60], 'rack_sway_blocking')
    meas = {'strap_bones': len(dang),
            'max_swing_deg': round(max([math.degrees(max(abs(a) for a in s[0])) for s in swings.values()] or [0]), 2),
            'swing_at_end_deg': round(max([math.degrees(abs(s[0][-1])) for s in swings.values()] or [0]), 2),
            'rack_base_contact': 'static feet (base jolt pivots at z=0, max %.2f deg)' % 0.6}
    return dict(nframes=nfr, actions=[act.name, blk.name], follow=None, measure=meas,
                rig='new armature: root (rack, slight jolt) + %d strap bones over hanging loose parts (%s)' % (len(dang), '/'.join(sorted(mats))),
                ground_checker=False, cam_dir=Vector((0.35, -1.0, 0.3)))


# ----------------------------------------------------------------------------------------------
# stage: lights, ground, camera, render
# ----------------------------------------------------------------------------------------------
def anim_bounds(mesh, nframes):
    sc = bpy.context.scene
    mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for f in range(1, nframes + 1, 6):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        for c in ev.bound_box:
            w = ev.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def stage(aid, mesh, info):
    sc = bpy.context.scene
    nfr = info['nframes']
    sc.frame_start, sc.frame_end = 1, nfr
    sc.render.fps = FPS
    # ground
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'Ground'
    gm = bpy.data.materials.new('M_ground')
    gm.use_nodes = True
    nt = gm.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = 0.85
    if info.get('ground_checker'):
        ch = nt.nodes.new('ShaderNodeTexChecker')
        ch.inputs['Scale'].default_value = 40.0
        ch.inputs['Color1'].default_value = (0.34, 0.32, 0.30, 1)
        ch.inputs['Color2'].default_value = (0.27, 0.255, 0.24, 1)
        nt.links.new(ch.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (0.32, 0.30, 0.28, 1)
    g.data.materials.append(gm)
    # world
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.20, 0.22, 0.25, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    # bounds / camera
    mn, mx = anim_bounds(mesh, nfr)
    follow = info.get('follow')
    if follow:  # framing relative to the moving root: bounds at frame 1
        sc.frame_set(1)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        ws = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
        mn = Vector([min(v[i] for v in ws) for i in range(3)])
        mx = Vector([max(v[i] for v in ws) for i in range(3)])
    ctr = (mn + mx) / 2
    size = (mx - mn).length
    cam_d = info['cam_dir'].normalized()
    cd = bpy.data.cameras.new('Cam')
    cd.lens = 50
    cam = bpy.data.objects.new('Cam', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    dist = size * 1.05 / (2 * math.tan(cd.angle / 2)) + size * 0.15
    rig = bpy.data.objects.new('CamRig', None)
    sc.collection.objects.link(rig)
    rig.location = ctr
    cam.parent = rig
    cam.location = cam_d * dist
    cam.rotation_euler = (-cam_d).to_track_quat('-Z', 'Y').to_euler()
    if follow:  # tracking camera (dolly) follows the root path, slightly lagging for a natural feel
        for f in range(1, nfr + 1):
            rig.location = ctr + follow(max(1, f - 2))
            rig.keyframe_insert('location', frame=f)
    # 3-point light
    def light(name, typ, energy, loc, size=2.0, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, typ)
        ld.energy = energy
        ld.color = color
        if typ == 'AREA':
            ld.size = size
        o = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(o)
        o.parent = rig
        o.location = loc
        o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    s = max(size, 1.5)
    light('Key', 'AREA', 45 * s * s, (s * 0.9, -s * 1.1, s * 1.2), size=s, color=(1.0, 0.95, 0.88))
    light('Fill', 'AREA', 14 * s * s, (-s * 1.3, -s * 0.6, s * 0.5), size=s * 1.5, color=(0.85, 0.9, 1.0))
    light('Rim', 'AREA', 35 * s * s, (-s * 0.4, s * 1.4, s * 1.1), size=s * 0.8)
    # render settings
    r = sc.render
    r.engine = 'CYCLES'
    sc.cycles.samples = 8
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 3
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.device = 'CPU'
    r.threads_mode = 'FIXED'
    r.threads = 1
    r.resolution_x = r.resolution_y = 400
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    return cam


def render(aid, info, step):
    sc = bpy.context.scene
    od = OUT + aid + '/'
    fd = od + 'frames/'
    shutil.rmtree(fd, ignore_errors=True)
    os.makedirs(fd, exist_ok=True)
    nfr = info['nframes']
    t0 = time.time()
    frames = list(range(1, nfr + 1, step))
    for k, f in enumerate(frames):
        sc.frame_set(f)
        sc.render.filepath = fd + 'f_%04d.png' % (k + 1)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError:
            sc.cycles.use_denoising = False
            bpy.ops.render.render(write_still=True)
    rt = time.time() - t0
    mid = frames[len(frames) // 2]
    shutil.copy(fd + 'f_%04d.png' % (len(frames) // 2 + 1), od + aid + '_key.png')
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    vf = ("drawtext=fontfile=%s:text='%s':x=10:y=h-30:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=5"
          % (font, aid))
    cmd = ['/usr/bin/ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS // step), '-i', fd + 'f_%04d.png',
           '-vf', vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', od + aid + '_demo.mp4']
    subprocess.run(cmd, check=True)
    shutil.rmtree(fd, ignore_errors=True)
    return rt, mid, len(frames)


def run(aid, do_render=True, step=3):
    t0 = time.time()
    reset()
    kind = ASSETS[aid]
    mesh, arm = import_asset(aid)
    info = {'cart': setup_cart, 'yoke': setup_yoke, 'coin': setup_coin, 'topple': setup_topple,
            'rack': setup_rack}[kind](aid, mesh, arm)
    stage(aid, mesh, info)
    od = OUT + aid + '/'
    os.makedirs(od, exist_ok=True)
    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=od + aid + '_demo.blend', compress=True)
    rep = {'asset': aid, 'source': SRC + aid + '.glb', 'type': kind, 'rig': info['rig'], 'actions': info['actions'],
           'frames': info['nframes'], 'fps': FPS, 'measure': info['measure'], 'setup_s': round(time.time() - t0, 1)}
    if do_render:
        rt, mid, n = render(aid, info, step)
        rep.update({'render_s': round(rt, 1), 'rendered_frames': n, 'playback_fps': FPS // step, 'key_frame': mid})
    for k in ('mp4', 'blend'):
        p = od + aid + '_demo.' + k
        rep[k] = p if os.path.exists(p) else None
    with open(od + aid + '_report.json', 'w') as fh:
        json.dump(rep, fh, indent=1)
    print('REPORT', json.dumps(rep))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    do_render = '--no-render' not in args
    step = 3
    if '--step' in args:
        step = int(args[args.index('--step') + 1])
    names = [a for a in args if a in ASSETS or a == 'ALL']
    if 'ALL' in names:
        names = list(ASSETS)
    for n in names:
        run(n, do_render, step)
