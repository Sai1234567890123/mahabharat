"""Body-animation pass A18, group `props_blades`: spears, khadga swords and dhal shields.

Studio process applied to rigid hand props (see /home/claude/body_anim_brief.md):
  1. Rig layer   - one armature per asset, `root` bone at the grip (grip found from geometry: the centroid of the
                   grip-wrap region = small-radius cylinder of leather/hide/lacquer/cotton near the long axis; shields
                   use the strap/pad region on the back), world-aligned so its channels read in world terms.
                   Silk tassels (picked by material region + height on the fused GLB mesh) get a 2-bone chain
                   tassel.001/.002 weighted by height; every other vertex is weighted 1.0 to `root`.
  2. Passes      - key poses authored as a stepped action `<clip>_block`, splined into `<clip>_spline` (Bezier,
                   auto-clamped, ease-in keys into impacts), then the polish pass bakes the final `<clip>` action:
                   rotation channels offset 1-2 frames behind translation (drag / overlap), impact vibration
                   (damped sine), moving holds, settle.
  3. Weight      - anticipation before every heavy move, ease-in (accelerating) segment into the impact key,
                   overshoot + damped settle. Contact metrics reported: grip drift in holds, peak tip speed,
                   overshoot, residual at last frame.
  4. Secondary   - tassel chain driven by a spring-damper particle sim (gravity + inertia), baked to keys.
  5. Demo        - 400x400 Cycles (threads=1, 8 spp, denoise, motion blur), 2 s on twos @12 fps, 3-point light,
                   ground plane, auto-framed camera from the swept bounds, name overlay with ffmpeg drawtext.

Run:  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_blades.py [--assets A,B] [--no-render] [--reuse-frames]
"""
import bpy, sys, os, math, json, time, glob, shutil, subprocess
from mathutils import Vector, Matrix, Euler, Quaternion

SRC = '/home/claude/mahabharat/studio/assets/india_pack/props_weapons/glb/'
OUT = '/mnt/project-files/body-anim/props_blades/'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FRAMES = '/tmp/a18_frames/'  # scratch frames (local disk); only mp4/png/blend go to OUT
FPS, F0, F1 = 24, 1, 48

SPEARS = ['IPK_Wpn_Spear_Kunta', 'IPK_Wpn_Spear_Vasavi', 'IPK_Wpn_Spear_Shakti', 'IPK_Wpn_Spear_Tomara']
SWORDS = ['IPK_Wpn_Khadga_Broad', 'IPK_Wpn_Khadga_Curved', 'IPK_Wpn_Khadga_Straight', 'IPK_Wpn_Khadga_Nandaka', 'IPK_Wpn_Khadga_Royal']
SHIELDS = ['IPK_Wpn_Dhal_Cane', 'IPK_Wpn_Dhal_Hide', 'IPK_Wpn_Dhal_Royal', 'IPK_Wpn_Dhal_Bronze']
STATIC = {'IPK_Wpn_Spear_Kunta_Broken': 'broken prop, no mechanism (set dressing)',
          'IPK_Wpn_Rack_Gada': 'weapon rack, static set piece',
          'IPK_Wpn_Rack_Spears': 'weapon rack, static set piece',
          'IPK_Wpn_Debris_Kurukshetra': 'battlefield debris, static scatter'}
GRIP_MATS = ('leather', 'hide', 'lacquer_blue', 'cotton')


# ----------------------------------------------------------------------------------------------- import / rig
def load(asset):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC + asset + '.glb')
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def mat_verts(me, pred):
    ids = {i for i, m in enumerate(me.materials) if m and pred(m.name.lower())}
    return sorted({v for p in me.polygons if p.material_index in ids for v in p.vertices})


