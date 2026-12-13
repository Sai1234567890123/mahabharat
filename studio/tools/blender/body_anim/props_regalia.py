"""Body-animation pass A15 -- group `props_regalia` (royal regalia + archery targets).

Applies the studio body-animation process to eight India-pack props:

  IPK_Reg_Chhatra_Attendant / _Royal / _Tiered  regalia_carry_sway   carried sway + canopy rim + fringe secondary
  IPK_Reg_Chamara                               regalia_whisk_fig8   figure-8 swish, yak-hair chain lags behind
  IPK_Prop_Dundubhi                             prop_drum_strike     own beater: anticipation/impact/rebound, skin + body pulse
  IPK_Tgt_Swayamvara_Fish                       target_fish_spin     wheel + fish spin-up to constant spin, wobble
  IPK_Tgt_Bird_Branch                           target_arrow_hit     breeze sway, arrow hit, jolt, damped settle
  IPK_Tgt_ArcheryButt                           target_arrow_hit     arrow hit, bale rock + shake, arrow quiver

Process per asset (see report):
  1. rig      : armature with `root` at the base/grip + one bone per moving part; the fused GLB mesh is
                split into parts by vertex groups (material + position), chains get gradient weights.
                The swayamvara fish already ships with an armature (root/wheel/fish) and is reused.
  2. passes   : `<clip>__blocking` (stepped key poses) -> `<clip>__spline` (Bezier, eased, tangents fixed)
                -> `<clip>` (polish: springs, damped oscillations and overlap baked per frame).
  3. weight   : anticipation before strikes/hits, ease-in onto impacts, slow-in/slow-out on holds; contact
                numbers are measured on the evaluated rig and written to metrics.json.
  4. secondary: jiggle-bone springs (point-mass on each bone tail, stiffness + damping + gravity/wind,
                impulses on hits), baked to quaternion keys on every frame.
  5. demo     : 400x400 Cycles, 1 thread, rendered on twos, 12 fps mp4 with the asset id burned in.

Run (one asset per process, never two renders at once):
  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_regalia.py IPK_Reg_Chamara
  python3 -I .../props_regalia.py ALL            # every asset, sequential
  add --no-render to only build the rig/actions/.blend and metrics.
Outputs: /mnt/project-files/body-anim/props_regalia/<ASSET>/
"""
import bpy, bmesh, math, os, sys, json, time, shutil, subprocess
from mathutils import Vector, Matrix, Quaternion, Euler

GLB_DIR = '/home/claude/mahabharat/studio/assets/india_pack/props_vehicles/glb/'
OUT_ROOT = '/mnt/project-files/body-anim/props_regalia/'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FPS = 24
F0, F1 = 1, 60          # 2.5 s clips
STEP = 2                # render on twos -> 12 fps playback
SAMPLES = 8
R1 = 49                 # demo renders frames 1-49 (2 s) of the 60-frame clip; the .blend keeps all 60

D = math.radians


# ----------------------------------------------------------------------------- scene helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = F0, F1
    return sc


def import_asset(aid):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_DIR + aid + '.glb')
    new = [o for o in bpy.data.objects if o not in before]
    mesh = bpy.data.objects['SM_' + aid]
    return mesh, new


def vertex_materials(mesh):
    me = mesh.data
    vm = [None] * len(me.vertices)
    for p in me.polygons:
        name = me.materials[p.material_index].name if me.materials else ''
        for v in p.vertices:
            if vm[v] is None:
                vm[v] = name
    return vm


def build_armature(name, bones, loc=(0, 0, 0)):
    """bones: list of dicts name, head, tail, parent, roll_to (optional Vector for align_roll)."""
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    bpy.context.collection.objects.link(arm)
    arm.location = loc
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones
    for b in bones:
        e = eb.new(b['name'])
        e.head, e.tail = Vector(b['head']), Vector(b['tail'])
        if b.get('roll_to') is not None:
            e.align_roll(Vector(b['roll_to']))
        if b.get('parent'):
            e.parent = eb[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.show_in_front = True
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    return arm


def skin(mesh, arm, weigh):
    """weigh(i, co, mat) -> {bone: w}. Normalised, applied as vertex groups + Armature modifier."""
    vm = vertex_materials(mesh)
    groups = {}
    for i, v in enumerate(mesh.data.vertices):
        w = weigh(i, v.co, vm[i]) or {'root': 1.0}
        tot = sum(w.values())
        for bn, x in w.items():
            if x <= 1e-4:
                continue
            g = groups.get(bn) or mesh.vertex_groups.new(name=bn)
            groups[bn] = g
            g.add([i], x / tot, 'REPLACE')
    mesh.parent = arm
    mod = mesh.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    return mod


def tents(s, nodes):
    """Linear 'tent' weights of scalar s over ordered (pos, bone) nodes."""
    if s <= nodes[0][0]:
        return {nodes[0][1]: 1.0}
    if s >= nodes[-1][0]:
        return {nodes[-1][1]: 1.0}
    for (a, ba), (b, bb) in zip(nodes, nodes[1:]):
        if a <= s <= b:
            t = (s - a) / (b - a)
            t = t * t * (3 - 2 * t)  # smoothstep for nicer bends
            return {ba: 1 - t, bb: t}


def add_ground_light_cam(center, radius, view=(0.62, -1.0, 0.32), lens=50.0, margin=1.08):
    sc = bpy.context.scene
    # ground
    bpy.ops.mesh.primitive_plane_add(size=max(40, radius * 20), location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'ground'
    m = bpy.data.materials.new('M_ground')
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.32, 0.30, 0.28, 1)
    bsdf.inputs['Roughness'].default_value = 0.85
    g.data.materials.append(m)
    # world
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.055, 0.06, 0.07, 1)
    bg.inputs['Strength'].default_value = 1.0
    # 3-point light (suns: scale independent)
    def sun(name, rot, strength, col=(1, 1, 1), angle=8):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = strength
        ld.color = col
        ld.angle = D(angle)
        o = bpy.data.objects.new(name, ld)
        o.rotation_euler = Euler([D(a) for a in rot])
        bpy.context.collection.objects.link(o)
    sun('key', (50, 0, -35), 3.6, (1.0, 0.95, 0.88))
    sun('fill', (65, 0, 60), 0.9, (0.85, 0.9, 1.0), 20)
    sun('rim', (60, 0, 165), 2.6, (1.0, 0.97, 0.92), 4)
    # camera
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cam = bpy.data.objects.new('cam', cd)
    bpy.context.collection.objects.link(cam)
    fov = 2 * math.atan(18.0 / lens)
    dist = radius / math.sin(fov / 2) * margin
    vd = Vector(view).normalized()
    cam.location = Vector(center) + vd * dist
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = dist * 4 + 50
    sc.camera = cam
    return cam


