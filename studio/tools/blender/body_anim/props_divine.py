"""Body-animation pass A19, group `props_divine`: chakras, pasha nooses, shankha conches.

Studio process applied (see body_anim_brief.md):
  1. Rig layers  - each prop gets a mechanical armature. Chakra: root > pivot (raised finger) > flight > wobble > spin.
                   Pasha: root (grip) > rope.001..rope.008 bone chain laid along the noose, mesh skinned by position.
                   Shankha: root > carry > vib (breath vibration layer). Rigid parts are bone-parented.
  2. Blocking -> spline -> polish: key poses are authored first and saved as a stepped `<clip>_blocking` action
     (CONSTANT, fake user); the working action is then splined (Bezier, auto-clamped, slow-in/out) and the polish
     layers (spin integration, wobble, vibration, chain overlap, settles) are baked to keys on their own bones.
  3. Weight/contact - anticipation dips before throws/lifts, eased catches, damped settles; pivot/ground contact and
     slide are measured from the evaluated rig and written to <asset>_metrics.json.
  4. Secondary     - chakra wobble, finger give on catch, rope overlap (offset sine + decay down the chain),
                     conch breath vibration and settle.
  5. Demo          - 400x400 Cycles (threads=1, 8 spp, denoise), rendered on twos, 12 fps mp4 with name overlay,
                     key still and .blend with rig + actions.

Run (one asset or several, sequentially):
  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_divine.py IPK_Wpn_Chakra_Sudarshana ...
  python3 -I .../props_divine.py ALL          # every animated asset of the group
  add --norender to build rig/actions/.blend only.
"""
import bpy, sys, os, math, json, time, subprocess, shutil
from mathutils import Vector, Matrix, Euler, Quaternion

GLB = '/home/claude/mahabharat/studio/assets/india_pack/props_weapons/glb/'
OUT = '/mnt/project-files/body-anim/props_divine/'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FPS, NF = 24, 60          # 2.5 s clips
CHAKRA = ['IPK_Wpn_Chakra_Sudarshana', 'IPK_Wpn_Chakram_Ring', 'IPK_Wpn_Chakra_Battle']
PASHA = ['IPK_Wpn_Pasha_Divine', 'IPK_Wpn_Pasha_Rope']
SHANKHA = ['IPK_Shankha_Panchajanya', 'IPK_Shankha_Anantavijaya', 'IPK_Shankha_Paundra',
           'IPK_Shankha_Dakshinavarti', 'IPK_Shankha_Manipushpaka', 'IPK_Shankha_Sughosha', 'IPK_Shankha_Temple',
           'IPK_Shankha_Devadatta']
STATIC = ['IPK_Shankha_Stand_Kurma', 'IPK_Shankha_Stand_Cushion']


# ---------------------------------------------------------------- helpers
def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def fcurves(obj):
    from bpy_extras import anim_utils
    ad = obj.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []


def new_scene(asset):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
    bpy.ops.import_scene.gltf(filepath=GLB + asset + '.glb')
    mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    mesh.name = asset
    return sc, mesh


def make_armature(name, bones):
    """bones: list of (name, head, tail, parent). Tails along +Y/+X so local axes are predictable."""
    arm_d = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_d)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        eb = arm_d.edit_bones.new(n); eb.head = h; eb.tail = t; eb.roll = 0
        if p: eb.parent = arm_d.edit_bones[p]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.show_in_front = True
    return arm


def bone_parent(obj, arm, bone):
    mw = obj.matrix_world.copy()
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def key(pb, f, loc=None, rot=None):
    if loc is not None:
        pb.location = loc; pb.keyframe_insert('location', frame=f)
    if rot is not None:
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = rot; pb.keyframe_insert('rotation_euler', frame=f)