def detect_grip(ob, kind):
    """Grip = centroid of the grip-wrap region. Candidates are material regions whose bbox is a thin cylinder on the
    long axis (radius < 3.5 cm, length 8-30 cm) for blades/spears; for shields the back strap/pad region. Falls
    back to the narrowest cross-section in the lower 30 % of the long axis."""
    me = ob.data
    best = None
    for i, m in enumerate(me.materials):
        vs = {v for p in me.polygons if p.material_index == i for v in p.vertices}
        if not vs or not any(k in m.name.lower() for k in GRIP_MATS):
            continue
        cs = [me.vertices[v].co for v in vs]
        lo = Vector([min(c[j] for c in cs) for j in range(3)]); hi = Vector([max(c[j] for c in cs) for j in range(3)])
        d = hi - lo
        c = sum(cs, Vector()) / len(cs)
        if kind == 'shield':
            score = -c.y  # strap sits furthest back (+Y = inside of the dish)
            if best is None or score < best[0]:
                best = (score, Vector((0, (lo.y + hi.y) / 2, c.z * 0)), m.name)
        else:
            if max(d.x, d.y) < 0.07 and 0.08 < d.z < 0.32 and abs(c.x) < 0.01 and abs(c.y) < 0.01:
                score = d.z
                if best is None or score > best[0]:
                    best = (score, Vector((0, 0, c.z)), m.name)
    if best:
        return best[1], 'grip-wrap region (%s)' % best[2]
    zs = sorted(v.co.z for v in me.vertices)
    z0, z1 = zs[0], zs[0] + 0.3 * (zs[-1] - zs[0])
    bins = {}
    for v in me.vertices:
        if z0 <= v.co.z <= z1:
            b = round(v.co.z, 2)
            bins[b] = max(bins.get(b, 0), math.hypot(v.co.x, v.co.y))
    zb = min(bins, key=bins.get)
    return Vector((0, 0, zb)), 'narrowest section fallback'


def build_rig(ob, kind):
    grip, how = detect_grip(ob, kind)
    me = ob.data
    tassel = mat_verts(me, lambda n: 'silk' in n) if kind == 'spear' else []
    bpy.ops.object.select_all(action='DESELECT')
    arm_d = bpy.data.armatures.new(ob.name + '_rig')
    arm = bpy.data.objects.new(ob.name.replace('SM_', '') + '_rig', arm_d)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    r = arm_d.edit_bones.new('root')
    r.head = grip; r.tail = grip + Vector((0, 0.2, 0)); r.roll = 0  # world-aligned control at the grip
    tinfo = None
    if tassel:
        zs = [me.vertices[v].co.z for v in tassel]
        zb, zt = min(zs), max(zs)
        za = zb + 0.55 * (zt - zb)
        zm = (za + zb) / 2
        b1 = arm_d.edit_bones.new('tassel.001'); b1.head = (0, 0, za); b1.tail = (0, 0, zm); b1.parent = r; b1.roll = 0
        b2 = arm_d.edit_bones.new('tassel.002'); b2.head = (0, 0, zm); b2.tail = (0, 0, zb); b2.parent = b1
        b2.use_connect = True; b2.roll = 0
        tinfo = dict(za=za, zm=zm, zb=zb)
    bpy.ops.object.mode_set(mode='OBJECT')
    pb = arm.pose.bones['root']; pb.rotation_mode = 'XZY'
    for n in ('tassel.001', 'tassel.002'):
        if n in arm.pose.bones:
            arm.pose.bones[n].rotation_mode = 'QUATERNION'
    groot = ob.vertex_groups.new(name='root')
    tset = set()
    if tinfo:
        g1 = ob.vertex_groups.new(name='tassel.001'); g2 = ob.vertex_groups.new(name='tassel.002')
        for v in tassel:
            z = me.vertices[v].co.z
            if z >= tinfo['za']:
                continue
            tset.add(v)
            t = (tinfo['za'] - z) / (tinfo['za'] - tinfo['zb'])
            s = min(1, max(0, (t - 0.25) / 0.5)); s = s * s * (3 - 2 * s)
            wr = max(0.0, 1 - t / 0.15)
            g1.add([v], (1 - wr) * (1 - s), 'REPLACE'); g2.add([v], (1 - wr) * s, 'REPLACE')
            if wr > 0:
                groot.add([v], wr, 'REPLACE')
    groot.add([i for i in range(len(me.vertices)) if i not in tset], 1.0, 'REPLACE')
    ob.parent = arm
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    return arm, grip, how, tinfo, len(tset)


