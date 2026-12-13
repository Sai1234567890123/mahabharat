"""A11 / props_rathas -- body-animation pass for the 7 Ratha (chariot) GLBs.

Studio process applied per chariot:
  1. Rig layers: the GLB's mesh is split into loose parts (bmesh island walk, same result as
     mesh.separate(type='LOOSE') without creating thousands of objects). Wheels are auto-detected
     geometrically (disc-shaped parts touching the ground, largest radius in the wheel plane,
     mirrored across X=0), then every part inside each wheel's cylinder (spokes, nave, felloe,
     tyre) is rigidly weighted to wheel.L / wheel.R. A dhvaja flag (tall-mounted thin sheet) is
     detected and weighted to a 4-bone chain flag.001..004 with a linear blend. Everything else is
     weighted to `body` (pivot on the axle) under `root` (ground). The GLB's own skin groups are
     only used afterwards as an independent check of the detection (overlap % is reported).
     If no wheel pair is found the whole mesh rides `body` (whole-body glide) and it is reported.
  2. Blocking -> spline -> polish: root travel is blocked as stepped key poses
     (action vehicle_roll_forward_blocking, kept with a fake user), splined with eased
     AUTO_CLAMPED Bezier handles (slow-in/slow-out start and stop), then polished: wheel spin is
     derived from the splined travel (theta = distance / radius) and baked per frame, body gets
     anticipation (tiny nose dip before the pull), inertial pitch-back while accelerating, a
     forward pitch on the stop with damped overshoot settle, and a speed-scaled road bob.
  3. Weight and contact: wheel slide is measured from the evaluated rig: the material point of the
     rim at the contact patch is tracked over half a frame; its horizontal speed is the slide
     speed, integrated over the clip as total slide. Lowest-rim height error is reported too.
  4. Secondary: flag chain waves with offset-phase sine (1.5 frame lag per bone), amplitude driven
     by speed, with follow-through and exponential decay after the stop.
  5. Demo: 400x400 three-quarter view, 3-point light, neutral ground, Cycles threads=1,
     rendered on threes and played at 8 fps, asset id burned in with ffmpeg drawtext.

Run (one asset or all):
  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_rathas.py [--only Arjuna] [--detect-only] [--no-render]
Outputs: /mnt/project-files/body-anim/props_rathas/<ASSET>/
"""
import bpy, bmesh, math, os, sys, json, time, subprocess, glob
from mathutils import Vector, Matrix

SRC_DIR = '/home/claude/mahabharat/studio/assets/india_pack/props_vehicles/glb'
OUT_ROOT = '/mnt/project-files/body-anim/props_rathas'
FPS = 24
F_START, F_END = 1, 72          # 3 s clip
STEP = 3                        # render on threes -> 8 fps playback (CPU shared by ~20 agents)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


# ----------------------------------------------------------------------------- scene utils
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0   # no .blend1 backups


def import_asset(path):
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SM_')]
    if not meshes:
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        meshes.sort(key=lambda o: -len(o.data.vertices))
    me = meshes[0]
    # keep the GLB's skin groups for validation, then strip its armature
    old_groups = {}
    gi = {g.index: g.name for g in me.vertex_groups}
    for v in me.data.vertices:
        best = None
        for g in v.groups:
            if g.weight > 0.5:
                best = gi[g.group]
        if best:
            old_groups.setdefault(best, set()).add(v.index)
    mw = me.matrix_world.copy()
    me.parent = None
    me.matrix_world = mw
    for m in list(me.modifiers):
        me.modifiers.remove(m)
    bpy.context.view_layer.objects.active = me
    for o in list(bpy.data.objects):
        if o is not me:
            bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    # bake object transform into the mesh so vertex coords are world coords
    me.data.transform(me.matrix_world)
    me.matrix_world = Matrix.Identity(4)
    me.vertex_groups.clear()
    return me, old_groups