def stepped_then_spline(arm, clip):
    """Save the key-pose pass as a stepped blocking action, then spline the working action."""
    act = arm.animation_data.action
    act.name = clip
    blk = act.copy(); blk.name = clip + '_blocking'; blk.use_fake_user = True
    from bpy_extras import anim_utils
    for a, mode in ((blk, 'CONSTANT'), (act, 'BEZIER')):
        cb = anim_utils.action_get_channelbag_for_slot(a, arm.animation_data.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = mode
                if mode == 'BEZIER':
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            fc.update()
    act.use_fake_user = True


def set_linear(arm, bone_names):
    for fc in fcurves(arm):
        if any('"%s"' % b in fc.data_path for b in bone_names):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def bone_world(arm, b, which='head'):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.head if which == 'head' else pb.tail)


# ---------------------------------------------------------------- CHAKRA
def build_chakra(asset):
    sc, mesh = new_scene(asset)
    r = max(mesh.dimensions.x, mesh.dimensions.z) / 2
    zc = 2.4 * r                                    # fingertip height
    # finger stand-in (raised index finger pivot) - simple skin-tone capsule on a gold post
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=zc, location=(0, 0, zc / 2))
    finger = bpy.context.object; finger.name = 'finger_pivot_proxy'
    m = bpy.data.materials.new('M_finger'); m.diffuse_color = (0.55, 0.36, 0.26, 1)
    m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.36, 0.26, 1)
    finger.data.materials.append(m)
    mesh.location = (0, 0, zc)
    arm = make_armature(asset + '_rig', [
        ('root', (0, 0, 0), (0, 0.08, 0), None),
        ('pivot', (0, 0, zc), (0, 0.06, zc), 'root'),       # fingertip
        ('flight', (0, 0, zc), (0, 0.06, zc), 'pivot'),     # throw path (key poses, splined)
        ('wobble', (0, 0, zc), (0, 0.05, zc), 'flight'),    # polish: precession wobble
        ('spin', (0, 0, zc), (0, 0.04, zc), 'wobble'),      # disc spin about its normal (world Y)
    ])
    bpy.context.view_layer.update()
    bone_parent(mesh, arm, 'spin')
    bone_parent(finger, arm, 'pivot')    # finger dips with the pivot on the catch
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    arm.animation_data_create()
    # ---- timing (frames)
    REL, CATCH = 22, 50
    A, B, C = 5.0 * r, 1.6 * r, 1.3 * r
    def loop(t):
        return Vector((-A * (1 - math.cos(2 * math.pi * t)) / 2, B * math.sin(2 * math.pi * t),
                       C * math.sin(math.pi * t)))
    # BLOCKING key poses: flight path (rest, anticipation pull-back, 5 arc points, catch, settle)
    key(pb['flight'], 1, loc=(0, 0, 0)); key(pb['flight'], 16, loc=(0, 0, 0))
    key(pb['flight'], 19, loc=(0.25 * r, 0, -0.05 * r))          # anticipation: draw back toward the hand
    for i, t in enumerate([0.0, 0.2, 0.4, 0.6, 0.8, 1.0]):
        f = REL + round(t * (CATCH - REL))
        key(pb['flight'], f, loc=loop(t) if t > 0 else (0, 0, 0))
    key(pb['flight'], NF, loc=(0, 0, 0))
    stepped_then_spline(arm, 'chakra_spin_throw_return')
    # POLISH layers baked per frame
    ang = 0.0; spins = {}
    for f in range(1, NF + 1):
        if f < 6:   w = 0.02
        elif f < REL: w = 0.02 + (0.55 - 0.02) * smooth((f - 6) / (REL - 6)) ** 1.5   # spin-up (rad/frame)
        elif f < CATCH: w = 0.95                                                      # fast spin in flight
        else: w = 0.95 * math.exp(-(f - CATCH) / 7.0) + 0.25                          # catch: keep spinning, slower
        ang += w; spins[f] = ang
        key(pb['spin'], f, rot=(0, -ang, 0))
        # wobble: precession during flight, a small tremor during spin-up, decays after catch
        if REL <= f <= CATCH:
            env = math.sin(math.pi * (f - REL) / (CATCH - REL))
            wx, wz = 0.12 * env * math.sin(0.7 * f), 0.12 * env * math.cos(0.7 * f)
        elif f > CATCH:
            d = math.exp(-(f - CATCH) / 3.0); wx, wz = 0.05 * d * math.sin(1.3 * f), 0.0
        else:
            e = smooth((f - 6) / (REL - 6)) if f > 6 else 0; wx, wz = 0.02 * e * math.sin(1.1 * f), 0.02 * e * math.cos(1.1 * f)
        key(pb['wobble'], f, rot=(wx, 0, wz))
        # pivot: finger lifts slightly into the release, gives on the catch then damped settle
        if f < 16: dz = 0.0
        elif f <= REL: dz = 0.03 * r * smooth((f - 16) / (REL - 16)) - 0.06 * r * smooth((f - 19) / 3.0) * (f >= 19)
        elif f < CATCH: dz = -0.03 * r * math.exp(-(f - REL) / 3.0)
        else:
            t = f - CATCH; dz = -0.12 * r * math.exp(-t / 3.5) * math.cos(0.9 * t)
        key(pb['pivot'], f, loc=(0, 0, dz))
    set_linear(arm, ['spin', 'wobble', 'pivot'])
    # contact metric: disc centre vs fingertip whenever the disc should sit on the finger
    errs = []
    for f in list(range(1, 17)) + list(range(CATCH, NF + 1)):
        sc.frame_set(f)
        errs.append((bone_world(arm, 'spin') - bone_world(arm, 'pivot')).length)
    metrics = {'rig': 'armature root>pivot>flight>wobble>spin, rigid disc bone-parented to spin',
               'clip': 'chakra_spin_throw_return', 'release_frame': REL, 'catch_frame': CATCH,
               'pivot_contact_error_max_m': round(max(errs), 5),
               'spin_revs_total': round(spins[NF] / (2 * math.pi), 2),
               'secondary': 'wobble precession, finger give + damped settle on catch'}
    return sc, arm, [mesh, finger], metrics, 34