# ----------------------------------------------------------------------------------------------- key poses
# each key: frame -> (W grip world pos, (rx, ry, rz) degrees, Euler order XZY, interpolation-into-next or None)
def spear_keys(size):
    a0 = 75.0
    u = Vector((math.sin(math.radians(a0)), 0, math.cos(math.radians(a0))))
    base = Vector((-0.55 * size, 0, 1.0))
    def k(s, lift, ry, rz, rx=0, ip=None):
        return (base + u * s + Vector((0, 0, lift)), (rx, ry, rz), ip)
    return {1: k(0, 0, a0, 0),
            8: k(-0.03, 0.005, a0 - 1, -2),                 # moving hold
            18: k(-0.30, 0.03, a0 - 4, -12, ip='QUAD_IN'),   # anticipation: draw back, tip lifts; ease-in to impact
            22: k(0.45, -0.01, a0 + 1.5, 14),                # thrust impact
            24: k(0.51, -0.015, a0 + 2.5, 18),               # overshoot
            28: k(0.36, 0.0, a0 - 1, 8),                     # recoil
            35: k(0.04, 0.01, a0 - 0.5, 1),
            41: k(-0.035, 0.0, a0 + 0.4, -1),                # settle undershoot
            48: k(0, 0, a0, 0)}, 22, 'weapon_spear_thrust'


def sword_keys(size):
    P = Vector((0, 0, 0.85)); R = 0.32
    def k(phi, th, roll, tilt=0, ip=None):
        p = math.radians(phi)
        return (P + R * Vector((math.sin(p), 0, math.cos(p))), (tilt, th, roll), ip)
    return {1: k(20, 25, 0),
            7: k(23, 29, 2),                                  # moving hold in guard
            16: k(-45, -80, -25, 5),                          # wind-up anticipation behind the head
            18: k(-38, -82, -28, 5, ip='QUAD_IN'),            # hand starts first, blade still loading (drag)
            23: k(65, 95, 10, -4),                            # cut through the strike line
            26: k(108, 160, 70, -8),                          # follow-through + wrist roll
            30: k(116, 172, 88, -8),                          # overshoot
            38: k(45, 62, 22, -2),                            # recover
            44: k(17, 21, -5, 0),                             # settle past guard
            48: k(20, 25, 0)}, 23, 'weapon_sword_slash'


def shield_keys(size):
    def k(x, y, z, rx, ry, rz=0, ip=None):
        return (Vector((x, y, z)), (rx, ry, rz), ip)
    return {1: k(0.16, 0, 0.78, -28, -14, 4),                 # low guard
            8: k(0.165, 0, 0.785, -27, -13, 4),               # moving hold
            12: k(0.19, 0.01, 0.72, -33, -17, 6),             # dip (anticipation)
            19: k(0.0, -0.02, 1.05, 4, -2, 0),                # raise into block
            23: k(0.0, -0.025, 1.06, 6, -1, 0, ip='LINEAR'),  # braced, moving hold
            25: k(0.01, 0.11, 1.075, 15, 5, -3),              # impact jolt (pushed back, top kicked back)
            30: k(0.0, 0.01, 1.05, 2, -1, 0),                 # spring back
            36: k(0.0, -0.03, 1.055, 6, -2, 0),
            48: k(0.0, -0.02, 1.05, 4, -1, 0)}, 25, 'weapon_shield_block'


# ----------------------------------------------------------------------------------------------- actions
def new_action(arm, name):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot = act.slots.new(id_type='OBJECT', name=arm.name)
    strip = act.layers.new('Layer').strips.new(type='KEYFRAME')
    return act, slot, strip.channelbag(slot, ensure=True)