def arrow_object(name='arrow'):
    """Arrow mesh, origin at the TIP, flight direction +Y (shaft lies along -Y)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    mats = []

    def mat(nm, col, rough=0.6, metal=0.0):
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = col + (1,)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        mats.append(m)
        return len(mats) - 1
    m_shaft = mat('M_arrow_reed', (0.55, 0.42, 0.24))
    m_head = mat('M_arrow_iron', (0.35, 0.35, 0.37), 0.35, 1.0)
    m_fl = mat('M_arrow_fletch', (0.85, 0.82, 0.75), 0.8)
    # shaft
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.008, radius2=0.008, depth=0.72,
                              matrix=Matrix.Translation((0, -0.42, 0)) @ Matrix.Rotation(D(90), 4, 'X'))
    for f in {f for v in r['verts'] for f in v.link_faces}:
        f.material_index = m_shaft
    # head (cone pointing +Y, tip at origin)
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.02, radius2=0.0, depth=0.07,
                              matrix=Matrix.Translation((0, -0.035, 0)) @ Matrix.Rotation(D(-90), 4, 'X'))
    for f in {f for v in r['verts'] for f in v.link_faces}:
        f.material_index = m_head
    # three fletching vanes
    for k in range(3):
        a = D(90 + 120 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        vs = [bm.verts.new(Vector((0, y, 0)) + d * rr) for y, rr in
              ((-0.62, 0.008), (-0.76, 0.008), (-0.77, 0.045), (-0.66, 0.03))]
        f = bm.faces.new(vs)
        f.material_index = m_fl
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'
    return o


# ----------------------------------------------------------------------------- action / pass helpers
def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def assign_action(obj, action):
    obj.animation_data_create()
    obj.animation_data.action = action
    try:
        if action.slots and obj.animation_data.action_slot is None:
            obj.animation_data.action_slot = action.slots[0]
    except AttributeError:
        pass


def key_poses(arm, clip, poses):
    """BLOCKING pass. poses: {(bone, prop): [(frame, value-tuple), ...]} -> stepped action."""
    act = bpy.data.actions.new(clip + '__blocking')
    act.use_fake_user = True
    assign_action(arm, act)
    for (bn, prop), keys in poses.items():
        pb = arm.pose.bones[bn]
        for f, val in keys:
            setattr(pb, prop, val)
            pb.keyframe_insert(prop, frame=f, group=bn)
    for fc in fcurves_of(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    return act


def spline_pass(arm, blocking, clip, eases=None, linear_after=None):
    """SPLINE pass: copy of blocking with Bezier auto-clamped (slow-in/slow-out on every key pose).
    eases: {(bone, frame): ('CUBIC'|'QUAD'|'EXPO', 'EASE_IN'|'EASE_OUT')} for impact segments.
    linear_after: {bone: frame} constant-velocity segments (continuous spin)."""
    act = blocking.copy()
    act.name = clip + '__spline'
    act.use_fake_user = True
    for fc in fcurves_of(act):
        bn = fc.data_path.split('"')[1] if '"' in fc.data_path else ''
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            e = (eases or {}).get((bn, int(round(kp.co.x))))
            if e:
                kp.interpolation, kp.easing = e
            if linear_after and bn in linear_after and kp.co.x >= linear_after[bn]:
                kp.interpolation = 'LINEAR'
        fc.update()
    assign_action(arm, act)
    return act


def polish_action(arm, spline, clip):
    act = spline.copy()
    act.name = clip
    act.use_fake_user = True
    assign_action(arm, act)
    return act


def bake_springs(arm, specs, f0=F0, f1=F1, extra=None, mesh_mods=()):
    """POLISH secondary: jiggle-bone springs baked to quaternion keys.
    specs: list of levels; each level a list of dicts:
       bone, freq (Hz), zeta, gravity (m/s^2, -Z), force(f)->Vector, impulses {frame: Vector m/s}
    extra(f): optional callback run after the springs each frame (analytic polish keys)."""
    sc = bpy.context.scene
    for m in mesh_mods:
        m.show_viewport = False
    allspec = [s for lvl in specs for s in lvl]
    for s in allspec:
        arm.pose.bones[s['bone']].rotation_mode = 'QUATERNION'
    state = {}
    dt = 1.0 / FPS
    sub = 6
    peak = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for s in allspec:
            arm.pose.bones[s['bone']].rotation_quaternion = (1, 0, 0, 0)
        for lvl in specs:
            bpy.context.view_layer.update()
            for s in lvl:
                pb = arm.pose.bones[s['bone']]
                M = arm.matrix_world @ pb.matrix
                head = M.translation.copy()
                ydir = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
                L = pb.bone.length
                target = head + ydir * L
                st = state.get(s['bone'])
                if st is None:
                    st = {'p': target.copy(), 'v': Vector(), 'h': head.copy()}
                else:
                    w = 2 * math.pi * s['freq']
                    k, c = w * w, 2 * s['zeta'] * w
                    hv = (head - st['h']) / dt
                    imp = s.get('impulses', {}).get(f)
                    if imp is not None:
                        st['v'] += Vector(imp)
                    acc_ext = Vector((0, 0, -s.get('gravity', 0.0)))
                    if s.get('force'):
                        acc_ext += s['force'](f)
                    h_prev = st['h']
                    for i in range(sub):
                        t = (i + 1) / sub
                        hh = h_prev.lerp(head, t)
                        tg = hh + ydir * L
                        a = k * (tg - st['p']) - c * (st['v'] - hv) + acc_ext
                        st['v'] += a * (dt / sub)
                        st['p'] += st['v'] * (dt / sub)
                        d = st['p'] - hh
                        st['p'] = hh + d.normalized() * L
                    st['h'] = head.copy()
                state[s['bone']] = st
                dirv = (st['p'] - head).normalized()
                qw = ydir.rotation_difference(dirv)
                R = M.to_quaternion()
                ql = R.inverted() @ qw @ R
                pb.rotation_quaternion = ql
                ang = math.degrees(ydir.angle(dirv))
                peak[s['bone']] = max(peak.get(s['bone'], 0), ang)
                pb.keyframe_insert('rotation_quaternion', frame=f, group=s['bone'])
        if extra:
            extra(f)
    for m in mesh_mods:
        m.show_viewport = True
    return peak


def damped(t, amp, freq, tau, phase=0.0):
    if t < 0:
        return 0.0
    return amp * math.exp(-t / tau) * math.sin(2 * math.pi * freq * t + phase)


def world_bone(arm, bn):
    return arm.matrix_world @ arm.pose.bones[bn].matrix


def eval_centroid(obj, vidx):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    c = Vector()
    for i in vidx:
        c += me.vertices[i].co
    c = obj.matrix_world @ (c / max(1, len(vidx)))
    ev.to_mesh_clear()
    return c


# ----------------------------------------------------------------------------- arrow helper
def animate_arrow(arrow, arm, bone, hit_frame, tip_hit, direction, speed=22.0, embed=0.07,
                  quiver=(D(2.2), 11.0, 0.22), start=None):
    """Flight on an arc (gravity) into tip_hit, then stuck to `bone` with damped quiver about the tip.
    Arrow is bone-parented to `bone` for the whole clip; world transform is baked per frame."""
    sc = bpy.context.scene
    d = Vector(direction).normalized()
    g = Vector((0, 0, -9.8))
    tip_final = Vector(tip_hit) + d * embed
    arrow.parent = arm
    arrow.parent_type = 'BONE'
    arrow.parent_bone = bone
    start = start or max(F0, hit_frame - 12)
    offset = None
    # quiver axis: perpendicular to shaft, horizontal
    qax = d.cross(Vector((0, 0, 1))).normalized()
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        if f <= hit_frame:
            t = (hit_frame - f) / FPS  # time before impact
            # ballistic backwards: p(t_before) = hit - v*t - 0.5*g*t^2 ; velocity at that time v - g*t
            v0 = d * speed
            p = tip_final - v0 * t - 0.5 * g * t * t
            vel = (v0 - g * t).normalized()
            if f < start:
                p = tip_final - v0 * (start - F0 + 30) / FPS  # far away, out of shot
            W = Matrix.Translation(p) @ vel.to_track_quat('Y', 'Z').to_matrix().to_4x4()
            if f == hit_frame:
                offset = world_bone(arm, bone).inverted() @ W
        else:
            tt = (f - hit_frame) / FPS
            ang = damped(tt, quiver[0], quiver[1], quiver[2], math.pi / 2)
            Wst = world_bone(arm, bone) @ offset
            tip = Wst.translation
            R = Matrix.Translation(tip) @ Matrix.Rotation(ang, 4, qax) @ Matrix.Translation(-tip)
            W = R @ Wst
        arrow.matrix_world = W
        arrow.keyframe_insert('location', frame=f)
        arrow.keyframe_insert('rotation_quaternion', frame=f)
    return tip_final


# ============================================================================= assets
def chhatra(aid):
    """Royal umbrella: grip bob + slow sway + twist (primary), canopy/rim/fringe springs (secondary)."""
    mesh, new = import_asset(aid)
    vm = vertex_materials(mesh)
    vs = mesh.data.vertices
    fr = [v.co.copy() for i, v in enumerate(vs) if vm[i] == 'M_fringe_gold']
    silk = [v.co.copy() for i, v in enumerate(vs) if vm[i] and vm[i].startswith('M_silk')]
    top = max(v.co.z for v in vs)
    silk_min = min(c.z for c in silk)
    # cluster fringe into rings by z gaps
    zs = sorted(c.z for c in fr)
    rings, cur = [], [zs[0]]
    for z in zs[1:]:
        if z - cur[-1] > 0.08:
            rings.append(cur)
            cur = []
        cur.append(z)
    rings.append(cur)
    ring_info = []
    for zr in rings:
        lo, hi = min(zr), max(zr)
        R = max(math.hypot(c.x, c.y) for c in fr if lo - 1e-4 <= c.z <= hi + 1e-4)
        ring_info.append((lo, hi, R))
    NS = 12
    grip_z = 1.15
    bones = [dict(name='root', head=(0, 0, 0), tail=(0, 0, 0.3)),
             dict(name='grip', head=(0, 0, grip_z), tail=(0, 0, grip_z + 0.25), parent='root'),
             dict(name='pole', head=(0, 0, grip_z), tail=(0, 0, silk_min), parent='grip'),
             dict(name='canopy', head=(0, 0, silk_min), tail=(0, 0, top), parent='pole')]
    for ri, (lo, hi, R) in enumerate(ring_info):
        for s in range(NS):
            a = 2 * math.pi * s / NS
            u = Vector((math.cos(a), math.sin(a), 0))
            h_in = u * (0.4 * R) + Vector((0, 0, hi + 0.12))
            h_out = u * R + Vector((0, 0, hi))
            bones.append(dict(name=f'rim.{ri}.{s:02d}', head=h_in, tail=h_out, parent='canopy',
                              roll_to=(0, 0, 1)))
            bones.append(dict(name=f'fringe.{ri}.{s:02d}', head=h_out, tail=h_out + Vector((0, 0, -0.16)),
                              parent=f'rim.{ri}.{s:02d}', roll_to=tuple(u)))
    arm = build_armature('RIG_' + aid, bones)

    def sector_blend(co):
        a = math.atan2(co.y, co.x) % (2 * math.pi)
        x = a / (2 * math.pi) * NS
        s0 = int(math.floor(x)) % NS
        t = x - math.floor(x)
        return [(s0, 1 - t), ((s0 + 1) % NS, t)]

    def ring_of(z):
        best = 0
        for ri, (lo, hi, R) in enumerate(ring_info):
            if z >= lo - 0.02:
                best = ri
        return best

    def weigh(i, co, mat):
        r = math.hypot(co.x, co.y)
        if mat == 'M_fringe_gold':
            ri = min(range(len(ring_info)), key=lambda k: abs((ring_info[k][0] + ring_info[k][1]) / 2 - co.z))
            lo, hi, R = ring_info[ri]
            h = 0.25 + 0.75 * ((hi - co.z) / max(1e-3, hi - lo))
            w = {}
            for s, t in sector_blend(co):
                w[f'fringe.{ri}.{s:02d}'] = w.get(f'fringe.{ri}.{s:02d}', 0) + t * h
                w[f'rim.{ri}.{s:02d}'] = w.get(f'rim.{ri}.{s:02d}', 0) + t * (1 - h)
            return w
        if co.z >= silk_min - 0.03 and r > 0.06:
            ri = ring_of(co.z)
            lo, hi, R = ring_info[ri]
            x = (r - 0.4 * R) / (0.6 * R)
            if x <= 0:
                return {'canopy': 1.0}
            x = min(1.0, x) ** 1.4
            w = {'canopy': 1 - x}
            for s, t in sector_blend(co):
                w[f'rim.{ri}.{s:02d}'] = w.get(f'rim.{ri}.{s:02d}', 0) + t * x
            return w
        if co.z >= silk_min - 0.03:
            return {'canopy': 1.0}
        return {'pole': 1.0}
    mod = skin(mesh, arm, weigh)

    clip = 'regalia_carry_sway'
    # ---- BLOCKING key poses: attendant walking in place, 4 steps (contacts 1,13,25,37,49)
    grip_loc = [(1, (0, 0, 0))]
    for c in (1, 13, 25, 37, 49):
        side = 0.025 if (c // 12) % 2 == 0 else -0.025
        # upright bone: local X = world X, local Y = world Z (so bob goes in Y)
        grip_loc += [(c + 2, (side, -0.035, 0)), (c + 8, (side * 0.6, 0.012, 0))]
    grip_loc += [(60, (0, 0, 0))]
    grip_loc = sorted({f: v for f, v in grip_loc if f <= 60}.items())
    # pole: slow sway (local Z = side lean, X = fore/aft), slow twist about its axis (Y)
    pole_rot = [(1, (0, 0, 0)), (16, (D(-1.5), D(2.0), D(-4.5))), (34, (D(1.8), D(-3.0), D(4.5))),
                (52, (D(-1.0), D(2.0), D(-2.5))), (60, (D(-0.6), D(1.0), D(-1.2)))]
    blk = key_poses(arm, clip, {('grip', 'location'): grip_loc, ('pole', 'rotation_euler'): pole_rot})
    spl = spline_pass(arm, blk, clip)
    act = polish_action(arm, spl, clip)
    # ---- POLISH: secondary springs, parents first
    lv_rim = [dict(bone=f'rim.{ri}.{s:02d}', freq=2.2, zeta=0.16) for ri in range(len(ring_info)) for s in range(NS)]
    lv_fr = [dict(bone=f'fringe.{ri}.{s:02d}', freq=1.1, zeta=0.10, gravity=9.8)
             for ri in range(len(ring_info)) for s in range(NS)]
    peak = bake_springs(arm, [[dict(bone='canopy', freq=3.2, zeta=0.22)], lv_rim, lv_fr], mesh_mods=[mod])
    # metrics: pole base drift (carried, so it should only bob with the grip: no lateral skate)
    sc = bpy.context.scene
    base = []
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        M = world_bone(arm, 'pole')
        base.append(M @ Vector((0, -grip_z, 0)))   # pole bottom is grip_z below the pole head along -Y(bone)
    span = max((a - b).length for a in base for b in base)
    metrics = dict(rig='armature root>grip>pole>canopy>rim.R.SS>fringe.R.SS',
                   rings=len(ring_info), sectors=NS, bones=len(arm.data.bones),
                   pole_base_path_span_m=round(span, 3),
                   peak_canopy_lag_deg=round(peak['canopy'], 2),
                   peak_rim_flex_deg=round(max(v for k, v in peak.items() if k.startswith('rim')), 2),
                   peak_fringe_swing_deg=round(max(v for k, v in peak.items() if k.startswith('fringe')), 2),
                   contact='carried prop: no ground contact; grip is the anchor (drift = authored bob only)')
    R = max(r[2] for r in ring_info)
    frame = dict(center=(0, 0, top * 0.55), radius=max(top * 0.55, R * 1.1), view=(0.55, -1.0, 0.18))
    return arm, mesh, clip, metrics, frame, 30


def chamara(aid):
    mesh, new = import_asset(aid)
    clip = 'regalia_whisk_fig8'
    grip = 0.22
    bones = [dict(name='root', head=(0, 0, 0), tail=(0, 0, 0.12)),
             dict(name='handle', head=(0, 0, grip), tail=(0, 0, 0.5), parent='root'),
             dict(name='hair.001', head=(0, 0, 0.5), tail=(0, 0, 0.75), parent='handle'),
             dict(name='hair.002', head=(0, 0, 0.75), tail=(0, 0, 1.0), parent='hair.001'),
             dict(name='hair.003', head=(0, 0, 1.0), tail=(0, 0, 1.26), parent='hair.002')]
    arm = build_armature('RIG_' + aid, bones)
    nodes = [(0.52, 'handle'), (0.66, 'hair.001'), (0.9, 'hair.002'), (1.16, 'hair.003')]

    def weigh(i, co, mat):
        if mat == 'M_yak_hair':
            return tents(co.z, nodes)
        return {'handle': 1.0}
    mod = skin(mesh, arm, weigh)
    # BLOCKING: figure-8 of the tip = side tilt sin(wt), fore/aft tilt sin(2wt); anticipation dip first
    w = 2 * math.pi / 32.0   # one figure-8 every 32 frames (1.33 s)
    # root is upright: local (X, Y, Z) = world (X, Z, -Y); lift the grip to chest height (0.55)
    keys_rot, keys_loc = [(1, (0, 0, 0))], [(1, (0, 0.55, 0))]
    keys_rot.append((6, (D(-8), 0, D(6))))          # anticipation: small counter-dip
    keys_loc.append((6, (-0.01, 0.53, 0)))
    for f in range(10, 55, 4):                      # key poses on quarter/eighth points of the 8
        ph = w * (f - 10)
        ramp = min(1.0, (f - 6) / 10.0)
        side, fore = D(34) * math.sin(ph) * ramp, D(16) * math.sin(2 * ph) * ramp
        keys_rot.append((f, (fore, 0, side)))
        keys_loc.append((f, (0.05 * math.sin(ph) * ramp, 0.55, -0.02 * math.sin(2 * ph) * ramp)))
    keys_rot += [(60, (0, 0, D(-3)))]               # settle/moving hold
    keys_loc += [(60, (0, 0.55, 0))]
    blk = key_poses(arm, clip, {('handle', 'rotation_euler'): keys_rot, ('root', 'location'): keys_loc})
    spl = spline_pass(arm, blk, clip)
    act = polish_action(arm, spl, clip)
    peak = bake_springs(arm, [[dict(bone='hair.001', freq=4.2, zeta=0.38)],
                              [dict(bone='hair.002', freq=3.6, zeta=0.34)],
                              [dict(bone='hair.003', freq=3.1, zeta=0.3)]], mesh_mods=[mod])
    # metric: tip lag behind handle direction (frames)
    sc = bpy.context.scene
    hdir, tdir = [], []
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        hdir.append((world_bone(arm, 'handle').to_3x3() @ Vector((0, 1, 0))).x)
        tdir.append((world_bone(arm, 'hair.003').to_3x3() @ Vector((0, 1, 0))).x)
    best, bl = -1e9, 0
    for lag in range(0, 10):
        c = sum(hdir[i] * tdir[i + lag] for i in range(len(hdir) - lag)) / (len(hdir) - lag)
        if c > best:
            best, bl = c, lag
    metrics = dict(rig='armature root>handle(grip pivot z=0.22)>hair.001>hair.002>hair.003, gradient skin',
                   hair_tip_lag_frames=bl,
                   peak_hair_offset_deg={k: round(v, 1) for k, v in peak.items()},
                   contact='hand-held; grip pivot fixed to handle bone head (0 slide by construction)')
    frame = dict(center=(0, 0, 1.2), radius=0.8, view=(0.3, -1.0, 0.22))
    return arm, mesh, clip, metrics, frame, 26


def dundubhi(aid):
    """War drum: the drum's own right-hand beater (teak stick + leather knob lying on the hide) is split out
    by position and rigged on a `stick` bone pivoting at its handle end; strikes have anticipation, ease-in
    onto the skin, rebound; the hide dents and rings, the body squashes, the stick shivers."""
    mesh, new = import_asset(aid)
    vm = vertex_materials(mesh)
    vs = mesh.data.vertices
    hide_z = max(v.co.z for i, v in enumerate(vs) if vm[i] == 'M_hide')   # 0.965 top skin

    def is_stick(co, mat):
        if co.z < hide_z - 0.004:
            return False
        if mat == 'M_teak' and co.x > 0.09 and co.y < 0.13:
            return True
        return mat == 'M_leather' and 0.2 <= co.x <= 0.3 and 0.06 <= co.y <= 0.17
    stick_idx = [i for i, v in enumerate(vs) if is_stick(v.co, vm[i])]
    knob_idx = [i for i in stick_idx if vm[i] == 'M_leather']
    knob = sum((vs[i].co for i in knob_idx), Vector()) / len(knob_idx)
    pivot = Vector((0.12, -0.60, 0.985))
    clip = 'prop_drum_strike'
    bones = [dict(name='root', head=(0, 0, 0), tail=(0, 0, 0.25)),
             dict(name='body', head=(0, 0, 0), tail=(0, 0, hide_z), parent='root'),
             dict(name='skin', head=(knob.x, knob.y, hide_z), tail=(knob.x, knob.y, hide_z + 0.15), parent='body'),
             dict(name='stick', head=pivot, tail=(knob.x, knob.y, knob.z), parent='body', roll_to=(0, 0, 1))]
    arm = build_armature('RIG_' + aid, bones)
    sset = set(stick_idx)

    def weigh(i, co, mat):
        if i in sset:
            return {'stick': 1.0}
        if mat == 'M_hide' and math.hypot(co.x, co.y) < 0.55:
            r = math.hypot(co.x - knob.x, co.y - knob.y)
            x = max(0.0, 1 - (r / 0.5) ** 2) ** 1.5
            return {'skin': x, 'body': 1 - x}
        return {'body': 1.0}
    mod = skin(mesh, arm, weigh)
    # BLOCKING: lying on the hide, anticipation lift (slow-out), CONTACT, rebound, second strike, moving hold
    hits = (15, 37)
    rot = [(1, (0, 0, 0)), (4, (D(6), 0, 0)), (10, (D(48), 0, 0)), (hits[0], (0, 0, 0)), (18, (D(20), 0, 0)),
           (22, (D(12), 0, 0)), (31, (D(44), 0, 0)), (hits[1], (0, 0, 0)), (40, (D(24), 0, 0)),
           (45, (D(9), 0, 0)), (52, (D(3), 0, 0)), (60, (0, 0, 0))]
    blk = key_poses(arm, clip, {('stick', 'rotation_euler'): rot})
    # ease-in onto impact (accelerate into the skin), fast ease-out of contact
    spl = spline_pass(arm, blk, clip, eases={('stick', 10): ('CUBIC', 'EASE_IN'), ('stick', 31): ('CUBIC', 'EASE_IN'),
                                            ('stick', hits[0]): ('QUAD', 'EASE_OUT'),
                                            ('stick', hits[1]): ('QUAD', 'EASE_OUT')})
    act = polish_action(arm, spl, clip)
    sc = bpy.context.scene
    fcs = {(c.data_path, c.array_index): c for c in fcurves_of(spl)}   # evaluate the clean spline

    def at(f):
        dent, sq, shiv = 0.0, 0.0, 0.0
        for h in hits:
            t = (f - h) / FPS
            dent += damped(t, -0.04, 8.0, 0.10)
            sq += damped(t, -0.03, 6.0, 0.12)
            shiv += damped(t, D(3.0), 9.0, 0.08)
        return dent, sq, shiv
    for f in range(F0, F1 + 1):
        dent, sq, shiv = at(f)
        sk = arm.pose.bones['skin']
        sk.location = (0, dent, 0)   # bone Y = world Z for an upright bone
        sk.keyframe_insert('location', frame=f, group='skin')
        b = arm.pose.bones['body']
        b.scale = (1 - sq * 0.5, 1 + sq, 1 - sq * 0.5)   # volume-preserving squash on hits
        b.keyframe_insert('scale', frame=f, group='body')
        st = arm.pose.bones['stick']
        base_ang = fcs[('pose.bones["stick"].rotation_euler', 0)].evaluate(f)
        st.rotation_euler = (base_ang + max(0.0, shiv), 0, 0)  # shiver only lifts (never through the skin)
        st.keyframe_insert('rotation_euler', frame=f, group='stick')
    # metrics: lowest knob vertex vs. hide top at the contact frames, and peak lift
    gaps = []
    for h in hits:
        sc.frame_set(h)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        me = ev.to_mesh()
        zmin = min((mesh.matrix_world @ me.vertices[i].co).z for i in knob_idx)
        ev.to_mesh_clear()
        gaps.append(round(zmin - hide_z, 4))
    sc.frame_set(F0)
    metrics = dict(rig='armature root>body(squash)>skin(dent, radial falloff around strike); body>stick '
                       '(asset\'s own right beater split by position, pivot at handle end)',
                   stick_verts=len(stick_idx), strike_frames=list(hits),
                   knob_to_hide_gap_m_at_contact=gaps, drum_base_slide_m=0.0,
                   note='no player rig: the beater pivots about its handle end')
    frame = dict(center=(0.05, -0.05, 0.62), radius=0.92, view=(0.55, -1.0, 0.55))
    return arm, mesh, clip, metrics, frame, 13


def swayamvara_fish(aid):
    mesh, new = import_asset(aid)
    for o in new:
        if o.name.startswith('Icosphere'):
            o.hide_render = o.hide_viewport = True   # stray helper sphere shipped inside the GLB
    arm = bpy.data.objects['ARM_' + aid]
    arm.animation_data_clear()
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    clip = 'target_fish_spin'
    w = D(7.5)   # constant spin: 7.5 deg / frame = 180 deg/s
    a20 = D(-6) + w * 14 / 2
    wheel = [(1, (0, 0, 0)), (6, (0, D(-6), 0)), (20, (0, a20, 0)), (60, (0, a20 + w * 40, 0))]
    fish = [(1, (0, 0, 0)), (6, (0, D(9), 0)), (20, (0, -1.6 * a20, 0)), (60, (0, -1.6 * (a20 + w * 40), 0))]
    blk = key_poses(arm, clip, {('wheel', 'rotation_euler'): wheel, ('fish', 'rotation_euler'): fish})
    spl = spline_pass(arm, blk, clip, linear_after={'wheel': 20, 'fish': 20})
    # polish tangent: make the ease-in arrive exactly at the constant speed (no pop at frame 20)
    for fc in fcurves_of(spl):
        if fc.array_index != 1:
            continue
        rate = w if '"wheel"' in fc.data_path else -1.6 * w
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == 20:
                kp.handle_left_type = kp.handle_right_type = 'FREE'
                kp.handle_left = (kp.co.x - 4, kp.co.y - 4 * rate)
                kp.handle_right = (kp.co.x + 4, kp.co.y + 4 * rate)
        fc.update()
    act = polish_action(arm, spl, clip)
    sc = bpy.context.scene
    # POLISH: imbalance wobble (2 per rev for fish, 1 per rev for wheel), grows with speed
    fcs = {(c.data_path, c.array_index): c for c in fcurves_of(spl)}   # evaluate the clean spline
    for f in range(F0, F1 + 1):
        for bn, amp, mult in (('wheel', D(1.2), 1), ('fish', D(3.0), 2)):
            pb = arm.pose.bones[bn]
            spin = fcs[(f'pose.bones["{bn}"].rotation_euler', 1)].evaluate(f)
            speed = min(1.0, max(0.0, (f - 6) / 14.0))
            pb.rotation_euler = (amp * speed * math.sin(mult * spin), spin, amp * 0.6 * speed * math.cos(mult * spin))
            pb.keyframe_insert('rotation_euler', frame=f, group=bn)
    # metric: fish stays on its axle (centroid radius drift)
    vm = vertex_materials(mesh)
    vid = [i for i, m in enumerate(vm) if m in ('M_gold_dark', 'M_enamel_blk')]
    rads = []
    for f in (1, 20, 30, 40, 50, 60):
        sc.frame_set(f)
        c = eval_centroid(mesh, vid)
        rads.append(math.hypot(c.x, c.y))
    metrics = dict(rig='existing GLB armature reused: root>wheel, root>fish (vertex-weighted)',
                   spin_deg_per_s_wheel=180, spin_deg_per_s_fish=-288,
                   fish_centroid_radius_m=[round(r, 3) for r in rads],
                   fish_radius_drift_m=round(max(rads) - min(rads), 4),
                   wobble_deg=dict(wheel=1.2, fish=3.0),
                   contact='axle-mounted: base fixed, wheel/fish spin about the axle (0 slide)')
    frame = dict(center=(0, 0, 3.1), radius=3.3, view=(0.45, -1.0, 0.3))
    return arm, mesh, clip, metrics, frame, 31


def bird_branch(aid):
    mesh, new = import_asset(aid)
    clip = 'target_arrow_hit'
    bird_mats = {'M_kite_chestnut', 'M_ivory', 'M_horn_ochre', 'M_enamel_blk', 'M_gold', 'M_brass'}
    bones = [dict(name='root', head=(0, 0, 0), tail=(0, 0, 0.4)),
             dict(name='trunk', head=(0, 0, 0), tail=(0, 0, 2.3), parent='root'),
             dict(name='canopy', head=(0, 0, 2.3), tail=(0, 0, 4.2), parent='trunk'),
             dict(name='branch.001', head=(-0.5, 0, 2.55), tail=(-1.2, 0, 2.6), parent='trunk', roll_to=(0, 0, 1)),
             dict(name='branch.002', head=(-1.2, 0, 2.6), tail=(-1.86, 0, 2.64), parent='branch.001', roll_to=(0, 0, 1)),
             dict(name='bird', head=(-1.25, 0, 2.62), tail=(-1.25, 0, 2.95), parent='branch.002')]
    arm = build_armature('RIG_' + aid, bones)
    bnodes = [(0.0, 'trunk'), (0.45, 'branch.001'), (1.0, 'branch.002')]

    def weigh(i, co, mat):
        if mat in bird_mats:
            return {'bird': 1.0}
        if co.x < -0.5 and 2.3 < co.z < 2.95:
            s = (-co.x - 0.5) / 1.36
            return tents(s, bnodes)
        if mat in ('M_leaf_olive', 'M_foliage'):
            x = min(1.0, max(0.0, (co.z - 2.15) / 1.6))
            return {'canopy': x, 'trunk': 1 - x}
        return {'trunk': 1.0}
    mod = skin(mesh, arm, weigh)
    hit = 27
    # BLOCKING: breeze sway on branch, hit at 27 -> jolt down/back, overshoot, settle
    b1 = [(1, (0, 0, 0)), (12, (D(0.8), 0, D(1.2))), (24, (D(-0.6), 0, D(-0.8))), (hit, (D(-0.3), 0, D(-0.4))),
          (hit + 3, (D(-6.5), 0, D(-4.0))), (hit + 8, (D(3.0), 0, D(1.8))), (hit + 14, (D(-1.3), 0, D(-0.7))),
          (hit + 21, (D(0.5), 0, D(0.2))), (60, (0, 0, 0))]
    blk = key_poses(arm, clip, {('branch.001', 'rotation_euler'): b1})
    spl = spline_pass(arm, blk, clip, eases={('branch.001', hit): ('EXPO', 'EASE_OUT')})
    act = polish_action(arm, spl, clip)
    target = Vector((-1.25, -0.03, 2.8))
    adir = Vector((0.55, 1.0, -0.12)).normalized()   # from camera-left front, flying into the bird
    kick = adir * 3.2
    wind = lambda f: Vector((0.6 * math.sin(f * 0.21), 0.35 * math.sin(f * 0.13 + 1.0), 0))
    peak = bake_springs(arm, [[dict(bone='canopy', freq=0.9, zeta=0.12, force=wind, impulses={hit + 1: kick * 0.25})],
                              [dict(bone='branch.002', freq=2.6, zeta=0.14, impulses={hit: kick * 0.6})],
                              [dict(bone='bird', freq=3.4, zeta=0.18, impulses={hit: kick})]], mesh_mods=[mod])
    arrow = arrow_object()
    tip = animate_arrow(arrow, arm, 'bird', hit, target, adir, speed=24.0, embed=0.06)
    sc = bpy.context.scene
    sc.frame_set(hit + 6)
    tipw = arrow.matrix_world.translation.copy()
    bird_c = world_bone(arm, 'bird') @ Vector((0, 0.16, 0))
    sc.frame_set(F0)
    metrics = dict(rig='armature root>trunk>canopy; trunk>branch.001>branch.002>bird (+arrow bone-parented to bird)',
                   hit_frame=hit, arrow_embed_m=0.06,
                   arrow_tip_to_bird_centre_m_6f_after_hit=round((tipw - bird_c).length, 3),
                   peak_spring_deg={k: round(v, 1) for k, v in peak.items()},
                   contact='trunk/root fixed to ground (0 slide); arrow stays locked to bird after impact')
    frame = dict(center=(-0.35, 0, 2.3), radius=2.35, view=(0.3, -1.0, 0.16))
    return arm, mesh, clip, metrics, frame, hit + 4


def archery_butt(aid):
    mesh, new = import_asset(aid)
    clip = 'target_arrow_hit'
    bale_mats = {'M_thatch', 'M_terracotta', 'M_palm_leaf', 'M_lacquer_blk'}
    bones = [dict(name='root', head=(0, 0, 0), tail=(0, 0, 0.3)),
             dict(name='stand', head=(0, 0.1, 0), tail=(0, 0.1, 1.72), parent='root'),
             dict(name='bale', head=(0, 0.05, 0.45), tail=(0, 0.05, 1.66), parent='stand')]
    arm = build_armature('RIG_' + aid, bones)

    def weigh(i, co, mat):
        if mat in bale_mats:
            return {'bale': 1.0}
        if mat == 'M_rope':
            return {'bale': 0.5, 'stand': 0.5}
        return {'stand': min(1.0, co.z / 1.2), 'root': max(0.0, 1 - co.z / 1.2)}
    mod = skin(mesh, arm, weigh)
    hit = 23
    # BLOCKING: still, hit, bale rocks back (top +Y), overshoot forward, settle
    # bone points up: local X rot (+) tilts top toward -Y; we want the top pushed away (+Y) => negative
    # the stand stops the bale going back, so the bale only shudders (small rock) and the whole
    # assembly rocks back a little with it (stand leads 1 frame later: overlap)
    bale = [(1, (0, 0, 0)), (hit, (0, 0, 0)), (hit + 2, (D(-2.2), 0, D(0.6))), (hit + 6, (D(1.4), 0, D(-0.4))),
            (hit + 11, (D(-0.6), 0, D(0.15))), (hit + 17, (D(0.2), 0, 0)), (hit + 24, (0, 0, 0)), (60, (0, 0, 0))]
    stand = [(1, (0, 0, 0)), (hit, (0, 0, 0)), (hit + 3, (D(-1.6), 0, 0)), (hit + 8, (D(0.7), 0, 0)),
             (hit + 13, (D(-0.25), 0, 0)), (hit + 19, (0, 0, 0)), (60, (0, 0, 0))]
    blk = key_poses(arm, clip, {('bale', 'rotation_euler'): bale, ('stand', 'rotation_euler'): stand})
    spl = spline_pass(arm, blk, clip, eases={('bale', hit): ('EXPO', 'EASE_OUT'), ('stand', hit): ('EXPO', 'EASE_OUT')})
    act = polish_action(arm, spl, clip)
    # POLISH: high-frequency straw shake layered over the authored rock (offset 1 frame on the stand)
    fcs = {(c.data_path, c.array_index): c for c in fcurves_of(spl)}   # evaluate the clean spline
    for f in range(F0, F1 + 1):
        for bn, amp, lag in (('bale', D(0.7), 0), ('stand', D(0.3), 1)):
            pb = arm.pose.bones[bn]
            base = [fcs[(f'pose.bones["{bn}"].rotation_euler', i)].evaluate(f) for i in range(3)]
            t = (f - hit - lag) / FPS
            pb.rotation_euler = (base[0] + damped(t, amp, 7.5, 0.18), base[1],
                                 base[2] + damped(t, amp * 0.5, 9.0, 0.15, 1.0))
            pb.keyframe_insert('rotation_euler', frame=f, group=bn)
    arrow = arrow_object()
    target = Vector((0.02, -0.215, 1.09))
    adir = Vector((-0.12, 1.0, -0.03)).normalized()
    animate_arrow(arrow, arm, 'bale', hit, target, adir, speed=26.0, embed=0.09, quiver=(D(3.0), 12.0, 0.25))
    sc = bpy.context.scene
    feet = []
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        feet.append(world_bone(arm, 'stand').translation.copy())
    slide = max((a - feet[0]).length for a in feet)
    sc.frame_set(F0)
    metrics = dict(rig='armature root>stand>bale (+arrow bone-parented to bale); stand weights fade to root at ground',
                   hit_frame=hit, arrow_embed_m=0.09, stand_foot_slide_m=round(slide, 4),
                   bale_peak_rock_deg=2.2 + 0.7, stand_peak_rock_deg=1.6 + 0.3,
                   contact='stand feet weighted to static root at z=0 (0 slide); bale pivots on its base edge')
    frame = dict(center=(0, 0.1, 0.9), radius=1.12, view=(0.6, -1.0, 0.3))
    return arm, mesh, clip, metrics, frame, hit + 2


ASSETS = {
    'IPK_Reg_Chhatra_Attendant': chhatra,
    'IPK_Reg_Chhatra_Royal': chhatra,
    'IPK_Reg_Chhatra_Tiered': chhatra,
    'IPK_Reg_Chamara': chamara,
    'IPK_Prop_Dundubhi': dundubhi,
    'IPK_Tgt_Swayamvara_Fish': swayamvara_fish,
    'IPK_Tgt_Bird_Branch': bird_branch,
    'IPK_Tgt_ArcheryButt': archery_butt,
}


# ============================================================================= render
def setup_render(sc, out_frames):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 4
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 1
    sc.render.resolution_x = sc.render.resolution_y = 400
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.join(out_frames, 'f_')
    sc.frame_step = STEP
    sc.frame_end = R1
    sc.render.use_persistent_data = True
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        pass


def run(aid, render=True):
    t0 = time.time()
    sc = reset()
    out = os.path.join(OUT_ROOT, aid)
    os.makedirs(out, exist_ok=True)
    arm, mesh, clip, metrics, frame, key_f = ASSETS[aid](aid)
    add_ground_light_cam(**frame)
    sc.frame_set(F0)
    metrics.update(asset=aid, source=GLB_DIR + aid + '.glb', clip=clip,
                   actions=[a.name for a in bpy.data.actions if a.name.startswith(clip)],
                   frames=f'{F0}-{F1} @24fps, rendered 1-49 on twos -> 12fps', build_s=round(time.time() - t0, 1))
    frames_dir = os.path.join(out, 'frames')
    setup_render(sc, frames_dir)
    blend = os.path.join(out, f'{aid}_demo.blend')
    sc.frame_end = F1
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    sc.frame_end = R1
    if render:
        if os.path.isdir(frames_dir):
            shutil.rmtree(frames_dir)
        os.makedirs(frames_dir)
        t1 = time.time()
        bpy.ops.render.render(animation=True)
        metrics['render_s'] = round(time.time() - t1, 1)
        # key still: nearest rendered frame to key_f
        kf = key_f if (key_f - F0) % STEP == 0 else key_f + 1
        shutil.copy(os.path.join(frames_dir, f'f_{kf:04d}.png'), os.path.join(out, f'{aid}_key.png'))
        mp4 = os.path.join(out, f'{aid}_demo.mp4')
        files = sorted(x for x in os.listdir(frames_dir) if x.endswith('.png'))
        lst = os.path.join(frames_dir, 'list.txt')
        with open(lst, 'w') as fh:
            for x in files:
                fh.write(f"file '{os.path.join(frames_dir, x)}'\nduration {1/12:.6f}\n")
            fh.write(f"file '{os.path.join(frames_dir, files[-1])}'\n")
        dt = (f"drawtext=fontfile={FONT}:text='{aid}':x=10:y=h-th-10:fontsize=15:fontcolor=white:"
              f"box=1:boxcolor=black@0.55:boxborderw=5,"
              f"drawtext=fontfile={FONT}:text='{clip}':x=10:y=10:fontsize=12:fontcolor=white@0.85:"
              f"box=1:boxcolor=black@0.4:boxborderw=4")
        subprocess.run(['/usr/bin/ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                        '-vf', dt + ',fps=12,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-threads', '1',
                        '-r', '12', mp4], check=True)
        shutil.rmtree(frames_dir)
    metrics['total_s'] = round(time.time() - t0, 1)
    with open(os.path.join(out, 'metrics.json'), 'w') as fh:
        json.dump(metrics, fh, indent=1, default=str)
    print('METRICS', json.dumps(metrics, default=str))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    render = '--no-render' not in sys.argv
    ids = list(ASSETS) if (not args or args == ['ALL']) else args
    for aid in ids:
        run(aid, render)