# ---------------------------------------------------------------- PASHA (noose)
def build_pasha(asset):
    sc, mesh = new_scene(asset)
    N = 8
    x0, x1 = 0.0, 0.71                 # grip at the small hand loop (x~0), noose loop runs out to x=0.71
    H = 0.85                           # hand height while whirling
    names = ['root'] + ['rope.%03d' % (i + 1) for i in range(N)]
    bones = [('root', (x0, 0, 0.02), (x0 + 0.03, 0, 0.02), None)]
    seg = (x1 - x0) / N
    for i in range(N):
        bones.append((names[i + 1], (x0 + i * seg, 0, 0.02), (x0 + (i + 1) * seg, 0, 0.02), names[i]))
    arm = make_armature(asset + '_rig', bones)
    # skin: weights by position along the chain (linear blend between neighbouring bones)
    for n in names: mesh.vertex_groups.new(name=n)
    vg = {n: mesh.vertex_groups[n] for n in names}
    for v in mesh.data.vertices:
        s = (v.co.x - x0) / seg
        if s <= 0: vg['root'].add([v.index], 1.0, 'REPLACE'); continue
        s = min(s, N - 1e-4)
        i = int(s); fr = s - i
        # bone i+1 covers segment i; blend centred on segment
        c = s - 0.5
        if c < 0:
            vg[names[1]].add([v.index], 0.5 + s, 'REPLACE'); vg['root'].add([v.index], 0.5 - s, 'REPLACE')
        else:
            j = int(c); fj = c - j
            a = names[1 + j]; b = names[min(N, 2 + j)]
            vg[a].add([v.index], 1 - fj, 'REPLACE')
            if b != a: vg[b].add([v.index], fj, 'ADD')
    mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    mesh.parent = arm
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    arm.animation_data_create()
    # bones point +X: local Y = world X, local X = world -Y, local Z = world Z (roll 0) -> verify via matrix
    R = arm.data.bones['root'].matrix_local.to_3x3()
    inv = R.inverted()
    Zl = inv @ Vector((0, 0, 1))      # local axis equivalent of world up (yaw)
    Hl = inv @ Vector((0, 1, 0))      # local axis equivalent of world Y (droop/pitch about Y)
    def rot_about(axis_l, a1, axis_l2=None, a2=0.0):
        q = Quaternion(axis_l, a1)
        if axis_l2 is not None: q = q @ Quaternion(axis_l2, a2)
        return q.to_euler('XYZ')
    def loc_world(d): return inv @ Vector(d)
    # BLOCKING: root = the hand. rest, anticipation, lift, whirl (2 turns), wind-up, throw, follow-through, hold
    REL = 44
    keys = [  # frame, world loc of grip, yaw (rad), pitch about Y (rad, + tips rope down)
        (1, (0, 0, 0), 0.0, 0.0),
        (5, (0, 0, -0.005), 0.0, 0.0),              # anticipation press
        (8, (0, 0, 0.3), 0.1, 0.36),                 # grip rises first, noose drags then leaves the ground
        (13, (0, 0, H), 0.35, 0.8),                  # lifted, rope hanging
        (20, (0, 0, H), 1.0 * math.pi, 0.45),        # whirl speeds up, rope rises toward horizontal
        (28, (0, 0, H), 2.4 * math.pi, 0.15),
        (36, (0, 0, H), 3.9 * math.pi, 0.12),
        (41, (0.02, 0.03, H + 0.04), 4.6 * math.pi, 0.0),   # wind-up
        (REL, (-0.08, -0.1, H - 0.02), 5.0 * math.pi + 0.5, -0.15),  # throw out toward camera-left
        (52, (-0.12, -0.14, H - 0.06), 5.0 * math.pi + 0.6, 0.3),    # follow-through, rope drops
        (NF, (-0.12, -0.14, H - 0.08), 5.0 * math.pi + 0.6, 0.45),
    ]
    for f, l, yaw, pit in keys:
        key(pb['root'], f, loc=loc_world(l), rot=rot_about(Zl, yaw, Hl, pit))
    stepped_then_spline(arm, 'pasha_lasso_whirl_throw')
    # POLISH: chain overlap. Each link lags the hand's yaw velocity (trail), droops with gravity vs speed,
    # and the throw sends a travelling wave down the chain (offset sine + decay).
    yaw_curve = [fc for fc in fcurves(arm) if fc.data_path.endswith('rotation_euler') and '"root"' in fc.data_path]
    def root_yaw(f):
        sc.frame_set(f); bpy.context.view_layer.update()
        m = arm.pose.bones['root'].matrix.to_3x3() @ inv
        return m.to_euler('XYZ').z
    yaws = [root_yaw(f) for f in range(1, NF + 1)]
    vel = [0.0] + [math.atan2(math.sin(yaws[i] - yaws[i - 1]), math.cos(yaws[i] - yaws[i - 1])) for i in range(1, NF)]
    sm = 0.0; vs = []
    for v in vel: sm += 0.35 * (v - sm); vs.append(sm)      # smoothed angular speed (rad/frame)
    for f in range(1, NF + 1):
        w = vs[f - 1]
        for i in range(N):
            k = (i + 1) / N
            trail = -0.55 * w * k                                   # links lag behind the spin
            droop = 0.06 * max(0.0, 1.0 - abs(w) / 0.5) * k        # slack links sag when slow
            if f >= REL:
                t = f - REL
                wave = 0.35 * math.exp(-t / 6.0) * math.sin(0.8 * t - 1.1 * i)   # overlap down the chain
            else:
                wave = 0.04 * math.sin(0.5 * f - 0.9 * i) * min(1.0, abs(w) / 0.4)
            if f < 13: trail = wave = droop = 0.0
            key(pb[names[i + 1]], f, rot=rot_about(Zl, trail + wave, Hl, droop))
    set_linear(arm, names[1:])
    # contact metrics: grip slide while resting (f1-5), rope penetration below ground over the clip
    sc.frame_set(1); g0 = bone_world(arm, 'root')
    slide = 0.0
    for f in range(1, 4):
        sc.frame_set(f); dv = bone_world(arm, 'root') - g0; slide = max(slide, dv.xy.length)
    minz = 9.0
    for f in range(1, NF + 1, 2):
        sc.frame_set(f)
        for n in names[1:]: minz = min(minz, bone_world(arm, n, 'tail').z)
    metrics = {'rig': 'armature root(grip) + 8-bone chain rope.001-008 along the noose, mesh skinned by position '
                      '(GLB is one fused mesh of 200+ strand pieces; chain skinning instead of separation)',
               'clip': 'pasha_lasso_whirl_throw', 'release_frame': REL,
               'grip_slide_at_rest_m': round(slide, 5), 'rope_chain_min_z_m': round(minz, 4),
               'secondary': 'chain trail proportional to whirl speed, gravity droop, post-throw travelling wave'}
    return sc, arm, [mesh], metrics, 30


