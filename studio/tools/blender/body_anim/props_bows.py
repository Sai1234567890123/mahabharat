"""Body-animation pass A16, group `props_bows`: mechanical rigs + motion demos for the India-pack bows and arrows.

Studio process applied (see body_anim_brief.md):
  1. Rig layers. Bows: armature with `root` at the grip, a 2-bone chain per limb (limb_upper, limb_upper.001,
     limb_lower, limb_lower.001) bending toward the string on draw, a `nock` control, and the string rebuilt as a
     tube driven by 2 bones (string_upper / string_lower) whose heads ride the limb tips and which STRETCH_TO the
     nock -> the string stays attached to both tips and forms a V at full draw. The GLB's own fused string faces are
     removed and replaced by that tube (same material). Arrows: `root` at the point (contact pivot), a 3-bone
     shaft chain (shaft.001..003) toward the nock/fletching, smooth weights along the shaft.
  2. Blocking -> spline -> polish. Key poses are first written to a stepped action (`*_blocking`, CONSTANT keys,
     kept with a fake user), then the final action is splined (eased in-betweens, Bezier keys) and polished:
     moving hold with tremble at full draw, overlapping 1-2 frame offsets (limbs lag the string, shaft bones lag
     each other), follow-through and settle.
  3. Weight and contact. Bow: anticipation (small pre-load) before the draw, slow-in to full draw (heavier at the
     end), snap release. String/limb-tip contact and the arrow's stuck tip are measured and printed.
  4. Secondary motion. String vibration and limb recoil as damped oscillations baked to keys, hand-shock on the
     grip. Arrow: archer's-paradox S-flex (2nd bending mode) + fishtail decaying in flight, fletching spin about
     the shaft axis, damped cantilever whip about the buried tip after the ground stick.
  5. Demo: 3-point light, neutral ground, framed camera (arrows: lagged follow camera), Cycles 1 thread,
     rendered on twos, 12 fps mp4 with the asset id burned in by ffmpeg drawtext, plus key still and .blend.

Run (one asset at a time is fine):
  python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_bows.py [--assets A,B] [--no-render]
         [--samples 8] [--step 2] [--reuse-frames]
  Bows get their own render; arrows get their own rig/.blend/metrics and one shared volley render
  (IPK_Wpn_Arrow_SharedVolley) whose mp4 + key still are copied into every arrow folder.
"""
import bpy, bmesh, math, os, sys, time, shutil, subprocess, json
from mathutils import Vector, Matrix, Quaternion

GLB = '/home/claude/mahabharat/studio/assets/india_pack/props_weapons/glb/'
OUT = '/mnt/project-files/body-anim/props_bows/'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FPS = 24

BOWS = ['IPK_Wpn_Bow_Gandiva', 'IPK_Wpn_Bow_Composite', 'IPK_Wpn_Bow_Bamboo']
ARROWS = ['IPK_Wpn_Arrow_Nagastra', 'IPK_Wpn_Arrow_Ardhachandra', 'IPK_Wpn_Arrow_Anjalika',
          'IPK_Wpn_Arrow_Barbed', 'IPK_Wpn_Arrow_Gold', 'IPK_Wpn_Arrow_Needle']
STATIC = ['IPK_Wpn_Bow_Vijaya_Broken', 'IPK_Wpn_Stand_Bow_Empty', 'IPK_Wpn_Arrow_Sheaf', 'IPK_Wpn_Arrow_Bundle',
          'IPK_Wpn_Arrows_Spent', 'IPK_Wpn_Quiver_ArjunaSteel', 'IPK_Wpn_Quiver_Chariot_Sun',
          'IPK_Wpn_Quiver_Chariot_Teak', 'IPK_Wpn_Quiver_EnamelGold', 'IPK_Wpn_Quiver_Leather',
          'IPK_Wpn_Quiver_LeatherGold']


# ----------------------------------------------------------------------------------------------- helpers
def smoothstep(a, b, x):
    if b == a:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ease_io(t):  # slow-in / slow-out
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_in_heavy(t):  # draw gets heavier towards full draw: fast start, slow end
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 2.2