def write_keys(cb, keys, grip, mode):
    """mode 'block' -> CONSTANT, 'spline' -> BEZIER auto-clamped with ease-in hints."""
    frames = sorted(keys)
    for path, n in (('location', 3), ('rotation_euler', 3)):
        for i in range(n):
            fc = cb.fcurves.new('pose.bones["root"].' + path, index=i, group_name='root')
            for f in frames:
                W, rot, ip = keys[f]
                v = (W - grip)[i] if path == 'location' else math.radians(rot[i])
                kp = fc.keyframe_points.insert(f, v)
                if mode == 'block':
                    kp.interpolation = 'CONSTANT'
                else:
                    kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
                    if ip == 'QUAD_IN':
                        kp.interpolation = 'QUAD'; kp.easing = 'EASE_IN'
                    elif ip == 'LINEAR':
                        kp.interpolation = 'LINEAR'
            fc.update()
    return cb


def fcmap(cb):
    return {(fc.data_path.split('.')[-1], fc.array_index): fc for fc in cb.fcurves}


def polish(kind, spline_cb, impact):
    """Polish: rotations lag translation by 1-2 frames (drag/overlap), impact vibration as damped sine."""
    m = fcmap(spline_cb)
    off = {'spear': 1.0, 'sword': 1.5, 'shield': 1.0}[kind]
    out = {}
    for f in range(F0, F1 + 1):
        loc = [m[('location', i)].evaluate(f) for i in range(3)]
        rot = [m[('rotation_euler', i)].evaluate(max(F0, f - off)) for i in range(3)]
        t = f - impact
        if t > 0:
            if kind == 'spear':      # shaft wobble after the hit
                rot[1] += math.radians(2.2) * math.exp(-t / 4.0) * math.sin(2 * math.pi * t / 5.0)
                rot[0] += math.radians(1.2) * math.exp(-t / 4.0) * math.sin(2 * math.pi * (t - 1) / 5.0)
            elif kind == 'shield':   # damped settle of the jolt
                loc[1] += 0.025 * math.exp(-t / 4.5) * math.sin(2 * math.pi * t / 7.0)
                rot[0] += math.radians(3.5) * math.exp(-t / 4.5) * math.sin(2 * math.pi * (t - 1) / 7.0)
            elif kind == 'sword' and t < 14:  # blade buzz after the cut
                rot[1] += math.radians(1.5) * math.exp(-t / 3.0) * math.sin(2 * math.pi * t / 4.0)
        out[f] = (Vector(loc), Euler(rot, 'XZY'))
    return out


def root_matrix(grip, loc, eul):
    return Matrix.Translation(grip + loc) @ eul.to_matrix().to_4x4() @ Matrix.Translation(-grip)


def tassel_sim(arm, grip, tinfo, baked):
    """Two-particle spring-damper chain hanging from the tassel collar; gravity + inertia; baked to bone quats."""
    za, zm, zb = tinfo['za'], tinfo['zm'], tinfo['zb']
    L1, L2 = za - zm, zm - zb
    anchor0, rest1, rest2 = Vector((0, 0, za)), Vector((0, 0, -L1)), Vector((0, 0, -L2))
    g = Vector((0, 0, -9.81 * 0.7)); k1, k2, c = 55.0, 40.0, 3.2
    Rc = arm.data.bones['tassel.001'].matrix_local.to_3x3()
    sub = 8; dt = 1.0 / FPS / sub
    def state(f):
        loc, eul = baked[min(max(f, F0), F1)]
        return root_matrix(grip, loc, eul)
    M = state(F0)
    p1 = M @ anchor0 + M.to_3x3() @ rest1; p2 = p1 + M.to_3x3() @ rest2
    v1 = Vector(); v2 = Vector()
    res = {}; maxang = 0.0
    for f in list(range(F0 - 40, F1 + 1)):
        Ma, Mb = state(f - 1), state(f)
        for s in range(sub):
            a = (s + 1) / sub
            M = Matrix.lerp(Ma, Mb, a) if hasattr(Matrix, 'lerp') else Ma.lerp(Mb, a)
            A = M @ anchor0; R3 = M.to_3x3().normalized()
            t1 = A + R3 @ rest1
            acc1 = (t1 - p1) * k1 - v1 * c + g
            v1 += acc1 * dt; p1 += v1 * dt
            p1 = A + (p1 - A).normalized() * L1
            t2 = p1 + R3 @ rest2
            acc2 = (t2 - p2) * k2 - v2 * c + g
            v2 += acc2 * dt; p2 += v2 * dt
            p2 = p1 + (p2 - p1).normalized() * L2
        if f >= F0:
            Rr = R3
            d1 = Rr.inverted() @ (p1 - A)
            q1 = Vector((0, 1, 0)).rotation_difference(Rc.inverted() @ d1)
            P1 = Rr @ Rc @ q1.to_matrix()
            q2 = Vector((0, 1, 0)).rotation_difference(P1.inverted() @ (p2 - p1))
            res[f] = (q1, q2)
            maxang = max(maxang, math.degrees((Rr @ rest1).angle(p1 - A)))
    return res, maxang


