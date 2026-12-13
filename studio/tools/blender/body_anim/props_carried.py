"""A13 / props_carried: body animation for carried vehicles (palanquins on bearers' poles, howdahs on an elephant).

Run (one asset at a time, one Blender process, Cycles threads=1):
    python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_carried.py IPK_Veh_Palki_Royal [more ids] [--no-render]
With no ids it does all six. Outputs go to /mnt/project-files/body-anim/props_carried/<ASSET>/ :
    <ASSET>_demo.mp4 (12 fps, rendered on twos, name burned in), <ASSET>_key.png, <ASSET>_demo.blend, <ASSET>_report.json

Studio process applied
 1. Rig layers: the GLBs are one fused mesh each, so the mesh stays one object and its loose parts (bmesh islands) are
    sorted into vertex groups: poles (islands reaching the bearer ends), body, canopy (howdah only: a height gradient so
    the posts bend), and hanging secondary parts (fringe / tassels / rope, silk or cotton curtains, marigold garlands)
    grouped by side (L/R/F/B), level (hi = hangs from the roof) and three slices along each edge so neighbouring
    tassels get different pendulum lengths and phases.  Armature: root -> carrier (poles | elephant back) ; root ->
    body -> canopy -> <cat>.<side>.<slice> spring bones.  An Armature modifier binds the mesh.
 2. Blocking -> spline -> polish: carrier key poses are authored per step (contact / down / passing for bearers, 8 poses
    per stride for the elephant's 4-beat lateral walk) as CONSTANT keys, then converted to BEZIER auto-clamped (spline),
    then polish: the body copies the carrier keys 2.5 frames (bearers) / 3 frames (elephant) later with more roll
    (it hangs from / sits on the carrier), and every secondary bone is a baked damped spring.
 3. Weight and contact: the bearer bounce is asymmetric (fast drop into the down pose 2 frames after contact, slow rise
    to the passing high), roll swaps sides each step, pitch from front/back bearers out of phase.  Forward travel is a
    constant-speed root (no wheels or feet on this prop, so no slide to measure); the report measures the actual
    body-vs-pole lag by cross-correlation, the bounce/roll amplitudes and root speed constancy.
 4. Secondary: each hanging bone is a pendulum (omega^2 = (g + a_z)/L, base acceleration of its pivot, parent rotation,
    damping 0.12-0.2) integrated per frame and baked to keys; the howdah canopy is an inverted spring on its posts.
 5. Demo: 400x400 Cycles, 8 samples (A13_SAMPLES) + denoise, threads=1, 3-point light, checker ground (so travel reads), camera
    following the root, ffmpeg drawtext overlay.
"""
import json, math, os, pathlib, shutil, subprocess, sys, time

import bpy  # noqa: E402  (bpy first: it makes bmesh/mathutils importable)
import bmesh
from mathutils import Euler, Matrix, Vector

SRC = pathlib.Path("/home/claude/mahabharat/studio/assets/india_pack/props_vehicles/glb")
OUT = pathlib.Path("/mnt/project-files/body-anim/props_carried")
FPS = 24
ASSETS = {
    "IPK_Veh_Palki_Royal": "palki", "IPK_Veh_Palki_Travel": "palki", "IPK_Veh_Doli_Bridal": "palki",
    "IPK_Veh_Howdah_Royal": "howdah", "IPK_Veh_Howdah_Silver": "howdah", "IPK_Veh_Howdah_War": "howdah",
}
HANG = {"fringe": "fringe", "rope": "fringe", "silk": "cloth", "cotton": "cloth", "flower": "garland"}
G = 9.81


# ---------------------------------------------------------------- scene / import
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    return sc


def import_asset(aid):
    bpy.ops.import_scene.gltf(filepath=str(SRC / f"{aid}.glb"))
    ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
    # bake any import transform so vertex coords are world coords (base z=0, faces -Y)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if ob.parent:
        mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
    return ob


