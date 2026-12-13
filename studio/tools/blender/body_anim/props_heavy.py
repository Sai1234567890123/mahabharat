"""props_heavy.py - body-animation pass A17, group `props_heavy` (heavy hafted / struck weapons).

Run (Blender 5.3 as a Python module, one asset or several, one render process at a time):
    python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_heavy.py -- IPK_Wpn_Gada_Bhima [more ids]
    options: --no-render (rig + actions + .blend only), --out /mnt/project-files/body-anim/props_heavy

Per asset, the studio process applied:
 1. Rig layer: mechanical armature `<ID>_rig`. `root` bone sits at the GRIP, detected from the radial width profile
    of the mesh along its long axis (Z): the head is the end with the larger width; a gada grips ~12 % of the length
    up from the butt (handle end opposite the head), hafted weapons ~30 % up from the butt, a symmetric vajra at the
    middle. The mesh is split by loose parts; silk / rope parts that hang off the shaft axis are clustered into
    tassels, each on its own `tassel.NNN` bone (child of root, pivot at the tassel's top). Everything else is one
    rigid part bone-parented to `root`. Bladed heads are turned so the edge leads the swing.
 2. Blocking -> spline -> polish: key poses are stored stepped in `<cat>_strike_blocking`; the delivered action
    `<cat>_strike` re-keys them with per-segment easing (sine anticipation, expo ease-in swing, back ease-out
    recoil, sine settle). Polish: anticipation-of-anticipation dip, moving hold at the top of the wind-up, 1-frame
    overshoot past impact, 2-3 frame impact hold with a decaying vibration, recoil and damped settle, hand on an arc.
 3. Weight / contact: heavier weapons (gada, hala) have a longer wind-up and swing; the whole hand arc is placed so
    the head touches the ground plane (z = 0) on the impact frame; contact error, overshoot dig and head slide over
    the hold are measured and written to <ID>_metrics.json.
 4. Secondary: tassels are a damped pendulum driven by gravity and the acceleration of their attach point, baked to
    keys every frame (lag, follow-through, settle).
 5. Demo: Cycles, 1 thread, 400x400, 48 frames (2 s) rendered on twos, played at 12 fps, 3-point light, ground
    plane, asset id burned in with ffmpeg drawtext. <ID>_demo.mp4, <ID>_key.png (impact frame), <ID>_demo.blend.
"""
import bpy, sys, os, math, json, time, subprocess, shutil
from mathutils import Matrix, Vector, Euler

SRC = "/home/claude/mahabharat/studio/assets/india_pack/props_weapons/glb/"
OUT = "/mnt/project-files/body-anim/props_heavy"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FPS, FEND = 24, 48

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = "--no-render" not in argv
if "--out" in argv:
    OUT = argv[argv.index("--out") + 1]
IDS = [a for a in argv if a.startswith("IPK_")]


def category(aid):
    for k in ("Gada", "Parashu", "Hala", "Vajra", "Trishul", "Ankusha"):
        if "_" + k + "_" in aid + "_":
            return k.lower()
    return "weapon"


HEAVY = {"gada", "hala"}


# ----------------------------------------------------------------------------------------------- analysis
def width_profile(obj, nbins=40):
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
    w = [0.0] * nbins
    for v in vs:
        i = min(nbins - 1, int((v.z - zmin) / (zmax - zmin + 1e-9) * nbins))
        w[i] = max(w[i], math.hypot(v.x, v.y))
    return zmin, zmax, w, vs