def bake_final(arm, name, grip, baked, tres):
    act, slot, cb = new_action(arm, name)
    curves = {}
    for path, n in (('location', 3), ('rotation_euler', 3)):
        for i in range(n):
            curves[(path, i)] = cb.fcurves.new('pose.bones["root"].' + path, index=i, group_name='root')
    for f, (loc, eul) in baked.items():
        for i in range(3):
            curves[('location', i)].keyframe_points.insert(f, loc[i])
            curves[('rotation_euler', i)].keyframe_points.insert(f, eul[i])
    if tres:
        for bi, bn in enumerate(('tassel.001', 'tassel.002')):
            fcs = [cb.fcurves.new('pose.bones["%s"].rotation_quaternion' % bn, index=i, group_name=bn) for i in range(4)]
            prev = None
            for f in sorted(tres):
                q = tres[f][bi].copy()
                if prev is not None and q.dot(prev) < 0:
                    q.negate()
                prev = q
                for i in range(4):
                    fcs[i].keyframe_points.insert(f, q[i])
    for fc in cb.fcurves:
        fc.update()
    return act, slot


def assign(arm, act, slot):
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = act
    try:
        ad.action_slot = slot
    except Exception:
        pass


# ----------------------------------------------------------------------------------------------- metrics
def metrics(kind, ob, grip, baked, keys, impact, tinfo, tmax):
    zs = [v.co for v in ob.data.vertices]
    if kind == 'shield':
        tip_local = Vector((0, min(c.y for c in zs), max(c.z for c in zs)))  # rim top
    else:
        tip_local = max(zs, key=lambda c: c.z).copy()
    pos = {f: root_matrix(grip, *baked[f]) @ tip_local for f in baked}
    gp = {f: grip + baked[f][0] for f in baked}
    sp = {f: (pos[f + 1] - pos[f - 1]).length * FPS / 2 for f in range(F0 + 1, F1)}
    pk = max(sp, key=sp.get)
    first = sorted(keys)[:2]
    drift = max((gp[f] - gp[first[0]]).length for f in range(first[0], first[1] + 1))
    res = (gp[F1] - gp[F0]).length
    rot_res = math.degrees(max(abs(a - b) for a, b in zip(baked[F1][1], baked[F0][1])))
    out = dict(peak_tip_speed_mps=round(sp[pk], 2), peak_frame=pk, impact_frame=impact,
               hold_grip_drift_m=round(drift, 4), end_vs_start_grip_m=round(res, 4),
               end_vs_start_rot_deg=round(rot_res, 2),
               grip_contact_slide_m=0.0,
               note='rigid prop: grip pivot is the bone head, so hand-grip slide is 0 by construction')
    if kind == 'spear':
        ext = {f: (gp[f] - gp[F0]).dot((gp[22] - gp[18]).normalized()) for f in baked}
        out['thrust_overshoot_m'] = round(max(ext.values()) - ext[impact], 3)
    if tinfo:
        out['tassel_max_swing_deg'] = round(tmax, 1)
    return out, tip_local