def loose_parts(me):
    bm = bmesh.new()
    bm.from_mesh(me.data)
    bm.verts.ensure_lookup_table()
    seen = bytearray(len(bm.verts))
    parts = []
    for v in bm.verts:
        if seen[v.index]:
            continue
        stack = [v]; seen[v.index] = 1; idx = []
        while stack:
            x = stack.pop(); idx.append(x.index)
            for e in x.link_edges:
                o = e.other_vert(x)
                if not seen[o.index]:
                    seen[o.index] = 1; stack.append(o)
        cos = [bm.verts[i].co for i in idx]
        mn = Vector((min(c.x for c in cos), min(c.y for c in cos), min(c.z for c in cos)))
        mx = Vector((max(c.x for c in cos), max(c.y for c in cos), max(c.z for c in cos)))
        parts.append({'idx': idx, 'mn': mn, 'mx': mx, 'dim': mx - mn, 'c': (mn + mx) / 2})
    coords = [v.co.copy() for v in bm.verts]
    bm.free()
    return parts, coords


# ----------------------------------------------------------------------------- detection
def detect_wheels(parts, coords):
    z0 = min(p['mn'].z for p in parts)
    discs = []
    for i, p in enumerate(parts):
        d = p['dim']
        r_plane = max(d.y, d.z)
        if r_plane < 0.5 or abs(p['c'].x) < 0.3:
            continue
        if d.x > 0.3 * r_plane:                       # thin across the axle
            continue
        if abs(d.y - d.z) > 0.12 * r_plane:          # round in the wheel plane
            continue
        if p['mn'].z > z0 + 0.06 * d.z:              # touches the ground
            continue
        discs.append(i)
    wheels = {}
    for side, sgn in (('L', 1), ('R', -1)):
        cand = [i for i in discs if parts[i]['c'].x * sgn > 0]
        if not cand:
            continue
        big = max(cand, key=lambda i: max(parts[i]['dim'].y, parts[i]['dim'].z))
        P = parts[big]
        R = max(P['dim'].y, P['dim'].z) / 2
        yc, zc = P['c'].y, P['c'].z
        ring = [i for i in cand
                if abs(max(parts[i]['dim'].y, parts[i]['dim'].z) / 2 - R) < 0.08 * R
                and abs(parts[i]['c'].y - yc) < 0.05 * R and abs(parts[i]['c'].z - zc) < 0.05 * R]
        xmin = min(parts[i]['mn'].x for i in ring); xmax = max(parts[i]['mx'].x for i in ring)
        wheels[side] = {'R': R, 'yc': yc, 'zc': zc, 'xmin': xmin, 'xmax': xmax, 'ring': ring}
    ok = ('L' in wheels and 'R' in wheels)
    if ok:
        L, Rw = wheels['L'], wheels['R']
        xl = (L['xmin'] + L['xmax']) / 2; xr = (Rw['xmin'] + Rw['xmax']) / 2
        sym = abs(xl + xr) < 0.1 and abs(L['yc'] - Rw['yc']) < 0.05 and abs(L['R'] - Rw['R']) < 0.05 * L['R']
        if not sym:
            ok = False
    if not ok:
        return None
    # every part fully inside the wheel's cylinder belongs to that wheel (spokes, nave, tyre)
    assign = {'L': set(), 'R': set()}
    for side, w in wheels.items():
        width = w['xmax'] - w['xmin']
        for i, p in enumerate(parts):
            inner = p['mn'].x >= w['xmin'] - 0.02 and p['mx'].x <= w['xmax'] + 0.02
            # naves protrude outward/inward a little: allow if close to the hub
            near_hub_x = p['mn'].x >= w['xmin'] - max(0.35, 2 * width) and p['mx'].x <= w['xmax'] + max(0.35, 2 * width)
            if not (inner or near_hub_x):
                continue
            rmax = 0.0
            for vi in p['idx'][::max(1, len(p['idx']) // 64)]:
                c = coords[vi]
                rmax = max(rmax, math.hypot(c.y - w['yc'], c.z - w['zc']))
            lim = w['R'] * 1.03 if inner else w['R'] * 0.35
            if rmax <= lim:
                assign[side].add(i)
    for side in ('L', 'R'):
        wheels[side]['parts'] = sorted(assign[side])
    return wheels


def detect_flag(parts, coords, wheel_parts):
    zmax = max(p['mx'].z for p in parts)
    best = None
    for i, p in enumerate(parts):
        if i in wheel_parts:
            continue
        d = p['dim']
        if p['mn'].z < 0.6 * zmax:
            continue
        thin = min(d.x, d.y); span = max(d.x, d.y)
        if thin > 0.18 or thin > 0.2 * span or span < 0.6 or d.z < 0.25:   # rippled cloth sheet
            continue
        area = span * d.z
        if best is None or area > best[1]:
            best = (i, area)
    if best is None:
        return None
    F = parts[best[0]]
    axis = 1 if F['dim'].y >= F['dim'].x else 0          # flag length axis
    mn, mx = F['mn'], F['mx']
    flag_parts = [best[0]]
    for i, p in enumerate(parts):          # fringe / tassels hugging the sheet
        if i == best[0] or i in wheel_parts:
            continue
        # emblem / fringe parts may stand off the cloth sideways (x margin 0.25 m); the dhvaja pole
        # itself rises above the sheet and is excluded by the z test
        if (p['mn'].x >= mn.x - 0.25 and p['mx'].x <= mx.x + 0.25 and p['mn'].y >= mn.y - 0.06
                and p['mx'].y <= mx.y + 0.06 and p['mn'].z >= mn.z - 0.25 and p['mx'].z <= mx.z + 0.06):
            flag_parts.append(i)
    # attachment is the end nearest the vertical axis of the chariot (the pole)
    ys = (mn[axis], mx[axis])
    centre = Vector((0, 0.12, 0))[axis]
    att = min(ys, key=lambda v: abs(v - centre)); tip = ys[1] if att == ys[0] else ys[0]
    return {'parts': flag_parts, 'axis': axis, 'att': att, 'tip': tip,
            'x': F['c'].x, 'y': F['c'].y, 'ztop': mx.z, 'zbot': mn.z}


# ----------------------------------------------------------------------------- rig
def build_rig(asset, me, parts, wheels, flag):
    arm_data = bpy.data.armatures.new(f'RIG_{asset}')
    rig = bpy.data.objects.new(f'RIG_{asset}', arm_data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones
    root = eb.new('root'); root.head = (0, 0, 0); root.tail = (0, -1.0, 0); root.roll = 0
    if wheels:
        piv = Vector((0, wheels['L']['yc'], wheels['L']['zc']))
    else:
        piv = Vector((0, 0, 0.8))
    body = eb.new('body'); body.head = piv; body.tail = piv + Vector((0, 0, 0.8)); body.parent = root
    if wheels:
        for side in ('L', 'R'):
            w = wheels[side]
            hx = (w['xmin'] + w['xmax']) / 2
            b = eb.new(f'wheel.{side}')
            b.head = (hx, w['yc'], w['zc'])
            b.tail = (hx + (0.4 if side == 'L' else -0.4), w['yc'], w['zc'])   # bone Y = axle (mirrored)
            b.roll = 0; b.parent = root
    flag_bones = []
    if flag:
        ax = flag['axis']; n = 4
        zmid = (flag['ztop'] + flag['zbot']) / 2
        prev = body
        for k in range(n):
            a = flag['att'] + (flag['tip'] - flag['att']) * k / n
            b2 = flag['att'] + (flag['tip'] - flag['att']) * (k + 1) / n
            h = Vector((flag['x'], flag['y'], zmid)); t = h.copy()
            h[ax] = a; t[ax] = b2
            bn = eb.new(f'flag.{k + 1:03d}'); bn.head = h; bn.tail = t; bn.roll = 0
            bn.parent = prev; bn.use_connect = k > 0
            prev = bn; flag_bones.append(bn.name)
    bpy.ops.object.mode_set(mode='OBJECT')

    # weights: rigid per loose part, linear blend along the flag chain
    vg = {name: me.vertex_groups.new(name=name) for name in ['body'] + (['wheel.L', 'wheel.R'] if wheels else []) + flag_bones}
    owner = {}
    if wheels:
        for side in ('L', 'R'):
            for i in wheels[side]['parts']:
                for v in parts[i]['idx']:
                    owner[v] = f'wheel.{side}'
    flag_verts = set()
    if flag:
        for i in flag['parts']:
            flag_verts.update(parts[i]['idx'])
    body_v = [v for v in range(len(me.data.vertices)) if v not in owner and v not in flag_verts]
    vg['body'].add(body_v, 1.0, 'REPLACE')
    for side in ('L', 'R') if wheels else ():
        vg[f'wheel.{side}'].add([v for v, o in owner.items() if o == f'wheel.{side}'], 1.0, 'REPLACE')
    if flag:
        ax = flag['axis']; L = flag['tip'] - flag['att']; n = len(flag_bones)
        for v in flag_verts:
            u = max(0.0, min(1.0, (me.data.vertices[v].co[ax] - flag['att']) / L)) * n  # 0..n
            # bone k covers [k, k+1]; blend with neighbour around joints
            s = u - 0.5
            k0 = int(math.floor(s)); f = s - k0
            for k, w in ((k0, 1 - f), (k0 + 1, f)):
                kk = min(max(k, 0), n - 1)
                vg[flag_bones[kk]].add([v], w, 'ADD')
    mod = me.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    me.parent = rig
    return rig, flag_bones


# ----------------------------------------------------------------------------- animation
def smooth_damp(t, freq, zeta):
    return math.exp(-zeta * 2 * math.pi * freq * t) * math.cos(2 * math.pi * freq * t * math.sqrt(max(1e-6, 1 - zeta * zeta)))


def animate(rig, wheels, flag_bones, travel):
    scn = bpy.context.scene
    scn.render.fps = FPS; scn.frame_start = F_START; scn.frame_end = F_END
    rig.animation_data_create()
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = 'XYZ'

    # --- 1) blocking: stepped key poses of root travel
    block = bpy.data.actions.new('vehicle_roll_forward_blocking'); block.use_fake_user = True
    rig.animation_data.action = block
    poses = [(1, 0.0), (6, 0.0), (26, -0.22 * travel), (48, -0.80 * travel), (64, -travel), (72, -travel)]
    for f, y in poses:
        pb['root'].location = (0, y, 0)       # bone local Y == world -Y? root bone points -Y: local y axis = -Y
        pb['root'].keyframe_insert('location', index=1, frame=f)
    for fc in _fcurves(block):
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'

    # --- 2) spline: same keys, Bezier with auto-clamped (eased) handles
    act = bpy.data.actions.new('vehicle_roll_forward')
    rig.animation_data.action = act
    for f, y in poses:
        pb['root'].location = (0, y, 0)
        pb['root'].keyframe_insert('location', index=1, frame=f)
    fc_root = [fc for fc in _fcurves(act) if fc.data_path.endswith('location')][0]
    for k in fc_root.keyframe_points:
        k.interpolation = 'BEZIER'; k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
    fc_root.update()

    # root bone points along -Y, so its local +Y is world -Y: travel forward (-Y world) = +local y.
    # we keyed negative values above -> flip sign so the chariot moves toward -Y (its front).
    for k in fc_root.keyframe_points:
        k.co.y = -k.co.y; k.handle_left.y = -k.handle_left.y; k.handle_right.y = -k.handle_right.y
    for fc in _fcurves(block):
        for k in fc.keyframe_points:
            k.co.y = -k.co.y
    fc_root.update()

    # keep the pure spline pass as its own action for review
    spline = act.copy(); spline.name = 'vehicle_roll_forward_spline'; spline.use_fake_user = True

    # --- 3) polish: bake the splined travel per frame, derive wheel spin from the SAME samples,
    #        body pitch/bob, flag secondary (all baked per frame, linear between frames)
    dist = {f: fc_root.evaluate(f) for f in range(F_START - 2, F_END + 3)}
    fc_root.keyframe_points.clear()
    for f in range(F_START, F_END + 1):
        k = fc_root.keyframe_points.insert(f, dist[f]); k.interpolation = 'LINEAR'
    fc_root.update()
    spd = {f: (dist[f + 1] - dist[f - 1]) / 2 * FPS for f in range(F_START - 1, F_END + 2)}   # m/s
    vmax = max(abs(v) for v in spd.values()) or 1
    acc = {f: (spd[f + 1] - spd[f - 1]) / 2 * FPS for f in range(F_START, F_END + 1)}
    R = wheels['L']['R'] if wheels else None
    stop_f = 64
    for f in range(F_START, F_END + 1):
        if wheels:
            th = dist[f] / R
            # wheel.L bone Y points +X (world), wheel.R bone Y points -X -> opposite local sign
            pb['wheel.L'].rotation_euler = (0, th, 0)
            pb['wheel.R'].rotation_euler = (0, -th, 0)
            pb['wheel.L'].keyframe_insert('rotation_euler', index=1, frame=f)
            pb['wheel.R'].keyframe_insert('rotation_euler', index=1, frame=f)
        # body pitch about the axle (body bone points +Z: local X == world X; +X rot = nose down)
        a_lag = acc.get(f - 2, 0.0)                         # 2-frame lag: mass follows the pull
        pitch = -math.radians(0.9) * a_lag / 3.0            # nose up while accelerating, down while braking
        if 1 <= f <= 6:                                     # anticipation: small nose dip before the pull
            pitch += math.radians(0.6) * math.sin(math.pi * (f - 1) / 5)
        if f > stop_f - 4:                                  # forward settle: damped overshoot after stop
            t = (f - (stop_f - 4)) / FPS
            pitch += math.radians(2.2) * math.sin(2 * math.pi * 1.6 * t) * math.exp(-3.2 * t)
        pitch = max(-math.radians(3.5), min(math.radians(3.5), pitch))
        sp = abs(spd[f]) / vmax
        bob = 0.012 * sp * math.sin(2 * math.pi * dist[f] / 0.85) + 0.004 * sp * math.sin(2 * math.pi * dist[f] / 0.31 + 1.0)
        pb['body'].rotation_euler = (pitch, 0, 0)
        pb['body'].location = (0, bob, 0)                   # body bone local Y == world Z
        pb['body'].keyframe_insert('rotation_euler', index=0, frame=f)
        pb['body'].keyframe_insert('location', index=1, frame=f)
        # flag chain: wind amplitude follows speed (lagged), offset phase per bone, decaying follow-through
        for k, name in enumerate(flag_bones):
            lagf = f - 1.5 * k
            s_lag = abs(spd.get(int(round(max(F_START, lagf))), 0.0)) / vmax
            amp = math.radians(4 + 9 * k) * (0.25 + 0.75 * s_lag)
            if f > stop_f:
                amp *= 0.35 + 0.65 * math.exp(-(f - stop_f) / 10.0)
            wave = amp * math.sin(2 * math.pi * 1.4 * (lagf / FPS) - 0.9 * k)
            droop = math.radians(3 + 2 * k) * (1 - s_lag)      # hangs a bit more when slow
            pb[name].rotation_euler = (0, 0, wave)            # local Z == world Z -> sideways flutter
            pb[name].rotation_euler.x = -droop                # tip droops
            pb[name].keyframe_insert('rotation_euler', frame=f)
    for fc in _fcurves(act):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    return act, fc_root, vmax, dist


def _fcurves(action):
    # Blender 5.x layered actions
    out = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
    except AttributeError:
        out = list(action.fcurves)
    return out


# ----------------------------------------------------------------------------- measurement
def measure_slide(rig, wheels):
    scn = bpy.context.scene
    res = {}
    for side in ('L', 'R'):
        bname = f'wheel.{side}'; R = wheels[side]['R']
        total = 0.0; vmaxs = 0.0; zerr = 0.0
        for f in range(F_START, F_END):
            scn.frame_set(f, subframe=0.0)
            M0 = rig.matrix_world @ rig.pose.bones[bname].matrix
            hub = M0.translation
            contact = hub - Vector((0, 0, R))
            p_local = M0.inverted() @ contact
            scn.frame_set(f, subframe=0.5)
            M1 = rig.matrix_world @ rig.pose.bones[bname].matrix
            p1 = M1 @ p_local
            d = (p1 - contact); d.z = 0
            sl = d.length * 2                              # per frame
            total += sl
            vmaxs = max(vmaxs, sl * FPS)
            zerr = max(zerr, abs(contact.z - wheels[side]['zc'] + R))
        res[side] = {'total_slide_mm': round(total * 1000, 3), 'max_slide_speed_mm_s': round(vmaxs * 1000, 3)}
    scn.frame_set(F_START)
    return res


def measure_ground(me, wheels, rig):
    """lowest wheel vertex height over the clip (contact keeps z ~ 0)"""
    scn = bpy.context.scene
    idxL = set()
    vgi = me.vertex_groups['wheel.L'].index
    for v in me.data.vertices:
        for g in v.groups:
            if g.group == vgi and g.weight > 0.5:
                idxL.add(v.index)
    zs = []
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(F_START, F_END + 1, 6):
        scn.frame_set(f)
        ev = me.evaluated_get(dg)
        m = ev.to_mesh()
        zs.append(min(m.vertices[i].co.z for i in idxL))
        ev.to_mesh_clear()
    scn.frame_set(F_START)
    return round(min(zs) * 1000, 2), round(max(zs) * 1000, 2)


# ----------------------------------------------------------------------------- render setup
CAM_FOLLOW = 0.7   # camera tracks 70 % of the travel; chariot drifts the remaining 30 % across frame


def setup_scene(asset, me, travel, dist):
    scn = bpy.context.scene
    world = bpy.data.worlds.new('W'); scn.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (0.55, 0.6, 0.68, 1); bg.inputs[1].default_value = 0.35
    # ground with a faint checker so rolling vs sliding reads on screen
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -travel / 2, 0))
    g = bpy.context.active_object; g.name = 'ground'
    mat = bpy.data.materials.new('M_ground'); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    chk = nt.nodes.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 30
    chk.inputs['Color1'].default_value = (0.42, 0.40, 0.37, 1); chk.inputs['Color2'].default_value = (0.36, 0.34, 0.32, 1)
    nt.links.new(chk.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.9
    g.data.materials.append(mat)
    # 3-point light
    def light(name, typ, loc, energy, size, rot):
        ld = bpy.data.lights.new(name, typ); ld.energy = energy
        if typ == 'AREA':
            ld.size = size
        if typ == 'SUN':
            ld.angle = math.radians(3)
        lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.rotation_euler = rot
        scn.collection.objects.link(lo)
    light('key', 'SUN', (6, -8, 10), 2.4, 0, (math.radians(50), 0, math.radians(35)))
    light('fill', 'AREA', (-9, -6, 5), 900, 8, (math.radians(65), 0, math.radians(-55)))
    light('rim', 'AREA', (-3, 10, 8), 1400, 6, (math.radians(-55), 0, math.radians(195)))
    # camera: three-quarter front-left, fitted to start + end bounding boxes
    cd = bpy.data.cameras.new('cam'); cd.lens = 50
    cam = bpy.data.objects.new('cam', cd); scn.collection.objects.link(cam); scn.camera = cam
    bb = [me.data.vertices[i].co.copy() for i in range(0, len(me.data.vertices), 40)]   # real silhouette, not the boxy bbox
    pts = []
    for c in bb:
        pts.append(c); pts.append(c + Vector((0, -travel * (1 - CAM_FOLLOW), 0)))
    ctr = sum(pts, Vector()) / len(pts)
    dirv = Vector((1.0, -1.05, 0.42)).normalized()
    rot = (-dirv).to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot.to_euler()
    inv = rot.to_matrix().transposed()
    half = math.atan(18.0 / cd.lens) * 0.86          # 36 mm sensor, ~14 % margin (flag sway)

    def fits(D):
        eye = ctr + dirv * D
        for p in pts:
            q = inv @ (p - eye)
            if -q.z <= 0.1 or max(abs(q.x), abs(q.y)) / -q.z > math.tan(half):
                return False
        return True
    lo, hi = 2.0, 80.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if fits(mid) else (mid, hi)
    base = ctr + dirv * hi
    for f in range(F_START, F_END + 1):              # follow-cam, keyed per frame (linear)
        cam.location = base + Vector((0, -dist[f] * CAM_FOLLOW, 0))
        cam.keyframe_insert('location', frame=f)
    for fc in _fcurves(cam.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    # render settings
    r = scn.render
    r.engine = 'CYCLES'; r.resolution_x = 400; r.resolution_y = 400; r.resolution_percentage = 100
    r.threads_mode = 'FIXED'; r.threads = 1
    scn.cycles.samples = 6; scn.cycles.device = 'CPU'
    scn.cycles.use_denoising = True
    try:
        scn.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scn.cycles.max_bounces = 3
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    r.film_transparent = False
    scn.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scn.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'


def render_frames(outdir):
    scn = bpy.context.scene
    fdir = os.path.join(outdir, 'frames'); os.makedirs(fdir, exist_ok=True)
    t0 = time.time()
    frames = list(range(F_START, F_END + 1, STEP))
    for i, f in enumerate(frames):
        scn.frame_set(f)
        scn.render.filepath = os.path.join(fdir, f'f_{i:04d}.png')
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            if i == 0 and scn.cycles.use_denoising:
                print('denoise failed, retry without', e); scn.cycles.use_denoising = False
                bpy.ops.render.render(write_still=True)
            else:
                raise
    return fdir, frames, time.time() - t0


def encode(asset, fdir, outdir, frames):
    mp4 = os.path.join(outdir, f'{asset}_demo.mp4')
    text = f'{asset}  |  roll forward 3s  |  wheels+body+flag rig'
    vf = (f"drawtext=fontfile={FONT}:text='{asset}':x=10:y=10:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=5,"
          f"drawtext=fontfile={FONT}:text='vehicle_roll_forward  (24fps clip, shown on threes)':x=10:y=h-26:fontsize=12:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=4")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS // STEP), '-i', os.path.join(fdir, 'f_%04d.png'),
                    '-vf', vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', mp4], check=True)
    mid = len(frames) // 2
    key = os.path.join(outdir, f'{asset}_key.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(fdir, f'f_{mid:04d}.png'),
                    '-vf', vf.split(',drawtext')[0], key], check=True)
    return mp4, key


# ----------------------------------------------------------------------------- main
def process(path, detect_only=False, no_render=False):
    asset = os.path.splitext(os.path.basename(path))[0]
    outdir = os.path.join(OUT_ROOT, asset); os.makedirs(outdir, exist_ok=True)
    reset()
    me, old = import_asset(path)
    parts, coords = loose_parts(me)
    wheels = detect_wheels(parts, coords)
    wparts = set()
    if wheels:
        wparts = set(wheels['L']['parts']) | set(wheels['R']['parts'])
    flag = detect_flag(parts, coords, wparts)
    rep = {'asset': asset, 'source': path, 'verts': len(me.data.vertices), 'loose_parts': len(parts)}
    if wheels:
        for s in ('L', 'R'):
            w = wheels[s]
            mine = set(v for i in w['parts'] for v in parts[i]['idx'])
            ref = old.get(f'wheel_{s}', set())
            inter = len(mine & ref)
            rep[f'wheel_{s}'] = {'radius_m': round(w['R'], 3), 'hub': [round((w['xmin'] + w['xmax']) / 2, 3), round(w['yc'], 3), round(w['zc'], 3)],
                                 'parts': len(w['parts']), 'verts': len(mine),
                                 'agree_with_glb_skin': f"recall {inter / max(1, len(ref)):.3f} precision {inter / max(1, len(mine)):.3f}" if ref else 'no GLB group'}
        rep['rig_type'] = 'mechanical: root > body(axle pivot) > flag chain; root > wheel.L/R'
    else:
        rep['rig_type'] = 'WHOLE-BODY GLIDE (no wheel pair detected): root > body'
    if flag:
        fv = set(v for i in flag['parts'] for v in parts[i]['idx'])
        ref = set().union(*[s for k, s in old.items() if k.startswith('banner')]) if any(k.startswith('banner') for k in old) else set()
        inter = len(fv & ref)
        rep['flag'] = {'parts': len(flag['parts']), 'verts': len(fv), 'length_m': round(abs(flag['tip'] - flag['att']), 3),
                       'agree_with_glb_skin': f"recall {inter / max(1, len(ref)):.3f} precision {inter / max(1, len(fv)):.3f}" if ref else 'no GLB group'}
    else:
        rep['flag'] = None
    print(json.dumps(rep, indent=1))
    if detect_only:
        return rep
    travel = 3.6
    rig, flag_bones = build_rig(asset, me, parts, wheels, flag)
    act, fc_root, vmax, dist = animate(rig, wheels, flag_bones, travel)
    rep['clips'] = ['vehicle_roll_forward (final: spline + polish, baked per frame)',
                    'vehicle_roll_forward_spline (eased Bezier pass, fake user)',
                    'vehicle_roll_forward_blocking (stepped key poses, fake user)']
    rep['travel_m'] = travel; rep['peak_speed_m_s'] = round(vmax, 2)
    if wheels:
        rep['wheel_slide'] = measure_slide(rig, wheels)
        rep['wheel_lowest_vertex_z_mm_minmax'] = measure_ground(me, wheels, rig)
        rep['wheel_turns'] = round(travel / (2 * math.pi * wheels['L']['R']), 3)
    setup_scene(asset, me, travel, dist)
    blend = os.path.join(outdir, f'{asset}_demo.blend')
    bpy.ops.file.pack_all() if bpy.data.images else None
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    rep['blend'] = blend
    if not no_render:
        fdir, frames, rt = render_frames(outdir)
        mp4, key = encode(asset, fdir, outdir, frames)
        rep['mp4'] = mp4; rep['key'] = key; rep['render_s'] = round(rt, 1); rep['frames_rendered'] = len(frames)
    with open(os.path.join(outdir, f'{asset}_report.json'), 'w') as fh:
        json.dump(rep, fh, indent=1)
    print('REPORT', json.dumps(rep))
    return rep


if __name__ == '__main__':
    argv = sys.argv[1:]
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    files = sorted(glob.glob(os.path.join(SRC_DIR, 'IPK_Veh_Ratha_*.glb')))
    if only:
        files = [f for f in files if only in os.path.basename(f)]
    for f in files:
        process(f, detect_only='--detect-only' in argv, no_render='--no-render' in argv)