def find_grip(cat, zmin, zmax, w):
    n = len(w); L = zmax - zmin
    third = max(1, n // 3)
    top, bot = max(w[-third:]), max(w[:third])
    if abs(top - bot) / max(top, bot) < 0.15 or cat == "vajra":
        return zmin + 0.5 * L, +1, "symmetric: grip at middle"
    head_up = top > bot
    frac = 0.12 if cat == "gada" else 0.30
    if head_up:
        return zmin + frac * L, +1, "head at top (width %.3f vs %.3f), grip %d%% from butt" % (top, bot, frac * 100)
    return zmax - frac * L, -1, "head at bottom (width %.3f vs %.3f), grip %d%% from butt" % (bot, top, frac * 100)


# ----------------------------------------------------------------------------------------------- easing helpers
def set_seg(fc, f, interp, easing="AUTO"):
    for k in fc.keyframe_points:
        if abs(k.co.x - f) < 0.01:
            k.interpolation = interp
            k.easing = easing


def key_pose(arm, pb, M, frame, prev_e):
    pb.matrix = M
    bpy.context.view_layer.update()
    mb = pb.matrix_basis
    e = mb.to_euler("XYZ", prev_e) if prev_e is not None else mb.to_euler("XYZ")
    pb.rotation_euler = e
    pb.location = mb.translation
    pb.keyframe_insert("location", frame=frame)
    pb.keyframe_insert("rotation_euler", frame=frame)
    return e


def Ry(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


# ----------------------------------------------------------------------------------------------- main per asset
def do_asset(aid):
    t0 = time.time()
    cat = category(aid)
    heavy = cat in HEAVY
    od = os.path.join(OUT, aid); os.makedirs(od, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = FEND
    bpy.ops.import_scene.gltf(filepath=SRC + aid + ".glb")
    src = [o for o in bpy.data.objects if o.type == "MESH"][0]
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    src.parent = None
    bpy.context.view_layer.objects.active = src; src.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    zmin, zmax, w, vs = width_profile(src)
    L = zmax - zmin
    grip_z, head_sign, grip_note = find_grip(cat, zmin, zmax, w)
    # head lateral direction -> make the edge / hook lead the swing (swing moves the head toward -X)
    head_vs = [v for v in vs if (v.z - grip_z) * head_sign > 0.5 * (zmax - grip_z if head_sign > 0 else grip_z - zmin)]
    cx = sum(v.x for v in head_vs) / len(head_vs); cy = sum(v.y for v in head_vs) / len(head_vs)
    if head_sign < 0:
        cy = -cy                    # the 180 deg flip about X mirrors Y
    turn = 0.0
    if math.hypot(cx, cy) > 0.02 * L:
        turn = math.pi - math.atan2(cy, cx)
    R = Matrix.Translation((0, 0, -grip_z))
    if head_sign < 0:
        R = Matrix.Rotation(math.pi, 4, "X") @ R
    R = Matrix.Rotation(turn, 4, "Z") @ R
    src.data.transform(R)          # grip now at origin, head along +Z, head offset toward -X
    src.data.update()

    # ---- split loose, classify secondary (silk / rope parts hanging off the axis)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    parts = [o for o in bpy.data.objects if o.type == "MESH"]
    sec, core = [], []
    for p in parts:
        mats = [p.data.materials[f.material_index].name.lower() if p.data.materials else "" for f in p.data.polygons]
        soft = sum(1 for m in mats if ("silk" in m or "rope" in m or "tassel" in m or "bell" in m)) > 0.5 * max(1, len(mats))
        pv = [v.co for v in p.data.vertices]
        mn = Vector([min(v[i] for v in pv) for i in range(3)]); mx = Vector([max(v[i] for v in pv) for i in range(3)])
        c = (mn + mx) / 2; wid = max(mx.x - mn.x, mx.y - mn.y)
        off_axis = math.hypot(c.x, c.y) > max(0.3 * wid, 0.015)
        if soft and off_axis:
            sec.append((p, mn, mx, c))
        else:
            core.append(p)
    # cluster tassel parts: 8 angular sectors x 10 cm height bands
    clusters = {}
    for p, mn, mx, c in sec:
        key = (int(((math.degrees(math.atan2(c.y, c.x)) + 360 + 22.5) % 360) // 45), round(mx.z / 0.10))
        clusters.setdefault(key, []).append((p, mn, mx, c))
    clusters = list(clusters.values())
    if len(clusters) > 8:   # too many fringes: keep them rigid on root, say so
        core += [p for cl in clusters for p, *_ in cl]
        sec_note = "%d silk/rope clusters found; too many, kept rigid" % len(clusters)
        clusters = []
    else:
        sec_note = "%d tassel cluster(s) on spring bones" % len(clusters)

    def join(objs, name):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        objs[0].name = name
        return objs[0]

    body = join(core, aid + "_body")
    tassels = []
    for i, cl in enumerate(clusters):
        top = max(mx.z for _, _, mx, _ in cl); bot = min(mn.z for _, mn, _, _ in cl)
        cxx = sum(c.x for *_, c in cl) / len(cl); cyy = sum(c.y for *_, c in cl) / len(cl)
        ob = join([p for p, *_ in cl], "%s_tassel.%03d" % (aid, i + 1))
        tassels.append((ob, Vector((cxx, cyy, top)), max(0.03, top - bot)))

    # ---- armature
    ad = bpy.data.armatures.new(aid + "_rig_data")
    arm = bpy.data.objects.new(aid + "_rig", ad)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    rb = ad.edit_bones.new("root"); rb.head = (0, 0, 0); rb.tail = (0, 0, 0.25 * L)
    for i, (ob, at, ln) in enumerate(tassels):
        b = ad.edit_bones.new("tassel.%03d" % (i + 1)); b.head = at; b.tail = at - Vector((0, 0, ln)); b.parent = rb
    bpy.ops.object.mode_set(mode="OBJECT")

    def bone_parent(ob, bname):
        bone = ad.bones[bname]
        pm = arm.matrix_world @ bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
        ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bname
        ob.matrix_parent_inverse = pm.inverted()

    bone_parent(body, "root")
    for i, (ob, at, ln) in enumerate(tassels):
        bone_parent(ob, "tassel.%03d" % (i + 1))
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"

    # ---- key poses (theta = weapon tilt about world Y, + = head back toward +X; beta = hand angle on its arc)
    Rarm = 0.28 * L + 0.12
    if heavy:
        T = dict(rest=1, dip=5, top=17, hold=21, imp=29, over=30, hend=32, recoil=36, s1=40, s2=44, end=48)
    else:
        T = dict(rest=1, dip=5, top=13, hold=16, imp=21, over=22, hend=24, recoil=28, s1=33, s2=39, end=48)
    # weapon tilt theta and hand-arc angle beta (shoulder pivot) per key pose
    TH = dict(rest=12, dip=4, top=150 if heavy else 135, hold=154 if heavy else 138, imp=-125, over=-128,
              hend=-127, recoil=-100, s1=-118, s2=-112, end=-115)
    BE = dict(rest=-40, dip=-50, top=20, hold=22, imp=-120, over=-122, hend=-121, recoil=-95, s1=-110,
              s2=-106, end=-108)
    LIFT = dict(recoil=0.06 * L, s1=0.0, s2=0.02 * L, end=0.015 * L)

    def M_at(th, be, lift=0.0):
        b = math.radians(be)
        hand = Vector((Rarm * math.sin(b), -0.18 * Rarm * math.sin(b), Rarm * math.cos(b) + lift))
        return Matrix.Translation(hand) @ Ry(th) @ REST

    pb = arm.pose.bones["root"]
    REST = ad.bones["root"].matrix_local.copy()
    REST_INV = REST.inverted()
    order = ["rest", "dip", "top", "hold", "imp", "over", "hend", "recoil", "s1", "s2", "end"]

    def author(action_name, interp_map, extra=None):
        act = bpy.data.actions.new(action_name)
        arm.animation_data_create(); arm.animation_data.action = act
        prev = None
        for k in order:
            prev = key_pose(arm, pb, M_at(TH[k], BE[k], LIFT.get(k, 0.0)), T[k], prev)
        if extra:
            extra(prev)
        fcs = list(act.fcurves) if hasattr(act, "fcurves") else []
        if not fcs:   # Blender 5 layered actions
            for lay in act.layers:
                for st in lay.strips:
                    for cb in st.channelbags:
                        fcs += list(cb.fcurves)
        for fc in fcs:
            for k in order:
                ii = interp_map(k)
                set_seg(fc, T[k], ii[0], ii[1])
        return act, fcs

    blocking, _ = author(category(aid) + "_strike_blocking", lambda k: ("CONSTANT", "AUTO"))
    blocking.use_fake_user = True
    ease = dict(rest=("SINE", "EASE_IN_OUT"), dip=("SINE", "EASE_IN_OUT"), top=("SINE", "EASE_IN_OUT"),
                hold=("EXPO" if heavy else "CUBIC", "EASE_IN"), imp=("LINEAR", "AUTO"), over=("SINE", "EASE_OUT"),
                hend=("BACK", "EASE_OUT"), recoil=("SINE", "EASE_IN_OUT"), s1=("SINE", "EASE_IN_OUT"),
                s2=("SINE", "EASE_IN_OUT"), end=("SINE", "EASE_IN_OUT"))
    act, fcs = author(cat + "_strike", lambda k: ease[k])

    # contact: shift the whole hand arc so the lowest point of the head touches z=0 on the impact frame
    def min_z(frame):
        sc.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg)
        mw = ev.matrix_world
        return min((mw @ v.co).z for v in ev.data.vertices), ev
    mz, _ = min_z(T["imp"])
    # root location is in bone-local space: bone Y == world Z here, so shift the Y channel of location
    for fc in fcs:
        if fc.data_path.endswith("location") and fc.array_index == 1:
            for kp in fc.keyframe_points:
                kp.co.y -= mz; kp.handle_left.y -= mz; kp.handle_right.y -= mz
    # contact polish: the overshoot only digs ~1.5 cm (impact compression), the hold rests on the ground
    def lift_key(k, d):
        for fc in fcs:
            if fc.data_path.endswith("location") and fc.array_index == 1:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - T[k]) < 0.01:
                        kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d
    for k, target in (("over", -0.015), ("hend", -0.003), ("s2", 0.0), ("end", 0.0)):
        lift_key(k, target - min_z(T[k])[0])
    # no ground penetration outside the impact window: lift any key pose whose head goes below a clearance
    clear = 0.03 * L
    for _ in range(3):
        for k in ("rest", "dip", "top", "hold", "recoil", "s1"):
            mzk = min_z(T[k])[0]
            if mzk < clear:
                lift_key(k, clear - mzk)
        bad = [f for f in range(1, FEND + 1) if not (T["imp"] - 1 <= f <= T["hend"] + 1 or f >= T["s2"] - 1)
               and min_z(f)[0] < -0.005]
        for f in bad:   # in-between dip: lift the neighbouring keys a little
            ks = sorted(order, key=lambda k: abs(T[k] - f))[:2]
            for k in ks:
                if k not in ("imp", "over", "hend", "s2", "end"):
                    lift_key(k, -min_z(f)[0] + 0.01)
    # polish: decaying impact vibration on the hold frames (rotation about bone Z == world -Y, tiny)
    for fc in fcs:
        if fc.data_path.endswith("rotation_euler") and fc.array_index == 2:
            base = {f: fc.evaluate(f) for f in range(T["over"], T["hend"] + 4)}
            for j, f in enumerate(range(T["over"] + 1, T["hend"] + 3)):
                amp = math.radians(0.9) * math.exp(-0.7 * j) * (1 if j % 2 == 0 else -1)
                kp = fc.keyframe_points.insert(f, base[f] + amp)
                kp.interpolation = "SINE"
    # contact lock: once the head lands it pivots about the contact point instead of skidding along the ground.
    # Track the lowest vertex at impact and key a world-XY counter-translation of the root on every hold frame.
    sc.frame_set(T["imp"])
    lock_v = min(range(len(body.data.vertices)), key=lambda i: (body.matrix_world @ body.data.vertices[i].co).z)
    lock_p0 = body.matrix_world @ body.data.vertices[lock_v].co
    for _ in range(2):
        for f in range(T["imp"] + 1, T["hend"] + 1):
            sc.frame_set(f)
            d = (body.matrix_world @ body.data.vertices[lock_v].co) - lock_p0
            d.z = 0.0
            if d.length < 1e-5:
                continue
            pb.matrix = Matrix.Translation(-(arm.matrix_world.inverted().to_3x3() @ d)) @ pb.matrix
            bpy.context.view_layer.update()
            pb.keyframe_insert("location", frame=f)
    # ensure the impact still touches after the vibration keys (measure)
    tip_imp, ev = min_z(T["imp"])
    tip_over, _ = min_z(T["over"])

    sc.frame_set(T["imp"])   # track the contact vertex (lowest at impact) through the hold
    cv = min(range(len(body.data.vertices)), key=lambda i: (body.matrix_world @ body.data.vertices[i].co).z)

    def head_tip(frame):
        sc.frame_set(frame)
        return body.matrix_world @ body.data.vertices[cv].co
    min_clear = min(min_z(f)[0] for f in range(1, FEND + 1) if not (T["imp"] - 1 <= f <= T["hend"] + 2 or f >= T["s2"]))
    p0 = head_tip(T["imp"]); hold_slide = max((head_tip(f) - p0).length for f in range(T["imp"], T["hend"] + 1))
    hold_slide_xy = max(((head_tip(f) - p0) * Vector((1, 1, 0))).length for f in range(T["imp"], T["hend"] + 1))

    # ---- secondary: damped pendulum per tassel, baked every frame
    sec_metrics = []
    if tassels:
        g, k_damp, LIM = 9.81, 6.0, math.radians(100)
        for i, (ob, at, ln) in enumerate(tassels):
            tb = arm.pose.bones["tassel.%03d" % (i + 1)]
            Lp = max(0.12, ln * 0.6)   # effective pendulum length (cord + fringe mass)
            phi, dphi = 0.0, 0.0
            dt = 1.0 / FPS
            pos = []
            for f in range(0, FEND + 3):
                sc.frame_set(max(1, f))
                pos.append(arm.matrix_world @ pb.matrix @ REST_INV @ at)
            # init at rest hanging
            maxdev = 0.0; prev = None
            sub = 8
            for f in range(1, FEND + 1):
                acc = (pos[f + 1] - 2 * pos[f] + pos[f - 1]) / (dt * dt) if f > 1 else Vector((0, 0, 0))
                for _ in range(sub):
                    h = dt / sub
                    ddphi = (-(g + acc.z) * math.sin(phi) - acc.x * math.cos(phi)) / Lp - k_damp * dphi
                    dphi += ddphi * h; phi += dphi * h
                sc.frame_set(f)
                ax = (pb.matrix.to_3x3() @ Vector((0, 1, 0)))
                phi_rigid = -math.atan2(ax.x, ax.z)          # where a rigid tassel would hang
                rel = (phi - phi_rigid + math.pi) % (2 * math.pi) - math.pi
                if abs(rel) > LIM:                            # cord cannot pass through the shaft: clamp, kill speed
                    rel = math.copysign(LIM, rel); dphi *= 0.2
                phi = phi_rigid + rel
                # world orientation of the tassel bone: hanging direction (sin phi, 0, -cos phi)
                rest3 = ad.bones[tb.name].matrix_local.to_3x3()
                world_rot = Matrix.Rotation(-phi, 3, "Y") @ rest3
                M = Matrix.Translation(arm.matrix_world @ pb.matrix @ REST_INV @ at) @ world_rot.to_4x4()
                tb.matrix = M
                bpy.context.view_layer.update()
                e = tb.matrix_basis.to_euler("XYZ", prev) if prev else tb.matrix_basis.to_euler("XYZ")
                tb.rotation_euler = e; tb.location = (0, 0, 0); prev = e
                tb.keyframe_insert("rotation_euler", frame=f)
                maxdev = max(maxdev, abs(math.degrees(rel)))
            sec_metrics.append({"bone": tb.name, "length_m": round(ln, 3), "max_lag_vs_rigid_deg": round(maxdev, 1)})

    # ---- scene: ground, lights, camera framing all frames
    bounds = [Vector((1e9,) * 3), Vector((-1e9,) * 3)]
    corners = []
    for f in range(1, FEND + 1, 2):
        sc.frame_set(f)
        for ob in [body] + [t[0] for t in tassels]:
            for c in ob.bound_box:
                p = ob.matrix_world @ Vector(c)
                corners.append(p)
                for a in range(3):
                    bounds[0][a] = min(bounds[0][a], p[a]); bounds[1][a] = max(bounds[1][a], p[a])
    center = (bounds[0] + bounds[1]) / 2; ext = bounds[1] - bounds[0]
    bpy.ops.mesh.primitive_plane_add(size=max(ext.x, ext.y, ext.z) * 6, location=(center.x, center.y, 0))
    gp = bpy.context.active_object; gp.name = "ground"
    gm = bpy.data.materials.new("M_ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.15, 0.14, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    gp.data.materials.append(gm)
    rad = 0.5 * ext.length
    cam_d = Vector((0.22, -1.0, 0.28)).normalized()
    cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_width = 36
    fov = 2 * math.atan(18 / 50)
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam)
    cam.location = center + cam_d * (0.5 * max(ext.x, ext.z) / math.tan(fov / 2) * 0.98 + 0.5 * ext.y)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x = sc.render.resolution_y = 400
    dist = (cam.location - center).length * 0.5
    for _ in range(60):     # fit: grow distance until every corner of every frame is inside 6-94 % of frame
        cam.location = center + cam_d * dist
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in corners]
        if all(0.06 < q.x < 0.94 and 0.06 < q.y < 0.94 and q.z > 0 for q in pr):
            break
        dist *= 1.06
    for nm, loc, en, sz in (("key", (-1.2, -1.6, 2.0), 900, 1.5), ("fill", (1.8, -1.2, 1.0), 300, 2.5),
                            ("rim", (0.4, 2.0, 1.8), 700, 1.0)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = 0.35 * en * (rad / 1.2) ** 2; ld.size = sz * rad
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.location = center + Vector(loc) * rad * 1.6
        lo.rotation_euler = (center - lo.location).to_track_quat("-Z", "Y").to_euler()
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.055, 0.065, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    r = sc.render
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 5
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 2
    r.threads_mode = "FIXED"; r.threads = 1
    r.resolution_x = r.resolution_y = 400; r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    sc.frame_step = 2
    sc.frame_set(T["imp"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(od, aid + "_demo.blend"), compress=True)

    metrics = dict(asset=aid, source=SRC + aid + ".glb", category=cat, heavy=heavy, length_m=round(L, 3),
                   grip_z_in_source=round(grip_z, 3), grip_rule=grip_note, head_turn_deg=round(math.degrees(turn), 1),
                   loose_parts=len(parts), secondary=sec_note, rig="armature root(grip)" + "".join(
                       " + tassel.%03d" % (i + 1) for i in range(len(tassels))),
                   actions=[blocking.name + " (stepped blocking)", act.name + " (splined + polished)"]
                   + (["tassel spring baked into " + act.name] if tassels else []),
                   keys=T, impact_frame=T["imp"], contact_head_min_z_at_impact_m=round(tip_imp, 4),
                   overshoot_dig_m=round(-tip_over, 4), min_ground_clearance_outside_impact_m=round(min_clear, 4), head_slide_over_hold_m=round(hold_slide, 4),
                   head_slide_xy_over_hold_m=round(hold_slide_xy, 4), secondary_bones=sec_metrics)

    if RENDER:
        fr = os.path.join("/tmp/a17_frames", aid); shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
        tr = time.time()
        idx = 0
        for f in range(1, FEND + 1, 2):
            sc.frame_set(f)
            r.filepath = os.path.join(fr, "f%04d.png" % idx); idx += 1
            try:
                bpy.ops.render.render(write_still=True)
            except RuntimeError:
                sc.cycles.use_denoising = False
                bpy.ops.render.render(write_still=True)
            if f == T["imp"]:
                shutil.copy(r.filepath, os.path.join(od, aid + "_key.png"))
        metrics["render_seconds"] = round(time.time() - tr, 1)
        txt = aid.replace(":", "")
        vf = ("drawtext=fontfile=%s:text='%s':x=10:y=h-28:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.5:"
              "boxborderw=5" % (FONT, txt))
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i",
                        os.path.join(fr, "f%04d.png"), "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-threads", "1", os.path.join(od, aid + "_demo.mp4")], check=True)
    metrics["total_seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(od, aid + "_metrics.json"), "w") as fh:
        json.dump(metrics, fh, indent=1)
    print("DONE", json.dumps(metrics))


for a in IDS:
    do_asset(a)