# ---------------------------------------------------------------- SHANKHA
def build_shankha(asset):
    sc, mesh = new_scene(asset)
    me = mesh.data
    xs = [v.co.x for v in me.vertices]; xmin, xmax = min(xs), max(xs); L = xmax - xmin
    def end_width(lo, hi):
        ys = [v.co.y for v in me.vertices if lo <= v.co.x <= hi]
        return (max(ys) - min(ys)) if ys else 1
    # narrow tip end = siphonal canal; the opposite (capped spire) end is the mouthpiece raised to the lips
    apex_sign = -1 if end_width(xmin, xmin + 0.15 * L) < end_width(xmax - 0.15 * L, xmax) else 1
    zc = mesh.dimensions.z / 2
    arm = make_armature(asset + '_rig', [
        ('root', (0, 0, 0), (0, 0.06, 0), None),
        ('carry', (0, 0, zc), (0, 0.06, zc), 'root'),   # hand carry (key poses, splined)
        ('vib', (0, 0, zc), (0, 0.04, zc), 'carry'),    # polish: breath vibration + settles
    ])
    bone_parent(mesh, arm, 'vib')
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    arm.animation_data_create()
    # lips position: raised, apex (mouthpiece) tilted up toward a mouth at about 2.6 x length above ground
    Hs = 1.3 * L
    tilt = 0.55 * apex_sign            # rotation about world Y raising the mouthpiece (spire) end
    yaw = -0.5                         # turn to 3/4 so the bell faces camera-right
    def kf(f, loc, rot): key(pb['carry'], f, loc=loc, rot=rot)
    kf(1, (0, 0, 0), (0, 0, 0))
    kf(6, (0, 0, 0), (0, 0, 0))
    kf(9, (0, 0, -0.004), (0, -0.05 * apex_sign, 0))                 # anticipation: press / rock back
    kf(15, (0.05 * L, 0, 0.6 * Hs), (0.05, tilt * 0.6, yaw * 0.5))   # lift on an arc
    kf(21, (0.12 * L, 0.02, Hs + 0.03 * L), (0.0, tilt * 1.08, yaw))  # overshoot
    kf(25, (0.12 * L, 0.02, Hs), (0.0, tilt, yaw))                    # at the lips
    kf(44, (0.12 * L, 0.03, Hs - 0.01 * L), (0.0, tilt * 0.97, yaw))  # moving hold through the breath
    kf(52, (0.06 * L, 0.01, 0.45 * Hs), (0.03, tilt * 0.4, yaw * 0.4))  # lower on an arc
    kf(57, (0, 0, 0), (0, 0, 0))                                      # contact (ease-in)
    kf(NF, (0, 0, 0), (0, 0, 0))
    stepped_then_spline(arm, 'shankha_raise_blow_lower')
    # POLISH: breath swell + fine vibration on 'vib', plus settle rock on landing
    import random
    rnd = random.Random(7)
    for f in range(1, NF + 1):
        loc = [0.0, 0.0, 0.0]; rot = [0.0, 0.0, 0.0]
        if 26 <= f <= 46:
            t = (f - 26) / 20.0
            env = math.sin(math.pi * t) ** 0.6
            swell = 0.012 * L * math.sin(math.pi * t)                       # breath pushes the shell forward
            loc = [swell * apex_sign * -1, 0, 0.003 * L * math.sin(2 * math.pi * t)]
            amp = 0.006 * env                                                # ~0.35 deg tremor
            rot = [amp * math.sin(2.7 * f) + amp * 0.5 * (rnd.random() - .5),
                   amp * math.sin(3.3 * f + 1),
                   amp * 0.6 * math.cos(2.9 * f)]
            loc[1] += 0.0008 * L * math.sin(3.1 * f)
        elif f >= 57:
            d = f - 57
            rot = [0, 0.04 * apex_sign * math.exp(-d / 1.5) * math.cos(1.6 * d), 0]   # settle rock
        key(pb['vib'], f, loc=loc, rot=rot)
    set_linear(arm, ['vib'])
    # contact metrics
    def low_z():
        bpy.context.view_layer.update()
        mw = mesh.matrix_world
        return min((mw @ v.co).z for v in list(me.vertices)[::7])
    sc.frame_set(1); c1 = mesh.matrix_world.translation.copy(); z1 = low_z()
    sc.frame_set(NF); c2 = mesh.matrix_world.translation.copy(); z2 = low_z()
    sc.frame_set(58); z58 = low_z()
    metrics = {'rig': 'armature root>carry>vib, rigid shell bone-parented to vib (no separate tassels in the GLB: '
                      'decorations are fused into the single mesh, so no tassel secondary)',
               'clip': 'shankha_raise_blow_lower', 'mouthpiece_end_raised': '+X' if apex_sign < 0 else '-X',
               'rest_slide_start_vs_end_m': round((c2 - c1).length, 5),
               'ground_contact_lowest_z_start_end_m': [round(z1, 4), round(z2, 4)],
               'settle_rock_lowest_z_f58_m': round(z58, 4),
               'secondary': 'breath swell + ~0.35 deg tremor, landing rock settle'}
    return sc, arm, [mesh], metrics, 36