def damped(s, amp, period, tau, phase=0.0):
    if s < 0:
        return 0.0
    return amp * math.exp(-s / tau) * math.cos(2 * math.pi * s / period + phase)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(asset):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB + asset + '.glb')
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        if o.type != 'MESH':
            bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def mat_vertex_sets(me):
    sets = [set() for _ in me.materials] or [set()]
    for p in me.polygons:
        sets[min(p.material_index, len(sets) - 1)].update(p.vertices)
    return sets


def new_action(arm, name, interp):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    act = bpy.data.actions.new(name)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    return act


def key_pb(pb, f, loc=True, rot=True):
    if loc:
        pb.keyframe_insert('location', frame=f, group=pb.name)
    if rot:
        dp = 'rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler'
        pb.keyframe_insert(dp, frame=f, group=pb.name)


def add_vg(obj, name, weights):
    vg = obj.vertex_groups.new(name=name)
    for i, w in weights.items():
        if w > 1e-4:
            vg.add([i], w, 'REPLACE')


def setup_scene(samples, res=400):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 2
    sc.cycles.use_adaptive_sampling = True
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 1
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.frame_start = 1
    world = bpy.data.worlds.new('W')
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.32, 0.34, 0.38, 1)
    bg.inputs[1].default_value = 0.35
    sc.world = world
    return sc


def add_ground(z=0.0, size=40):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    g = bpy.context.active_object
    g.name = 'Ground'
    m = bpy.data.materials.new('M_ground_neutral')
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.20, 0.18, 0.155, 1)
    b.inputs['Roughness'].default_value = 0.9
    g.data.materials.append(m)
    return g


def add_lights(target, scale=1.0):
    def area(name, loc, energy, size, color):
        d = bpy.data.lights.new(name, 'AREA')
        d.energy = energy * scale * scale
        d.size = size * scale
        d.color = color
        ob = bpy.data.objects.new(name, d)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = Vector(target) + Vector(loc) * scale
        ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()
        return ob
    area('Key', (2.5, -3.0, 3.0), 420, 2.0, (1.0, 0.94, 0.85))
    area('Fill', (-3.2, -2.0, 1.2), 120, 3.0, (0.8, 0.88, 1.0))
    area('Rim', (-0.8, 3.5, 2.6), 450, 1.5, (1.0, 1.0, 1.0))