def mat_cat(name):
    n = name.lower()
    for k, v in HANG.items():
        if k in n:
            return v
    return None


def islands(ob):
    """list of dicts: verts (indices), mn, mx, cat (hanging category or None)"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    seen = set(); out = []
    mats = [m.name if m else "" for m in ob.data.materials]
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        stack = [v0]; seen.add(v0.index); vs = []; mcount = {}
        while stack:
            v = stack.pop(); vs.append(v.index)
            for f in v.link_faces:
                mcount[f.material_index] = mcount.get(f.material_index, 0) + 1
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
        co = [bm.verts[i].co for i in vs]
        mn = Vector([min(c[i] for c in co) for i in range(3)])
        mx = Vector([max(c[i] for c in co) for i in range(3)])
        mi = max(mcount, key=mcount.get) if mcount else 0
        out.append(dict(verts=vs, mn=mn, mx=mx, mat=mats[mi] if mi < len(mats) else "", cat=None))
    bm.free()
    return out


def classify(ob, kind):
    isl = islands(ob)
    allmn = Vector([min(i["mn"][k] for i in isl) for k in range(3)])
    allmx = Vector([max(i["mx"][k] for i in isl) for k in range(3)])
    H = allmx.z - allmn.z
    ymax = max(abs(allmn.y), abs(allmx.y))
    pole_thr = 0.6 * ymax
    # body extent (no poles) for side classification
    body = [i for i in isl if not (kind == "palki" and max(abs(i["mn"].y), abs(i["mx"].y)) > pole_thr)]
    bmn = Vector([min(i["mn"][k] for i in body) for k in range(3)])
    bmx = Vector([max(i["mx"][k] for i in body) for k in range(3)])
    bc = (bmn + bmx) / 2; half = (bmx - bmn) / 2
    groups = {}
    for i in isl:
        ext = i["mx"] - i["mn"]
        cen = (i["mn"] + i["mx"]) / 2
        if kind == "palki" and (max(abs(i["mn"].y), abs(i["mx"].y)) > pole_thr or ext.y > 0.8 * 2 * ymax):
            i["grp"] = "poles"; continue
        cat = mat_cat(i["mat"])
        flat = ext.z < 0.3 * max(ext.x, ext.y) and max(ext.x, ext.y) > 0.08
        low = i["mx"].z < bmn.z + 0.3 * (bmx.z - bmn.z)
        if cat and not flat and not low:
            dx, dy = (cen.x - bc.x) / max(half.x, 1e-3), (cen.y - bc.y) / max(half.y, 1e-3)
            side = ("L" if dx > 0 else "R") if abs(dx) >= abs(dy) else ("B" if dy > 0 else "F")
            hi = i["mx"].z > bmn.z + 0.62 * (bmx.z - bmn.z)
            t = (cen.y - bmn.y) / max(2 * half.y, 1e-3) if side in "LR" else (cen.x - bmn.x) / max(2 * half.x, 1e-3)
            sl = min(2, max(0, int(t * 3)))
            name = f"{cat}.{side}{'.hi' if hi else ''}.{sl}"
            i["grp"] = name
            groups.setdefault(name, []).append(i)
        else:
            i["grp"] = "body"
    return isl, groups, dict(bmn=bmn, bmx=bmx, H=H, ymax=ymax)


# ---------------------------------------------------------------- rig
def build_rig(ob, kind, isl, groups, ext, lift):
    bmn, bmx = ext["bmn"], ext["bmx"]
    arm = bpy.data.armatures.new(f"{ob.name}_rig")
    rig = bpy.data.objects.new(f"{ob.name.replace('SM_', '')}_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones

    def bone(name, head, length=0.25, parent=None):
        b = eb.new(name); b.head = head; b.tail = Vector(head) + Vector((0, 0, length)); b.roll = 0
        if parent:
            b.parent = eb[parent]
        return b

    bone("root", (0, 0, 0), 0.5)
    cz = (bmn.z + bmx.z) / 2
    if kind == "palki":
        pz = sum((i["mn"].z + i["mx"].z) / 2 for i in isl if i["grp"] == "poles") / max(1, sum(1 for i in isl if i["grp"] == "poles"))
        bone("poles", (0, 0, pz), 0.3, "root")
        bone("body", (0, 0, pz), 0.4, "root")        # hangs from the poles at pole height
        carrier = "poles"
    else:
        bone("back", (0, 0, bmn.z), 0.3, "root")
        bone("body", (0, 0, bmn.z), 0.4, "root")
        bone("canopy", (0, 0, bmn.z + 0.55 * (bmx.z - bmn.z)), 0.3, "body")
        carrier = "back"
    canopy_z = bmn.z + 0.55 * (bmx.z - bmn.z)
    sec = {}
    for name, isls in groups.items():
        top = max(i["mx"].z for i in isls)
        cx = sum((i["mn"].x + i["mx"].x) / 2 for i in isls) / len(isls)
        cy = sum((i["mn"].y + i["mx"].y) / 2 for i in isls) / len(isls)
        hang = sum(top - i["mn"].z for i in isls) / len(isls)
        par = "canopy" if (kind == "howdah" and top > canopy_z) else "body"
        bone(name, (cx, cy, top), 0.12, par)
        sec[name] = dict(parent=par, L=max(0.08, 0.75 * hang), cat=name.split(".")[0], n=len(isls))
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.location.z = lift

    # weights
    vgs = {n: ob.vertex_groups.new(name=n) for n in ["body", "poles", "canopy"] + list(groups) if n in arm.bones}
    co = ob.data.vertices
    for i in isl:
        g = i["grp"]
        if g == "body" and kind == "howdah":
            for vi in i["verts"]:
                z = co[vi].co.z
                w = min(1.0, max(0.0, (z - (bmn.z + 0.45 * (bmx.z - bmn.z))) / (0.3 * (bmx.z - bmn.z))))
                w = w * w * (3 - 2 * w)
                if w < 1:
                    vgs["body"].add([vi], 1 - w, "REPLACE")
                if w > 0:
                    vgs["canopy"].add([vi], w, "REPLACE")
        else:
            vgs[g].add(i["verts"], 1.0, "REPLACE")
    ob.parent = rig; ob.location.z = 0  # rig object carries the lift
    ob.matrix_parent_inverse.identity()
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    return rig, carrier, sec


def fcurves(rig):
    ad = rig.animation_data
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        return action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves
    except Exception:
        return ad.action.fcurves


def key_pose(pb, f, dz=0.0, dy=0.0, pitch=0.0, roll=0.0, yaw=0.0, dx=0.0):
    """world-ish deltas -> local channels of an up-pointing bone (local X=world X, Y=world Z, Z=world -Y)"""
    pb.location = (dx, dz, -dy)
    pb.rotation_euler = (pitch, yaw, -roll)
    pb.keyframe_insert("location", frame=f)
    pb.keyframe_insert("rotation_euler", frame=f)


def set_interp(rig, names, interp):
    for fc in fcurves(rig):
        if any(f'"{n}"' in fc.data_path for n in names):
            for k in fc.keyframe_points:
                k.interpolation = interp
                if interp == "BEZIER":
                    k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            fc.update()


# ---------------------------------------------------------------- motion design
def palki_poses(f0, f1):
    """bearer walk: 2-beat bounce per step, roll swaps sides each step. Step = 12 frames (2 steps/s)."""
    S, A, R, P, Y = 12, 0.035, math.radians(1.3), math.radians(0.6), math.radians(0.35)
    poses = []
    k = 0
    for s0 in range(f0 - 2 * S, f1 + 2 * S, S):
        side = 1 if k % 2 == 0 else -1
        poses.append((s0, dict(dz=-0.35 * A, roll=0.3 * side * R, pitch=side * P * 0.5, yaw=0)))      # contact
        poses.append((s0 + 2, dict(dz=-A, roll=0.6 * side * R, pitch=side * P, yaw=side * Y * 0.5)))   # down (absorb)
        poses.append((s0 + 7, dict(dz=0.6 * A, roll=side * R, pitch=0, yaw=side * Y)))                 # passing high
        k += 1
    return poses


def howdah_poses(f0, f1):
    """elephant 4-beat lateral walk, stride 36 frames (1.5 s): 2 bumps, 1 roll, 2 pitches per stride; 8 poses/stride."""
    T, A, R, P, Y = 36, 0.045, math.radians(2.2), math.radians(0.9), math.radians(0.7)
    poses = []
    f = f0 - 2 * T
    while f <= f1 + 2 * T:
        ph = 2 * math.pi * (f - f0) / T
        poses.append((round(f, 1), dict(dz=A * math.cos(2 * ph), roll=R * math.sin(ph),
                                        pitch=P * math.sin(2 * ph + math.pi / 2), yaw=Y * math.sin(ph - 0.6),
                                        dy=-0.012 * math.sin(2 * ph))))
        f += T / 8
    return poses


def author(rig, carrier, kind, f0, f1, travel):
    rig.animation_data_create()
    act = bpy.data.actions.new("vehicle_carried_walk" if kind == "palki" else "vehicle_elephant_walk")
    rig.animation_data.action = act
    pb = rig.pose.bones
    poses = palki_poses(f0, f1) if kind == "palki" else howdah_poses(f0, f1)
    # 1. BLOCKING: stepped key poses on the carrier
    for f, p in poses:
        key_pose(pb[carrier], f, **p)
    set_interp(rig, [carrier], "CONSTANT")
    # 2. SPLINE: eased Bezier
    set_interp(rig, [carrier], "BEZIER")
    # 3. POLISH: body lags the carrier and swings a bit more (hangs / sits on cushions)
    lag = 2.5 if kind == "palki" else 3.0
    rmul = 1.3 if kind == "palki" else 1.2
    for f, p in poses:
        q = dict(p); q["roll"] = p.get("roll", 0) * rmul; q["pitch"] = p.get("pitch", 0) * 1.15
        key_pose(pb["body"], f + lag, **q)
    set_interp(rig, ["body"], "BEZIER")
    # root: constant-speed travel (palanquin) / in place on the elephant stand
    r = pb["root"]
    for f, y in ((f0 - 80, travel * (f0 - 80 - f0) / FPS), (f1 + 80, travel * (f1 + 80 - f0) / FPS)):
        r.location = (0, 0, y)  # local Z = world -Y  -> forward (-Y) is +local Z
        r.keyframe_insert("location", frame=f)
    set_interp(rig, ["root"], "LINEAR")
    return act, lag


def sim_secondary(rig, sec, kind, fs, fe):
    """bake damped springs for secondary bones, parents first (canopy, then hanging parts)."""
    sc = bpy.context.scene
    pbs = rig.pose.bones
    order = (["canopy"] if "canopy" in pbs else []) + list(sec)
    info = dict(sec)
    if "canopy" in pbs:
        info["canopy"] = dict(parent="body", L=0.9, cat="canopy", n=1)
    peaks = {}
    dt = 1.0 / FPS
    for level in ([["canopy"]] if "canopy" in pbs else []) + [list(sec)]:
        # sample pivots and parent orientation
        heads = {n: [] for n in level}; prot = {n: [] for n in level}
        frames = list(range(fs, fe + 1))
        for f in frames:
            sc.frame_set(f)
            mw = rig.matrix_world
            for n in level:
                pb = pbs[n]
                heads[n].append(mw @ pb.head)
                par = pbs[info[n]["parent"]]
                d = (par.matrix @ par.bone.matrix_local.inverted()).to_euler("XYZ")
                prot[n].append((d.x, d.y))
        for n in level:
            I = info[n]; L = I["L"]; inverted = I["cat"] == "canopy"
            zeta = {"fringe": 0.12, "garland": 0.18, "cloth": 0.22, "canopy": 0.25}[I["cat"]]
            amp = {"fringe": 0.75, "garland": 0.8, "cloth": 0.55, "canopy": 1.0}[I["cat"]]
            H = heads[n]
            ax = [0.0] * len(H); ay = [0.0] * len(H); az = [0.0] * len(H)
            for k in range(1, len(H) - 1):
                a = (H[k + 1] - 2 * H[k] + H[k - 1]) / (dt * dt)
                ax[k], ay[k], az[k] = a.x, a.y, a.z
            phi = [0.0, 0.0]; vel = [0.0, 0.0]   # relative angles about world X, world Y
            omega_k = 2 * math.pi * 2.2        # canopy post stiffness (2.2 Hz)
            pk = 0.0
            for k, f in enumerate(frames):
                px, py = prot[n][k]
                if k >= 2:
                    ppx = (prot[n][k][0] - 2 * prot[n][k - 1][0] + prot[n][k - 2][0]) / (dt * dt)
                    ppy = (prot[n][k][1] - 2 * prot[n][k - 1][1] + prot[n][k - 2][1]) / (dt * dt)
                else:
                    ppx = ppy = 0.0
                for sub in range(4):                       # 4 sub-steps per frame (semi-implicit Euler)
                    h = dt / 4
                    if inverted:
                        w2 = omega_k ** 2
                        accx = -w2 * phi[0] - 2 * zeta * omega_k * vel[0] - ppx + ay[k] / L
                        accy = -w2 * phi[1] - 2 * zeta * omega_k * vel[1] - ppy - ax[k] / L
                    else:
                        w2 = max(1.0, (G + az[k]) / L); w = math.sqrt(w2)
                        accx = -w2 * math.sin(phi[0] + px) - 2 * zeta * w * vel[0] - ppx - ay[k] / L * math.cos(phi[0] + px)
                        accy = -w2 * math.sin(phi[1] + py) - 2 * zeta * w * vel[1] - ppy + ax[k] / L * math.cos(phi[1] + py)
                    vel[0] += accx * h; vel[1] += accy * h
                    phi[0] += vel[0] * h; phi[1] += vel[1] * h
                lim = math.radians(25)
                rx = max(-lim, min(lim, phi[0] * amp)); ry = max(-lim, min(lim, phi[1] * amp))
                pb = pbs[n]
                pb.rotation_euler = (rx, 0.0, -ry)
                pb.keyframe_insert("rotation_euler", frame=f)
                if f >= 1:
                    pk = max(pk, abs(rx), abs(ry))
            peaks[n] = round(math.degrees(pk), 2)
    return peaks


# ---------------------------------------------------------------- measurement
def measure(rig, carrier, f0, f1):
    sc = bpy.context.scene
    cz, bz, broll, root = [], [], [], []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pb = rig.pose.bones
        cz.append((rig.matrix_world @ pb[carrier].head).z)
        bz.append((rig.matrix_world @ pb["body"].head).z)
        d = (pb["body"].matrix @ pb["body"].bone.matrix_local.inverted()).to_euler("XYZ")
        broll.append(math.degrees(d.y))
        root.append((rig.matrix_world @ pb["root"].head).y)
    mc = sum(cz) / len(cz); mb = sum(bz) / len(bz)
    best = (0, -1e9)
    for lag in range(0, 7):
        s = sum((cz[i] - mc) * (bz[i + lag] - mb) for i in range(len(cz) - lag)) / (len(cz) - lag)
        if s > best[1]:
            best = (lag, s)
    sp = [(root[i] - root[i + 1]) * FPS for i in range(len(root) - 1)]
    return dict(carrier_bounce_m=round(max(cz) - min(cz), 4), body_bounce_m=round(max(bz) - min(bz), 4),
                body_lag_frames_measured=best[0], body_roll_pk_deg=round(max(abs(r) for r in broll), 2),
                root_speed_mps=round(sum(sp) / len(sp), 3), root_speed_jitter_mps=round(max(sp) - min(sp), 5),
                slide_m="n/a (no wheels/feet in the asset; bearers/elephant legs not modelled)")


# ---------------------------------------------------------------- staging + render
def stage(sc, rig, ob, kind, lift, aid):
    # ground with checker so travel reads
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, -20, 0))
    gnd = bpy.context.active_object; gnd.name = "ground"
    m = bpy.data.materials.new("M_ground"); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 60
    chk.inputs["Color1"].default_value = (0.34, 0.31, 0.27, 1); chk.inputs["Color2"].default_value = (0.27, 0.25, 0.22, 1)
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.9
    gnd.data.materials.append(m)
    extra = []
    rig.data.pose_position = "REST"; bpy.context.view_layer.update()   # parent props/camera in rest space
    if kind == "howdah":   # elephant stand-in: grey barrel on the 'back' bone + 4 static pillar legs
        bmn = Vector([min((ob.matrix_world @ Vector(c))[i] for c in ob.bound_box) for i in range(3)])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
        bar = bpy.context.active_object; bar.name = "elephant_back_proxy"
        bar.scale = (1.05, 2.0, 0.95); bar.location = (0, 0.1, bmn.z - 0.88)
        bpy.ops.object.shade_smooth()
        em = bpy.data.materials.new("M_elephant_proxy"); em.use_nodes = True
        em.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.21, 0.21, 1)
        em.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
        bar.data.materials.append(em)
        bar.parent = rig; bar.parent_type = "BONE"; bar.parent_bone = "back"
        bb = rig.data.bones["back"]
        bar.matrix_parent_inverse = (rig.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))).inverted()
        for x in (-0.6, 0.6):
            for y in (-1.15, 1.25):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=lift - 0.4, location=(x, y, (lift - 0.4) / 2))
                leg = bpy.context.active_object; leg.data.materials.append(em); extra.append(leg)
        extra.append(bar)
    # bounds (rest) for camera
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    if kind == "howdah":
        pts += [Vector((0, 0, lift - 1.0))]   # frame the howdah plus the top of the elephant's back
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (mn + mx) / 2; rad = (mx - mn).length / 2
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 40
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    fov = 2 * math.atan(18 / cam_d.lens)
    dist = rad / math.sin(fov / 2) * (0.86 if kind == "palki" else 0.95)
    d = Vector((0.62, -0.72, 0.30)).normalized()
    cam.location = ctr + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    # follow the root's travel (child of the root bone; rest == frame 1 for the root)
    bpy.context.view_layer.update()
    mw = cam.matrix_world.copy()
    cam.parent = rig; cam.parent_type = "BONE"; cam.parent_bone = "root"
    cam.matrix_world = mw
    # 3-point light
    def light(name, typ, energy, loc, size=3):
        ld = bpy.data.lights.new(name, typ); ld.energy = energy
        if typ == "AREA":
            ld.size = size
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (ctr - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lo.parent = cam; lo.matrix_parent_inverse = cam.matrix_world.inverted()
        return lo
    s = rad / 3
    light("key", "AREA", 1400 * s * s, ctr + Vector((5, -5, 6)) * s, 4 * s)
    light("fill", "AREA", 450 * s * s, ctr + Vector((-6, -3, 3)) * s, 5 * s)
    light("rim", "AREA", 1000 * s * s, ctr + Vector((-2, 6, 5)) * s, 3 * s)
    rig.data.pose_position = "POSE"; bpy.context.view_layer.update()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.45, 0.5, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    return cam


def render(sc, out, aid, f0, f1):
    r = sc.render
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("A13_SAMPLES", "8"))
    r.threads_mode = "FIXED"; r.threads = 1
    r.resolution_x = r.resolution_y = 400; r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, 2
    frames = out / "frames"; frames.mkdir(parents=True, exist_ok=True)
    r.filepath = str(frames / "f_")
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    t = time.time()
    try:
        bpy.ops.render.render(animation=True)
    except Exception as e:
        print("denoise render failed, retry without:", e)
        sc.cycles.use_denoising = False
        bpy.ops.render.render(animation=True)
    rt = time.time() - t
    imgs = sorted(frames.glob("f_*.png"))
    seq = out / "seq"; seq.mkdir(exist_ok=True)
    for k, p in enumerate(imgs):
        shutil.copy(p, seq / f"s_{k:04d}.png")
    shutil.copy(imgs[len(imgs) // 2], out / f"{aid}_key.png")
    mp4 = out / f"{aid}_demo.mp4"
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    vf = (f"drawtext=fontfile={font}:text='{aid}':x=10:y=h-30:fontsize=16:fontcolor=white:"
          f"box=1:boxcolor=black@0.5:boxborderw=5")
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(seq / "s_%04d.png"),
                    "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
    # burn the id into the key still too
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-i", str(out / f"{aid}_key.png"), "-vf", vf,
                    str(out / f"{aid}_key_tmp.png")], check=True)
    os.replace(out / f"{aid}_key_tmp.png", out / f"{aid}_key.png")
    shutil.rmtree(seq)
    shutil.rmtree(frames)
    return round(rt, 1), len(imgs)


def run(aid, do_render=True):
    t0 = time.time()
    kind = ASSETS[aid]
    sc = reset()
    ob = import_asset(aid)
    isl, groups, ext = classify(ob, kind)
    lift = 0.7 if kind == "palki" else 2.55
    rig, carrier, sec = build_rig(ob, kind, isl, groups, ext, lift)
    f0, f1 = 1, 48 if kind == "palki" else 60          # 2 s (two bearer strides) / 2.5 s
    travel = 1.3 if kind == "palki" else 0.0
    act, lag = author(rig, carrier, kind, f0, f1, travel)
    peaks = sim_secondary(rig, sec, kind, f0 - 40, f1 + 2)
    meas = measure(rig, carrier, f0, f1)
    stage(sc, rig, ob, kind, lift, aid)
    sc.frame_start, sc.frame_end = f0, f1
    out = OUT / aid; out.mkdir(parents=True, exist_ok=True)
    blend = out / f"{aid}_demo.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    rep = dict(asset=aid, source=str(SRC / f"{aid}.glb"), kind=kind, rig=f"armature {rig.name}: " + ", ".join(b.name for b in rig.data.bones if "." not in b.name) + f" + {len(sec)} spring bones",
               islands=len(isl), secondary_groups={k: v["n"] for k, v in sec.items()}, action=act.name,
               frames=[f0, f1], authored_body_lag_frames=lag, secondary_peak_deg=peaks, **meas, blend=str(blend))
    if do_render:
        rt, n = render(sc, out, aid, f0, f1)
        rep.update(render_s=rt, rendered_frames=n, mp4=str(out / f"{aid}_demo.mp4"), key=str(out / f"{aid}_key.png"))
    rep["total_s"] = round(time.time() - t0, 1)
    (out / f"{aid}_report.json").write_text(json.dumps(rep, indent=1))
    print("REPORT", json.dumps({k: v for k, v in rep.items() if k not in ("secondary_groups", "secondary_peak_deg")}))
    print("SEC_PEAK_MAX", max(peaks.values()) if peaks else None, "n_sec", len(peaks))
    return rep


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    nr = "--no-render" in args
    ids = [a for a in args if not a.startswith("--")] or list(ASSETS)
    for a in ids:
        run(a, not nr)