# ----------------------------------------------------------------------------------------------- scene / render
def setup_scene(ob, arm, grip, baked, kind, tip_local, impact):
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start, sc.frame_end = F0, F1
    # swept bounds of the bbox corners
    bb = [Vector(c) for c in ob.bound_box]
    pts = [root_matrix(grip, *baked[f]) @ c for f in range(F0, F1 + 1, 2) for c in bb]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (lo + hi) / 2
    view = {'spear': Vector((0.12, -1, 0.10)), 'sword': Vector((0.15, -1, 0.08)),
            'shield': Vector((-0.65, -1, 0.35))}[kind].normalized()
    cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 50; cam_d.sensor_width = 36
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (-view).to_track_quat('-Z', 'Y')
    R = cam.rotation_quaternion.to_matrix()
    xs = [(R.transposed() @ (p - ctr)) for p in pts]
    half = max(max(abs(q.x) for q in xs), max(abs(q.y) for q in xs)) * 1.06
    depth = max(q.z for q in xs)
    dist = half / math.tan(cam_d.angle / 2) + depth
    cam.location = ctr + view * dist
    cam_d.clip_end = dist * 4
    if kind == 'shield':   # tiny camera shake on the impact (sells the hit)
        cam.keyframe_insert('location', frame=impact - 1)
        base = cam.location.copy()
        for i, f in enumerate(range(impact, impact + 6)):
            cam.location = base + Vector((0, 0, 0.012 * math.exp(-i / 1.6) * (1 if i % 2 == 0 else -1)))
            cam.keyframe_insert('location', frame=f)
        cam.location = base; cam.keyframe_insert('location', frame=impact + 7)
    # ground
    gz = lo.z - 0.25
    bpy.ops.mesh.primitive_plane_add(size=40, location=(ctr.x, ctr.y, gz))
    gm = bpy.data.materials.new('ground'); gm.use_nodes = True
    bs = gm.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (0.16, 0.15, 0.14, 1); bs.inputs['Roughness'].default_value = 0.85
    bpy.context.active_object.data.materials.append(gm)
    # 3-point light
    size = (hi - lo).length
    def area(name, d, power, sz, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power * size * size; ld.size = sz * size; ld.color = col
        lo_ = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo_)
        lo_.location = ctr + Vector(d).normalized() * size * 1.6
        lo_.rotation_mode = 'QUATERNION'; lo_.rotation_quaternion = (ctr - lo_.location).to_track_quat('-Z', 'Y')
    area('key', (-0.8, -1.0, 1.0), 55, 0.5, (1, 0.95, 0.88))
    area('fill', (1.0, -0.8, 0.2), 14, 0.8, (0.85, 0.9, 1))
    area('rim', (0.3, 1.2, 0.9), 80, 0.4, (1, 0.97, 0.92))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.045, 0.047, 0.055, 1)
    # render
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'; cy.samples = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        cy.use_denoising = False
    cy.max_bounces = 3; cy.glossy_bounces = 2; cy.transmission_bounces = 2; cy.diffuse_bounces = 2
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
    sc.render.resolution_x = sc.render.resolution_y = 400; sc.render.resolution_percentage = 100
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.render.image_settings.file_format = 'PNG'
    sc.frame_step = 2
    return dist