# ---------------------------------------------------------------- stage, camera, render
def stage(sc, arm, objs):
    # frame the whole action: sample mesh bbox corners (or bones) across the clip
    pts = []
    for f in range(1, NF + 1, 3):
        sc.frame_set(f)
        for o in objs:
            if o.name == 'finger_pivot_proxy': continue
            if any(m.type == 'ARMATURE' for m in o.modifiers):
                for b in arm.pose.bones:
                    for p in (b.head, b.tail):
                        w = arm.matrix_world @ p
                        pts += [w + Vector((dx, dy, dz)) for dx in (-.18, .18) for dy in (-.18, .18) for dz in (-.03, .03)]
            else:
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    pts.append(Vector((0, 0, 0)))
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (mn + mx) / 2; R = (mx - mn).length / 2
    sc.frame_set(1)
    # ground
    bpy.ops.mesh.primitive_plane_add(size=40 * max(R, 0.3), location=(0, 0, 0))
    g = bpy.context.object; gm = bpy.data.materials.new('M_ground'); gm.use_nodes = True
    bs = gm.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.32, 0.31, 0.3, 1); bs.inputs['Roughness'].default_value = 0.7
    g.data.materials.append(gm)
    # camera (35 mm-ish, 3/4 front, slightly high)
    cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 40
    cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    fov = 2 * math.atan(36 / 2 / cam_d.lens)
    dist = R / math.sin(fov / 2) * 0.8
    d = Vector((0.45, -1.0, 0.33)).normalized()
    cam.location = c + d * dist
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam_d.clip_start = 0.01; cam_d.clip_end = dist * 10
    # 3-point light (suns: scale independent)
    for n, e, rot, col in (('key', 3.2, (math.radians(50), 0, math.radians(-35)), (1, .95, .88)),
                           ('fill', 0.9, (math.radians(65), 0, math.radians(60)), (.85, .9, 1)),
                           ('rim', 2.6, (math.radians(-60), 0, math.radians(170)), (1, 1, 1))):
        ld = bpy.data.lights.new(n, 'SUN'); ld.energy = e; ld.color = col; ld.angle = math.radians(4)
        lo = bpy.data.objects.new(n, ld); lo.rotation_euler = rot; sc.collection.objects.link(lo)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.055, 0.065, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
    r = sc.render
    r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.use_adaptive_sampling = True
    r.threads_mode = 'FIXED'; r.threads = 1
    r.resolution_x = r.resolution_y = 400; r.resolution_percentage = 100
    r.use_persistent_data = True
    r.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    return R