def add_camera(loc, target, lens=40):
    cd = bpy.data.cameras.new('Cam')
    cd.lens = lens
    cam = bpy.data.objects.new('Cam', cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
    bpy.context.scene.camera = cam
    return cam


# ----------------------------------------------------------------------------------------------- bows
def build_bow(asset):
    o = import_glb(asset)
    me = o.data
    sets = mat_vertex_sets(me)
    allco = [v.co.copy() for v in me.vertices]
    zspan = max(c.z for c in allco) - min(c.z for c in allco)
    s_idx, s_mat = None, None
    for mi, vs in enumerate(sets):
        if not vs:
            continue
        co = [allco[i] for i in vs]
        xw = max(c.x for c in co) - min(c.x for c in co)
        zs = max(c.z for c in co) - min(c.z for c in co)
        if xw < 0.008 and zs > 0.8 * zspan:
            s_idx, s_mat = mi, me.materials[mi]
    if s_idx is None:
        raise RuntimeError('no string material found in ' + asset)
    sco = [allco[i] for i in sets[s_idx]]
    s_top = max(c.z for c in sco)
    tip_y = sum(c.y for c in sco if c.z > s_top - 0.04) / max(1, len([c for c in sco if c.z > s_top - 0.04]))
    mids = [c for c in sco if abs(c.z) < 0.15]
    brace_y = max(c.y for c in mids) if mids else tip_y
    # remove the fused string faces; the tube built below replaces them
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == s_idx], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    co = [v.co.copy() for v in me.vertices]
    ztip = s_top
    g = 0.12 * ztip

    def centre(z):
        sl = [c for c in co if abs(c.z - z) < 0.025]
        if not sl:
            return Vector((0, 0, z))
        return Vector((0, sum(c.y for c in sl) / len(sl), z))

    tipU = Vector((0, tip_y, ztip))
    tipL = Vector((0, tip_y, -ztip))
    zm = g + 0.5 * (ztip - g)

    # armature
    ad = bpy.data.armatures.new(asset + '_rig')
    arm = bpy.data.objects.new(asset + '_rig', ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones

    def bone(name, h, t, parent=None, connect=False):
        b = eb.new(name)
        b.head, b.tail = h, t
        b.roll = 0
        if parent:
            b.parent = eb[parent]
            b.use_connect = connect
        return b
    bone('root', Vector((0, 0, -g)), Vector((0, 0, g)))
    bone('limb_upper', centre(g), centre(zm), 'root')
    bone('limb_upper.001', centre(zm), tipU, 'limb_upper', True)
    bone('limb_lower', centre(-g), centre(-zm), 'root')
    bone('limb_lower.001', centre(-zm), tipL, 'limb_lower', True)
    nock_h = Vector((0, brace_y, 0))
    bone('nock', nock_h, nock_h + Vector((0, 0.1, 0)), 'root')
    bone('string_upper', tipU, nock_h, 'limb_upper.001')
    bone('string_lower', tipL, nock_h, 'limb_lower.001')
    bpy.ops.object.mode_set(mode='POSE')
    for n in ('string_upper', 'string_lower'):
        c = arm.pose.bones[n].constraints.new('STRETCH_TO')
        c.target = arm
        c.subtarget = 'nock'
        c.volume = 'NO_VOLUME'
        c.rest_length = (nock_h - (tipU if n.endswith('upper') else tipL)).length
    for pb in arm.pose.bones:
        if pb.name not in ('root', 'nock'):
            pb.rotation_mode = 'XYZ'
    bpy.ops.object.mode_set(mode='OBJECT')

    # weights: grip rigid on root, smooth blend into each limb chain
    W = {n: {} for n in ('root', 'limb_upper', 'limb_upper.001', 'limb_lower', 'limb_lower.001')}
    for i, c in enumerate(co):
        side = 'upper' if c.z >= 0 else 'lower'
        t = (abs(c.z) - g) / (ztip - g)
        wr = 1 - smoothstep(-0.05, 0.12, t)
        w2 = smoothstep(0.35, 0.65, t)
        w1 = 1 - w2
        rem = 1 - wr
        W['root'][i] = wr
        W['limb_' + side][i] = rem * w1
        W['limb_' + side + '.001'][i] = rem * w2
    for n, w in W.items():
        add_vg(o, n, w)

    # string tube (rebuilt so it can form a V)
    sm = bpy.data.meshes.new(asset + '_string')
    bm = bmesh.new()
    rings, sides, r = 24, 6, 0.0028
    pts_up = [tipU.lerp(nock_h, k / rings) for k in range(rings + 1)]
    pts_lo = [nock_h.lerp(tipL, k / rings) for k in range(1, rings + 1)]
    pts = pts_up + pts_lo
    prev = None
    vgmap = []
    for k, p in enumerate(pts):
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides
            ring.append(bm.verts.new(p + Vector((r * math.cos(a), r * math.sin(a), 0))))
            vgmap.append('string_upper' if k <= rings else 'string_lower')
        if prev:
            for s in range(sides):
                bm.faces.new((prev[s], prev[(s + 1) % sides], ring[(s + 1) % sides], ring[s]))
        prev = ring
    bm.to_mesh(sm)
    bm.free()
    so = bpy.data.objects.new(asset + '_string', sm)
    bpy.context.scene.collection.objects.link(so)
    sm.materials.append(s_mat)
    for p in sm.polygons:
        p.use_smooth = True
    add_vg(so, 'string_upper', {i: 1.0 for i, n in enumerate(vgmap) if n == 'string_upper'})
    add_vg(so, 'string_lower', {i: 1.0 for i, n in enumerate(vgmap) if n == 'string_lower'})

    for ob in (o, so):
        ob.parent = arm
        md = ob.modifiers.new('Armature', 'ARMATURE')
        md.object = arm
    return arm, o, so, dict(ztip=ztip, brace_y=brace_y, tip_y=tip_y, grip=g)


def limb_signs(arm):
    """Find the rotation sign that bends each limb toward the string (+Y)."""
    signs = {}
    for side in ('upper', 'lower'):
        pb = arm.pose.bones['limb_' + side]
        tip = arm.pose.bones['limb_' + side + '.001']
        bpy.context.view_layer.update()
        y0 = tip.tail.y
        pb.rotation_euler.x = 0.1
        bpy.context.view_layer.update()
        y1 = tip.tail.y
        pb.rotation_euler.x = 0
        signs[side] = 1.0 if y1 > y0 else -1.0
    bpy.context.view_layer.update()
    return signs


def bow_pose(arm, signs, d, bend_extra, root_pitch, root_fwd, nock_extra):
    """d: draw amount 0..1 (string), bend_extra: limb bend factor offset (recoil), root: hand shock."""
    ztip = arm['ztip']
    draw_len = 0.62 * ztip
    amax = 0.30  # rad per limb at full draw over 2 bones
    nb = arm.pose.bones['nock']
    nb.location = (0, draw_len * d + nock_extra, 0)  # bone local Y == world +Y for this bone
    bend = max(-0.4, d + bend_extra)
    for side in ('upper', 'lower'):
        s = signs[side]
        arm.pose.bones['limb_' + side].rotation_euler.x = s * amax * 0.45 * bend
        arm.pose.bones['limb_' + side + '.001'].rotation_euler.x = s * amax * 0.65 * bend
    rb = arm.pose.bones['root']
    rb.rotation_mode = 'XYZ'
    rb.rotation_euler = (root_pitch, 0, 0)
    rb.location = (0, 0, 0)
    rb.location.z = -root_fwd  # root bone points +Z: local Z == world -Y; negative pushes toward -Y (forward)


# key poses (blocking): frame -> draw amount
BOW_KEYS = [(1, 0.0), (8, -0.03), (14, 0.08), (36, 1.0), (50, 1.0), (51, 0.0), (72, 0.0)]
REL = 50  # last frame at full draw; string released on the next frame


def bow_draw_value(f):
    if f <= 8:
        return -0.03 * ease_io((f - 1) / 7.0)               # anticipation pre-load
    if f <= 14:
        return -0.03 + 0.11 * ease_io((f - 8) / 6.0)
    if f <= 36:
        return 0.08 + 0.92 * ease_in_heavy((f - 14) / 22.0)  # draw, slows into full draw
    if f <= REL:
        return 1.0 - 0.006 * math.sin((f - 36) * 1.7) * smoothstep(36, 40, f)  # moving hold / tremble
    return 0.0


def animate_bow(arm):
    signs = limb_signs(arm)
    # ---- blocking pass (stepped)
    blk = new_action(arm, 'prop_bow_draw_release_blocking', 'CONSTANT')
    for f, d in BOW_KEYS:
        bow_pose(arm, signs, d, 0, 0, 0, 0)
        for pb in arm.pose.bones:
            if pb.name in ('root', 'nock', 'limb_upper', 'limb_upper.001', 'limb_lower', 'limb_lower.001'):
                key_pb(pb, f)
    blk.use_fake_user = True
    # ---- spline + polish pass (baked, Bezier)
    act = new_action(arm, 'prop_bow_draw_release', 'BEZIER')
    for f in range(1, 73):
        d = bow_draw_value(f)
        s = f - REL - 1  # 0 on release frame
        nock_extra = 0.0
        bend_extra = 0.0
        pitch = 0.0
        fwd = 0.0
        if f <= REL:
            # limbs lag the string by 1 frame (overlap), grip tilts slightly with draw weight
            bend_extra = bow_draw_value(f - 1) - d if f > 1 else 0
            pitch = 0.025 * d
        else:
            ztip = arm['ztip']
            nock_extra = damped(s, -0.10 * ztip, 4.0, 5.0)        # string vibration (overshoots forward)
            bend_extra = damped(s - 1, -0.22, 6.0, 7.0)            # limb recoil, 1 frame behind the string
            pitch = 0.025 * math.exp(-s / 3.0) + damped(s - 2, -0.06, 12.0, 9.0, -math.pi / 2)  # hand shock
            fwd = damped(s, 0.03, 10.0, 6.0, -math.pi / 2)
        bow_pose(arm, signs, d, bend_extra, pitch, fwd, nock_extra)
        for pb in arm.pose.bones:
            if pb.name in ('root', 'nock', 'limb_upper', 'limb_upper.001', 'limb_lower', 'limb_lower.001'):
                key_pb(pb, f)
    return act, signs


def measure_bow(arm):
    sc = bpy.context.scene
    errs, nock_y, tip_dy = [], [], []
    for f in range(1, 73):
        sc.frame_set(f)
        pb = arm.pose.bones
        errs.append((pb['string_upper'].head - pb['limb_upper.001'].tail).length)
        errs.append((pb['string_upper'].tail - pb['nock'].head).length)
        errs.append((pb['string_lower'].tail - pb['nock'].head).length)
        nock_y.append(pb['nock'].head.y)
        tip_dy.append(pb['limb_upper.001'].tail.y)
    sc.frame_set(1)
    return dict(string_contact_err_max_m=round(max(errs), 5),
                draw_travel_m=round(max(nock_y) - nock_y[0], 3),
                string_overshoot_fwd_m=round(nock_y[0] - min(nock_y[REL:]), 3),
                limb_tip_travel_m=round(max(tip_dy) - tip_dy[0], 3))


def demo_bow(asset, samples):
    reset()
    sc = setup_scene(samples)
    arm, body, string, info = build_bow(asset)
    for k, v in info.items():
        arm[k] = v
    lift = info['ztip'] + 0.12
    arm.location = (0, 0, lift)
    bpy.context.view_layer.update()
    act, signs = animate_bow(arm)
    sc.frame_end = 72
    add_ground(0.0)
    tgt = (0, 0.25, lift)
    add_lights(tgt, scale=1.2)
    h = info['ztip']
    add_camera((3.0 * h, -1.9 * h, lift + 0.15 * h), (0, 0.32, lift), lens=50)
    m = measure_bow(arm)
    return sc, m, 41  # key still: full draw


# ----------------------------------------------------------------------------------------------- arrows
def build_arrow(asset):
    o = import_glb(asset)
    me = o.data
    co = [v.co for v in me.vertices]
    ext = [max(c[k] for c in co) - min(c[k] for c in co) for k in range(3)]
    ax = ext.index(max(ext))
    sets = mat_vertex_sets(me)
    feather = set()
    for mi, vs in enumerate(sets):
        nm = me.materials[mi].name.lower() if mi < len(me.materials) else ''
        if any(k in nm for k in ('feather', 'fletch', 'plume', 'vane')):
            feather |= vs
    lo, hi = min(c[ax] for c in co), max(c[ax] for c in co)
    if feather:
        fc = sum(co[i][ax] for i in feather) / len(feather)
        tip_hi = abs(fc - lo) < abs(fc - hi)
    else:
        tip_hi = True
    # bring to canonical: tip at origin, arrow pointing +Z (body along -Z)
    R = Matrix.Identity(4)
    if ax == 0:
        R = Matrix.Rotation(-math.pi / 2, 4, 'Y')  # +X -> +Z
    elif ax == 1:
        R = Matrix.Rotation(math.pi / 2, 4, 'X')   # +Y -> +Z
    me.transform(R)
    co = [v.co for v in me.vertices]
    lo, hi = min(c.z for c in co), max(c.z for c in co)
    if not tip_hi:
        me.transform(Matrix.Rotation(math.pi, 4, 'X'))
        co = [v.co for v in me.vertices]
        lo, hi = min(c.z for c in co), max(c.z for c in co)
    cx = sum(c.x for c in co) / len(co)
    cy = sum(c.y for c in co) / len(co)
    me.transform(Matrix.Translation((-cx, -cy, -hi)))
    L = hi - lo
    ad = bpy.data.armatures.new(asset + '_rig')
    arm = bpy.data.objects.new(asset + '_rig', ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    r = eb.new('root')
    r.head, r.tail = (0, 0, 0), (0, 0, -0.08 * L)
    prev = 'root'
    for k in range(3):
        b = eb.new('shaft.%03d' % (k + 1))
        b.head, b.tail = (0, 0, -L * k / 3), (0, 0, -L * (k + 1) / 3)
        b.parent = eb[prev]
        b.use_connect = k > 0
        prev = b.name
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION' if pb.name == 'root' else 'XYZ'
    bpy.ops.object.mode_set(mode='OBJECT')
    W = {('shaft.%03d' % (k + 1)): {} for k in range(3)}
    for i, v in enumerate(me.vertices):
        u = max(0.0, min(1.0, -v.co.z / L))
        ws = [max(0.0, 1 - abs(u - (k + 0.5) / 3) * 3) for k in range(3)]
        if u < 1 / 6:
            ws = [1, 0, 0]
        if u > 5 / 6:
            ws = [0, 0, 1]
        s = sum(ws) or 1
        for k in range(3):
            W['shaft.%03d' % (k + 1)][i] = ws[k] / s
    for n, w in W.items():
        add_vg(o, n, w)
    o.parent = arm
    md = o.modifiers.new('Armature', 'ARMATURE')
    md.object = arm
    return arm, o, L


ARROW_FRAMES = 62
T_FLIGHT = 24      # frames 1..25 in the air
P0 = Vector((-3.0, 0.0, 1.55))
P1 = Vector((2.4, 0.0, 0.0))
G = 9.81
DEPTH = 0.16


def arrow_state(f, p0=None, p1=None):
    """Returns tip position, direction, spin angle, in_flight flag, s(frames since stick)."""
    P0_, P1_ = (p0 or P0), (p1 or P1)
    T = T_FLIGHT / FPS
    v0 = Vector(((P1_.x - P0_.x) / T, (P1_.y - P0_.y) / T, (P1_.z - P0_.z + 0.5 * G * T * T) / T))
    t = (f - 1) / FPS
    spin_rate = 2 * math.pi * 2.0  # rev/s, stylised so it reads at 12 fps
    if f <= T_FLIGHT + 1:
        p = P0_ + v0 * t + Vector((0, 0, -0.5 * G * t * t))
        v = v0 + Vector((0, 0, -G * t))
        return p, v.normalized(), spin_rate * t, True, -1
    vi = (v0 + Vector((0, 0, -G * T))).normalized()
    s = f - (T_FLIGHT + 1)
    pen = DEPTH * (1 - math.exp(-s / 0.9))  # decelerates hard into the ground (ease-in on impact)
    return P1_ + vi * pen, vi, spin_rate * T + 0.15 * (1 - math.exp(-s / 1.2)), False, s


def animate_arrow(arm, L, p0=None, p1=None):
    root = arm.pose.bones['root']
    rest = arm.data.bones['root'].matrix_local.copy()
    shafts = [arm.pose.bones['shaft.%03d' % (k + 1)] for k in range(3)]

    def place(f, extra_yaw=0.0):
        p, d, spin, fl, s = arrow_state(f, p0, p1)
        q = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)
        if extra_yaw:
            q = q @ Quaternion((1, 0, 0), extra_yaw)
        M = Matrix.Translation(p) @ q.to_matrix().to_4x4()
        root.matrix = M @ rest
        return fl, s
    # blocking: release, apex, impact, settle
    new_action(arm, 'prop_arrow_flight_stick_blocking', 'CONSTANT').use_fake_user = True
    for f in (1, 13, 25, 28, ARROW_FRAMES):
        place(f)
        for sb in shafts:
            sb.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        for pb in [root] + shafts:
            key_pb(pb, f)
    # spline + polish
    new_action(arm, 'prop_arrow_flight_stick', 'BEZIER')
    for f in range(1, ARROW_FRAMES + 1):
        t = f - 1
        _, _, _, fl, s = arrow_state(f, p0, p1)
        yaw = damped(t, 0.035, 9.0, 6.0, -math.pi / 2) if fl else 0.0   # fishtail
        place(f, yaw)
        bpy.context.view_layer.update()
        if fl:
            # archer's paradox: 2nd-mode S flex in the bow plane, decays over the first ~0.4 s
            a = 0.07 * math.exp(-t / 5.0)
            for k, sb in enumerate(shafts):
                ph = 2 * math.pi * (t - k * 1.0) / 6.0   # 1-frame offset down the chain (overlap)
                sb.rotation_euler = ((-1) ** k * a * math.sin(ph) * (1.0 if k else 0.6), 0, 0)
        else:
            # stuck: cantilever whip about the buried tip, each bone lags the one before by 1 frame
            for k, sb in enumerate(shafts):
                ang = damped(s - k, 0.075 * (0.6 + 0.4 * k), 8.0, 9.0, -math.pi / 2)
                sb.rotation_euler = (ang, 0, 0)
        for pb in [root] + shafts:
            key_pb(pb, f)


def measure_arrow(arm):
    sc = bpy.context.scene
    tips = []
    for f in range(T_FLIGHT + 8, ARROW_FRAMES + 1):
        sc.frame_set(f)
        tips.append(arm.matrix_world @ arm.pose.bones['root'].head)
    sc.frame_set(T_FLIGHT + 4)
    slide = max((t - tips[0]).length for t in tips)
    sc.frame_set(ARROW_FRAMES)
    tip = arm.matrix_world @ arm.pose.bones['root'].head
    sc.frame_set(1)
    return dict(tip_depth_below_ground_m=round(-tip.z, 3), tip_slide_after_stick_m=round(slide, 5),
                flight_frames=T_FLIGHT, impact_angle_deg=round(math.degrees(math.atan2(
                    -arrow_state(T_FLIGHT + 2)[1].z, arrow_state(T_FLIGHT + 2)[1].x)), 1))


def demo_arrow(asset, samples):
    reset()
    sc = setup_scene(samples)
    arm, body, L = build_arrow(asset)
    animate_arrow(arm, L)
    sc.frame_end = ARROW_FRAMES
    add_ground(0.0)
    add_lights((0, 0, 0.8), scale=1.8)
    cam = add_camera((0, -4, 1), (0, 0, 1), lens=35)
    # lagged follow camera (drag on the pan), eases in close after the stick
    tgt = None
    for f in range(1, ARROW_FRAMES + 1):
        p, d, _, fl, s = arrow_state(f)
        c = p - d * (L * 0.5)
        tgt = c.copy() if tgt is None else tgt.lerp(c, 0.45)
        k = smoothstep(0, 14, s) if not fl else 0.0
        off = Vector((-0.3, -2.6, 0.45)).lerp(Vector((0.5, -1.75, 0.22)), k)
        cam.location = tgt + off
        cam.rotation_quaternion = (tgt - cam.location).to_track_quat('-Z', 'Y')
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
    m = measure_arrow(arm)
    m['length_m'] = round(L, 3)
    return sc, m, 9  # key still: mid flight, paradox flex visible


def demo_arrows_shared(samples, arrows):
    """One shared volley demo: every arrow in its own lane, same rig/clip, staggered landing spots."""
    reset()
    sc = setup_scene(samples)
    n = len(arrows)
    lanes = []
    for i, a in enumerate(arrows):
        arm, body, L = build_arrow(a)
        y = (i - (n - 1) / 2) * 0.32
        p0 = Vector((P0.x, y, P0.z + 0.04 * i))
        p1 = Vector((P1.x - 0.45 + 0.9 * ((i * 3) % n) / max(1, n - 1), y, 0.0))
        animate_arrow(arm, L, p0, p1)
        lanes.append((arm, L, p0, p1))
    sc.frame_end = ARROW_FRAMES
    add_ground(0.0)
    add_lights((0, 0, 0.8), scale=1.8)
    cam = add_camera((0, -4, 1), (0, 0, 1), lens=35)
    tgt = None
    for f in range(1, ARROW_FRAMES + 1):
        cs, fl, s = [], True, 0
        for arm, L, p0, p1 in lanes:
            p, d, _, fl, s = arrow_state(f, p0, p1)
            cs.append(p - d * (L * 0.5))
        c = sum(cs, Vector()) / len(cs)
        tgt = c.copy() if tgt is None else tgt.lerp(c, 0.45)
        k = smoothstep(0, 14, s) if not fl else 0.0
        off = Vector((-0.5, -3.3, 1.25)).lerp(Vector((0.2, -3.0, 1.0)), k)
        cam.location = tgt + off
        cam.rotation_quaternion = (tgt - cam.location).to_track_quat('-Z', 'Y')
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
    return sc, 9


# ----------------------------------------------------------------------------------------------- render
def render_and_encode(asset, sc, key_frame, step, reuse=False, label=None):
    out = os.path.join(OUT, asset)
    fr = os.path.join(out, 'frames')
    expected = len(range(sc.frame_start, sc.frame_end + 1, step))
    have = len([f for f in os.listdir(fr) if f.endswith('.png')]) if os.path.isdir(fr) else 0
    sc.frame_step = step
    sc.render.filepath = fr + '/f_'
    t0 = time.time()
    if not (reuse and have >= expected):
        if os.path.isdir(fr):
            shutil.rmtree(fr)
        os.makedirs(fr, exist_ok=True)
        bpy.ops.render.render(animation=True)
    rt = time.time() - t0
    files = sorted(f for f in os.listdir(fr) if f.endswith('.png'))
    # key still: nearest rendered frame
    best = min(files, key=lambda n: abs(int(n[2:6]) - key_frame))
    shutil.copy(os.path.join(fr, best), os.path.join(out, asset + '_key.png'))
    seq = os.path.join('/tmp', 'props_bows_seq_' + asset)
    if os.path.isdir(seq):
        shutil.rmtree(seq)
    os.makedirs(seq)
    for i, n in enumerate(files):
        shutil.copy(os.path.join(fr, n), os.path.join(seq, '%04d.png' % i))
    fps = FPS / step
    mp4 = os.path.join(out, asset + '_demo.mp4')
    txt = (label or asset).replace(':', '').replace("'", '')
    cmd = ['/usr/bin/ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', seq + '/%04d.png',
           '-vf', "drawtext=fontfile=%s:text='%s':x=10:y=h-28:fontsize=15:fontcolor=white:box=1:"
                  "boxcolor=black@0.55:boxborderw=5" % (FONT, txt),
           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-threads', '1', mp4]
    subprocess.run(cmd, check=True)
    shutil.rmtree(seq)
    return rt, mp4


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    assets = BOWS + ARROWS
    render = True
    reuse = False
    samples, step = 8, 2
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--assets':
            assets = argv[i + 1].split(','); i += 1
        elif a == '--reuse-frames':
            reuse = True
        elif a == '--no-render':
            render = False
        elif a == '--samples':
            samples = int(argv[i + 1]); i += 1
        elif a == '--step':
            step = int(argv[i + 1]); i += 1
        i += 1
    report = {}
    for asset in assets:
        t0 = time.time()
        is_bow = asset in BOWS
        sc, m, key = demo_bow(asset, samples) if is_bow else demo_arrow(asset, samples)
        out = os.path.join(OUT, asset)
        os.makedirs(out, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, asset + '_demo.blend'), compress=True)
        m['setup_s'] = round(time.time() - t0, 1)
        if render and is_bow:
            rt, mp4 = render_and_encode(asset, sc, key, step, reuse=reuse)
            m['render_s'] = round(rt, 1)
            m['mp4'] = mp4
        print('RESULT', asset, json.dumps(m), flush=True)
        report[asset] = m
        with open(os.path.join(out, asset + '_metrics.json'), 'w') as fh:
            json.dump(m, fh, indent=1)
    arrows = [a for a in assets if a in ARROWS]
    if render and arrows:
        # shared volley demo for the arrows (assignment allows one shared demo); copied into each arrow folder
        sid = 'IPK_Wpn_Arrow_SharedVolley'
        sc, key = demo_arrows_shared(samples, arrows)
        out = os.path.join(OUT, sid)
        os.makedirs(out, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, sid + '_demo.blend'), compress=True)
        label = 'IPK_Wpn_Arrow  ' + ' '.join(a.split('_')[-1] for a in arrows)
        rt, mp4 = render_and_encode(sid, sc, key, step, reuse=reuse, label=label)
        for a in arrows:
            shutil.copy(mp4, os.path.join(OUT, a, a + '_demo.mp4'))
            shutil.copy(os.path.join(out, sid + '_key.png'), os.path.join(OUT, a, a + '_key.png'))
        print('RESULT', sid, json.dumps(dict(render_s=round(rt, 1), mp4=mp4)), flush=True)
    print('STATIC (not applicable):', ', '.join(STATIC))


if __name__ == '__main__':
    main()