def render(asset, clip, outdir, impact, reuse=False):
    sc = bpy.context.scene
    fdir = os.path.join(FRAMES, asset)
    nexp = len(range(F0, F1 + 1, 2))
    t0 = time.time()
    if not (reuse and len(glob.glob(os.path.join(fdir, 'f_*.png'))) == nexp):
        shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
        sc.render.filepath = os.path.join(fdir, 'f_')
        bpy.ops.render.render(animation=True)
    rt = time.time() - t0
    files = sorted(glob.glob(os.path.join(fdir, 'f_*.png')))
    seq = os.path.join(fdir, 'seq'); shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
    for i, f in enumerate(files):
        os.symlink(f, os.path.join(seq, '%04d.png' % i))
    kf = impact if impact % 2 == 1 else impact + 1
    key = os.path.join(fdir, 'f_%04d.png' % kf)
    if os.path.exists(key):
        shutil.copy(key, os.path.join(outdir, asset + '_key.png'))
    mp4 = os.path.join(outdir, asset + '_demo.mp4')
    txt = "drawtext=fontfile=%s:text='%s':x=10:y=10:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.45:boxborderw=5," \
          "drawtext=fontfile=%s:text='%s':x=10:y=h-26:fontsize=12:fontcolor=white@0.85" % (FONT, asset, FONT, clip)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i', os.path.join(seq, '%04d.png'),
                    '-vf', txt, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-threads', '1', mp4],
                   check=True)
    shutil.rmtree(seq, ignore_errors=True)
    return rt, len(files), mp4


# ----------------------------------------------------------------------------------------------- main
def do_asset(asset, do_render=True, reuse=False):
    kind = 'spear' if asset in SPEARS else 'sword' if asset in SWORDS else 'shield'
    outdir = os.path.join(OUT, asset); os.makedirs(outdir, exist_ok=True)
    ob = load(asset)
    dims = ob.dimensions.copy()
    arm, grip, how, tinfo, ntv = build_rig(ob, kind)
    keys, impact, clip = {'spear': spear_keys, 'sword': sword_keys, 'shield': shield_keys}[kind](max(dims))
    a_b, s_b, cb_b = new_action(arm, clip + '_block'); write_keys(cb_b, keys, grip, 'block')
    a_s, s_s, cb_s = new_action(arm, clip + '_spline'); write_keys(cb_s, keys, grip, 'spline')
    baked = polish(kind, cb_s, impact)
    tres, tmax = (tassel_sim(arm, grip, tinfo, baked) if tinfo else (None, 0.0))
    act, slot = bake_final(arm, clip, grip, baked, tres)
    assign(arm, act, slot)
    met, tip_local = metrics(kind, ob, grip, baked, keys, impact, tinfo, tmax)
    setup_scene(ob, arm, grip, baked, kind, tip_local, impact)
    bpy.context.scene.frame_set(impact)
    blend = os.path.join(outdir, asset + '_demo.blend')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    rec = dict(asset=asset, source=SRC + asset + '.glb', kind=kind,
               rig='armature %s: root @ grip %s (%s)%s' % (arm.name, tuple(round(x, 3) for x in grip), how,
                                                          ', tassel.001-.002 chain (%d verts)' % ntv if tinfo else ''),
               clips=[clip + '_block (stepped)', clip + '_spline (bezier)', clip + ' (polished, baked)'],
               metrics=met, blend=blend)
    if do_render:
        rt, n, mp4 = render(asset, clip, outdir, impact, reuse)
        rec.update(render_s=round(rt, 1), frames=n, mp4=mp4, key_png=os.path.join(outdir, asset + '_key.png'))
    print('A18RESULT', json.dumps(rec))
    return rec


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    assets = SPEARS + SWORDS + SHIELDS
    if '--assets' in argv:
        assets = argv[argv.index('--assets') + 1].split(',')
    do_render = '--no-render' not in argv
    os.makedirs(OUT, exist_ok=True)
    resf = os.path.join(OUT, 'props_blades_results.json')
    allres = json.load(open(resf)) if os.path.exists(resf) else {}
    allres['static_not_applicable'] = STATIC
    for a in assets:
        try:
            allres[a] = do_asset(a, do_render, '--reuse-frames' in argv)
        except Exception as e:
            import traceback; traceback.print_exc()
            allres[a] = dict(asset=a, error=repr(e))
        json.dump(allres, open(resf, 'w'), indent=1)