def render(sc, asset, outdir, key_frame):
    fdir = os.path.join(outdir, 'frames'); os.makedirs(fdir, exist_ok=True)
    t0 = time.time(); idx = 0
    for f in range(1, NF + 1, 2):        # on twos -> 12 fps playback
        sc.frame_set(f); idx += 1
        sc.render.filepath = os.path.join(fdir, 'f_%04d.png' % idx)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError:
            sc.cycles.use_denoising = False; bpy.ops.render.render(write_still=True)
        if f in (key_frame, key_frame + 1):
            shutil.copy(sc.render.filepath, os.path.join(outdir, asset + '_key.png'))
    rt = time.time() - t0
    mp4 = os.path.join(outdir, asset + '_demo.mp4')
    font = FONT if os.path.exists(FONT) else '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
    vf = ("drawtext=fontfile=%s:text='%s':x=10:y=h-th-10:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=5"
          % (font, asset))
    subprocess.run(['/usr/bin/ffmpeg', '-y', '-loglevel', 'error', '-framerate', '12', '-i',
                    os.path.join(fdir, 'f_%04d.png'), '-vf', vf, '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '20', '-threads', '1', mp4], check=True)
    shutil.rmtree(fdir, ignore_errors=True)
    return rt


def run(asset, do_render=True):
    t0 = time.time()
    if asset in CHAKRA: sc, arm, objs, metrics, kf = build_chakra(asset)
    elif asset in PASHA: sc, arm, objs, metrics, kf = build_pasha(asset)
    elif asset in SHANKHA: sc, arm, objs, metrics, kf = build_shankha(asset)
    else: raise SystemExit('not an animated asset of this group: ' + asset)
    outdir = os.path.join(OUT, asset); os.makedirs(outdir, exist_ok=True)
    stage(sc, arm, objs)
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, asset + '_demo.blend'), compress=True)
    metrics['actions'] = sorted(a.name for a in bpy.data.actions)
    metrics['source'] = GLB + asset + '.glb'
    if do_render: metrics['render_seconds'] = round(render(sc, asset, outdir, kf), 1)
    metrics['total_seconds'] = round(time.time() - t0, 1)
    with open(os.path.join(outdir, asset + '_metrics.json'), 'w') as fh: json.dump(metrics, fh, indent=1)
    print('DONE', asset, json.dumps(metrics))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args or args == ['ALL']: args = CHAKRA + PASHA + SHANKHA
    for a in args: run(a, '--norender' not in sys.argv)
