"""Body-animation pass A10, group props_game: mechanical rigs and motion demos for the three Kurukshetra game props.

  python3 -I props_game.py [ratha] [gandiva] [gada] [--samples 6] [--step N] [--no-render] [--test]
          [--out /mnt/project-files/body-anim/props_game]

Sources (read only): world/kurukshetra/game_props/KRK_*/SM_KRK_*.blend. Nothing in the repo is written.
Outputs per asset: OUT/<ASSET>/<ASSET>_demo.mp4, <ASSET>_key.png, <ASSET>_demo.blend, <ASSET>_metrics.json.

Studio process applied (see the body-anim brief):
  rig layer     simple mechanical armature per prop, root at the base / grip, one bone per moving part. The fused
                game mesh is split by loose parts (classified by position and shape) into one object per bone;
                deforming parts (flag, bow limbs, string) keep blended weights. Ideas follow production/props.py
                (Varsha's prop stage): wheel discs from the UCX hulls, flag chain on the biggest high sheet,
                bow limb chain + Stretch-To string halves aimed at a nock bone.
  blocking      key poses on a few frames, kept as the stepped action <category>_<move>_blocking (fake user).
  spline        the same keys through clamped Hermite splines (auto-clamped handles, per-key tangent overrides
                for impacts), baked to every frame into the action <category>_<move>.
  polish        overlap offsets down chains, follow-through, damped springs (chariot box rock and heave, flag,
                string vibration, limb recoil, mace recoil), moving holds.
  contact       chariot wheels roll with world angle = centre arc length / radius over a real terrain bump and
                the slip of the contact point is measured on the evaluated rig; bow string length is held by
                solving the limb bend; the mace impact is solved so the head lands exactly on the target block.

ArjunaRatha  root -> chassis (pitch / heave from the two axle heights over the terrain) -> wheel.L/.R (rear),
             wheel_front.L/.R, pole (pole + yoke); chassis -> body (cabin on a damped rock spring) -> flag.001-004.
Gandiva      grip -> limb_upper(.001 .002), limb_lower(.001 .002), nock; string_upper/lower (Stretch To nock).
BhimaGada    root (ground) -> grip (whole mace, rigid); swing driven by an invisible shoulder/arm arc.
"""
import json, math, os, pathlib, shutil, subprocess, sys, time

PROD = "/home/claude/mahabharat/studio/tools/blender/production"
sys.path.insert(0, PROD)
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, Quaternion

import props  # read-only reuse: coords(), loose_parts(), find_wheels()

SRC = "/home/claude/mahabharat/world/kurukshetra/game_props"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
T0 = time.time()


def log(*a):
    print(f"[props_game {time.time() - T0:6.1f}s]", *a, flush=True)


# ---- splines ------------------------------------------------------------------------------------------------------
class Curve:
    """Clamped cubic Hermite through key poses (like Blender's auto-clamped Bezier handles).
    keys: (frame, value) or (frame, value, {'tin': slope, 'tout': slope}) with slopes in value per frame."""

    def __init__(self, keys):
        ks = sorted(keys, key=lambda k: k[0])
        self.f = [k[0] for k in ks]; self.v = [k[1] for k in ks]
        n = len(ks); m = [0.0] * n
        for i in range(1, n - 1):
            d0 = (self.v[i] - self.v[i - 1]) / (self.f[i] - self.f[i - 1])
            d1 = (self.v[i + 1] - self.v[i]) / (self.f[i + 1] - self.f[i])
            m[i] = 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)
        self.tin = list(m); self.tout = list(m)
        for i, k in enumerate(ks):
            if len(k) > 2:
                self.tin[i] = k[2].get("tin", self.tin[i]); self.tout[i] = k[2].get("tout", self.tout[i])

    def __call__(self, x):
        f, v = self.f, self.v
        if x <= f[0]: return v[0]
        if x >= f[-1]: return v[-1]
        i = max(j for j in range(len(f) - 1) if f[j] <= x)
        h = f[i + 1] - f[i]; t = (x - f[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * v[i] + (t ** 3 - 2 * t ** 2 + t) * h * self.tout[i]
                + (-2 * t ** 3 + 3 * t ** 2) * v[i + 1] + (t ** 3 - t ** 2) * h * self.tin[i + 1])

    def step(self, x):
        return [v for fr, v in zip(self.f, self.v) if fr <= x][-1] if x >= self.f[0] else self.v[0]


def Rx(a, about=(0, 0, 0)):
    p = Vector(about)
    return Matrix.Translation(p) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-p)


def Rz(a, about=(0, 0, 0)):
    p = Vector(about)
    return Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-p)


def T(x, y, z):
    return Matrix.Translation((x, y, z))


# ---- scene / rig helpers -------------------------------------------------------------------------------------------
def open_asset(name, keep_ucx=False):
    bpy.ops.wm.open_mainfile(filepath=f"{SRC}/{name}/SM_{name}.blend")
    for o in list(bpy.data.objects):
        if o.name.startswith("UCX_") and not keep_ucx:
            bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.fps = 24; sc.frame_start = 1
    return bpy.data.objects[f"SM_{name}"]


def select_only(o):
    bpy.context.view_layer.update()
    for x in bpy.context.scene.objects:
        if x is not None:
            x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o


def part_table(me):
    co = props.coords(me); lab = props.loose_parts(me); k = int(lab.max()) + 1
    lo = np.full((k, 3), np.inf); hi = np.full((k, 3), -np.inf)
    np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
    return co, lab, k, lo, hi, (lo + hi) / 2, hi - lo


def split_by_label(o, vlabel, names, keep):
    """separate the mesh into one object per label (whole loose parts); label `keep` stays in o. Returns name->obj"""
    me = o.data
    a = me.attributes.new("bone_id", "INT", "POINT"); a.data.foreach_set("value", vlabel.astype(np.int32))
    out = {names[keep]: o}
    bpy.context.scene.tool_settings.mesh_select_mode = (True, False, False)
    for li, nm in enumerate(names):
        if li == keep:
            continue
        me = o.data
        lab = np.empty(len(me.vertices), np.int32); me.attributes["bone_id"].data.foreach_get("value", lab)
        vs = lab == li
        if not vs.any():
            continue
        ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2)
        lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
        ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_start", ls)
        me.vertices.foreach_set("select", vs); me.edges.foreach_set("select", vs[ev].all(1))
        me.polygons.foreach_set("select", np.logical_and.reduceat(vs[lv], ls))
        select_only(o)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.separate(type="SELECTED"); bpy.ops.object.mode_set(mode="OBJECT")
        new = [x for x in bpy.context.selected_objects if x is not o][0]
        new.name = f"{o.name}_{nm}"; new.data.name = new.name
        out[nm] = new
    return out


def new_armature(name, bones, loc=(0, 0, 0)):
    """bones: list of (name, head, tail, parent)"""
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.scene.collection.objects.link(arm)
    arm.location = loc; arm.show_in_front = True
    select_only(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for nm, h, t, par in bones:
        e = eb.new(nm); e.head, e.tail = Vector(h), Vector(t); e.roll = 0
        if par: e.parent = eb[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def bind(o, arm, groups):
    """groups: {bone: (vertex indices, weights) or 'ALL'}"""
    for nm, val in groups.items():
        g = o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm)
        if isinstance(val, str):
            g.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        else:
            idx, w = val
            w = np.round(np.asarray(w, float), 3)
            for wv in np.unique(w):
                if wv > 1e-3:
                    g.add(np.asarray(idx)[w == wv].tolist(), float(wv), "REPLACE")
    o.parent = arm; o.matrix_parent_inverse = Matrix.Identity(4)          # mesh lives in armature space
    md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm


class Baker:
    """turns desired armature-space bone matrices into keyed local transforms (quaternion continuity kept)"""

    def __init__(self, arm):
        self.arm = arm; self.prev = {}

    def apply(self, P, frame, bones=None):
        arm = self.arm
        for pb in arm.pose.bones:
            if pb.name not in P or (bones and pb.name not in bones):
                continue
            b = pb.bone
            Rb = b.matrix_local
            if b.parent:
                Pp = P.get(b.parent.name, b.parent.matrix_local)
                basis = Rb.inverted() @ b.parent.matrix_local @ Pp.inverted() @ P[pb.name]
            else:
                basis = Rb.inverted() @ P[pb.name]
            loc, q, _ = basis.decompose()
            pq = self.prev.get(pb.name)
            if pq is not None and pq.dot(q) < 0:
                q.negate()
            self.prev[pb.name] = q.copy()
            pb.location = loc; pb.rotation_quaternion = q
            pb.keyframe_insert("location", frame=frame); pb.keyframe_insert("rotation_quaternion", frame=frame)


def bake(arm, posefn, frames, action_name, stepped=False):
    """posefn(frame) -> {bone: armature-space matrix}. stepped=True keys with CONSTANT interpolation (blocking)."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = "CONSTANT" if stepped else "BEZIER"
    act = bpy.data.actions.new(action_name)
    arm.animation_data_create(); arm.animation_data.action = act
    bk = Baker(arm)
    for f in frames:
        bk.apply(posefn(f), f)
    prefs.keyframe_new_interpolation_type = old
    act.use_fake_user = True
    return act


def rest(arm, nm):
    return arm.data.bones[nm].matrix_local.copy()


# ---- look: ground, lights, camera, render ------------------------------------------------------------------------
def mat_simple(name, col, rough=0.7, metal=0.0, checker=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1); bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if checker:
        nt = m.node_tree
        ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = checker
        ck.inputs["Color1"].default_value = (*col, 1)
        ck.inputs["Color2"].default_value = (col[0] * 0.82, col[1] * 0.82, col[2] * 0.82, 1)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def ground(size_x, size_y, cy=0.0, h=None, res=0.08, checker=1.0):
    nx = max(2, int(size_x / 0.5)); ny = max(2, int(size_y / res)) if h else 2
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1)
    g = bpy.context.active_object; g.name = "demo_ground"
    co = props.coords(g.data)
    co[:, 0] *= size_x; co[:, 1] = co[:, 1] * size_y + cy
    if h:
        co[:, 2] = h(co[:, 1])
    g.data.vertices.foreach_set("co", co.ravel())
    g.data.update()
    for p in g.data.polygons:
        p.use_smooth = True
    g.data.materials.append(mat_simple("M_demo_ground", (0.36, 0.34, 0.31), 0.85, checker=checker))
    return g


def lights(target, dist, key_az=-35, key_el=45):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.55, 0.58, 0.62, 1); bg.inputs[1].default_value = 0.35       # fill (sky)
    def sun(nm, az, el, e, col):
        L = bpy.data.lights.new(nm, "SUN"); L.energy = e; L.color = col; L.angle = math.radians(4)
        o = bpy.data.objects.new(nm, L); sc.collection.objects.link(o)
        o.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    sun("demo_key", key_az, key_el, 3.2, (1.0, 0.95, 0.88))
    sun("demo_rim", key_az + 165, 25, 2.2, (0.85, 0.9, 1.0))
    A = bpy.data.lights.new("demo_fill", "AREA"); A.energy = 60 * dist * dist; A.size = dist
    o = bpy.data.objects.new("demo_fill", A); sc.collection.objects.link(o)
    t = Vector(target); d = Vector((math.cos(math.radians(key_az + 270)), math.sin(math.radians(key_az + 270)), 0.3)).normalized()
    o.location = t + d * dist * 1.5
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("demo_cam", bpy.data.cameras.new("demo_cam")); sc.collection.objects.link(cam)
    cam.data.lens = lens; cam.data.clip_end = 300
    tgt = bpy.data.objects.new("demo_cam_target", None); sc.collection.objects.link(tgt)
    cam.location = loc; tgt.location = target
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    sc.camera = cam
    return cam, tgt


def render_setup(samples):
    sc = bpy.context.scene; r = sc.render
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    r.threads_mode = "FIXED"; r.threads = 1
    r.resolution_x = r.resolution_y = 400; r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"; r.use_persistent_data = True
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        pass


def render_clip(ident, out, fs, fe, step, key_frame, label, samples, test=False):
    sc = bpy.context.scene
    render_setup(samples)
    fr = pathlib.Path(f"/tmp/props_game_frames/{ident}"); shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True)
    t = time.time()
    if test is not False:
        for kf in ([key_frame] + list(test)) if isinstance(test, (list, tuple)) else [key_frame]:
            sc.frame_set(kf); sc.render.filepath = str(out / f"{ident}_test_{kf:03d}.png")
            bpy.ops.render.render(write_still=True)
        return dict(test_dir=str(out), seconds=round(time.time() - t, 1))
    sc.frame_start, sc.frame_end, sc.frame_step = fs, fe, step
    sc.render.filepath = str(fr / "f_")
    bpy.ops.render.render(animation=True)
    secs = time.time() - t
    files = sorted(fr.glob("f_*.png"))
    fps = 24 // step
    mp4 = out / f"{ident}_demo.mp4"
    txt = f"{ident}  {label}".replace(":", "\\:")
    vf = (f"drawtext=fontfile={FONT}:text='{txt}':x=10:y=10:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=5")
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-pattern_type", "glob",
                    "-i", str(fr / "f_*.png"), "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    "-threads", "1", str(mp4)], check=True)
    near = min(files, key=lambda p: abs(int(p.stem[2:]) - key_frame))
    key = out / f"{ident}_key.png"
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-i", str(near), "-vf", vf, str(key)], check=True)
    shutil.rmtree(fr, ignore_errors=True)
    return dict(mp4=str(mp4), key_png=str(key), frames_rendered=len(files), playback_fps=fps,
                render_seconds=round(secs, 1), sec_per_frame=round(secs / max(1, len(files)), 2))


# ==== ArjunaRatha ==================================================================================================
BUMP_Y0, BUMP_A, BUMP_W = -3.6, 0.15, 0.45


def terrain(y):
    y = np.asarray(y, float)
    return BUMP_A * np.exp(-((y - BUMP_Y0) / BUMP_W) ** 2)


def wheel_centre_height(yc, r):
    """exact rolling contact: height of a wheel's centre resting on the terrain profile at centre y"""
    x = np.linspace(yc - r, yc + r, 801)
    return float(np.max(terrain(x) + np.sqrt(np.maximum(r * r - (x - yc) ** 2, 0))))


def build_ratha(ident):
    o = open_asset(ident, keep_ucx=True)
    me = o.data
    co, lab, k, lo, hi, cen, ext = part_table(me)
    hulls = [h for h in bpy.data.objects if h.name.startswith("UCX_")]   # wheel discs come from the collision hulls
    wheels = props.find_wheels(o, hulls)
    for h in hulls:
        bpy.data.objects.remove(h, do_unlink=True)
    log("wheels", [(np.round(c, 2).tolist(), round(float(r), 3)) for c, r, t in wheels])
    names = ["body", "chassis", "pole", "flag"]
    part = np.zeros(k, int)                                   # 0 body
    axle_ys = sorted({round(float(c[1]), 2) for c, r, t in wheels})
    rmax = {y: max(r for c, r, t in wheels if round(float(c[1]), 2) == y) for y in axle_ys}
    rear_y = max(axle_ys, key=lambda y: rmax[y])
    wheel_info = []
    for c, r, t in wheels:
        side = "L" if c[0] > 0 else "R"
        nm = f"wheel.{side}" if round(float(c[1]), 2) == rear_y else f"wheel_front.{side}"
        names.append(nm); li = len(names) - 1
        dx = np.abs(co[:, 0] - c[0]); rad = np.hypot(co[:, 1] - c[1], co[:, 2] - c[2])
        pdx = np.zeros(k); np.maximum.at(pdx, lab, dx)
        prad = np.zeros(k); np.maximum.at(prad, lab, rad)
        inside = (pdx < 0.3) & (prad < 1.06 * r) & (part == 0)
        part[inside] = li
        # rolling radius = the hub's height over the ground at rest (the hull disc is 1 cm bigger: the rim sinks 1 cm)
        wheel_info.append(dict(bone=nm, centre=[float(x) for x in c], radius=float(c[2]), hull_radius=float(r),
                               parts=int(inside.sum()),
                               verts=int(np.isin(lab, np.nonzero(inside)[0]).sum())))
    # axles: wide, low parts on an axle line -> chassis
    for y in axle_ys:
        zc = [c[2] for c, r, t in wheels if round(float(c[1]), 2) == y][0]
        ax = (ext[:, 0] > 1.8) & (np.abs(cen[:, 1] - y) < 0.25) & (np.abs(cen[:, 2] - zc) < 0.3) & (part == 0)
        part[ax] = 1
    front = min(c[1] - r for c, r, t in wheels)
    part[(cen[:, 1] < front - 0.1) & (part == 0)] = 2          # pole and yoke ahead of the front wheels
    srt = np.sort(ext, axis=1)
    sheet = (srt[:, 0] < 0.2 * srt[:, 1]) & (srt[:, 1] > 0.4) & (cen[:, 2] > 0.65 * co[:, 2].max()) & (part == 0)
    flag = None
    if sheet.any():
        cand = np.nonzero(sheet)[0]; flag = int(cand[np.argmax(srt[cand, 1] * srt[cand, 2])]); part[flag] = 3
    vlab = part[lab]
    counts = {names[i]: int((vlab == i).sum()) for i in range(len(names))}
    log("verts per part-group", counts)
    # flag chain geometry (from the flag part, before splitting)
    fl = None
    if flag is not None:
        fco = co[lab == flag]
        a0, a1 = float(fco[:, 1].min()), float(fco[:, 1].max())
        mid = (co[:, 1].max() + co[:, 1].min()) / 2
        if abs(a1 - mid) < abs(a0 - mid):
            a0, a1 = a1, a0
        fl = dict(a0=a0, a1=a1, z=float(np.median(fco[:, 2])), x=float(np.median(fco[:, 0])))
    objs = split_by_label(o, vlab, names, keep=0)
    zc_rear = [c[2] for c, r, t in wheels if round(float(c[1]), 2) == rear_y][0]
    bones = [("root", (0, 0, 0), (0, -1.0, 0), None),
             ("chassis", (0, 0, 0), (0, 0, 0.8), "root"),
             ("body", (0, rear_y, zc_rear), (0, rear_y, zc_rear + 0.8), "chassis"),
             ("pole", (0, front, 1.0), (0, float(co[:, 1].min()) + 0.3, 1.45), "chassis")]
    for w in wheel_info:
        c = w["centre"]; s = 1 if c[0] > 0 else -1
        bones.append((w["bone"], tuple(c), (c[0] + s * 0.3, c[1], c[2]), "chassis"))
    N = 4
    if fl:
        for i in range(N):
            y0 = fl["a0"] + (fl["a1"] - fl["a0"]) * i / N; y1 = fl["a0"] + (fl["a1"] - fl["a0"]) * (i + 1) / N
            bones.append((f"flag.{i + 1:03d}", (fl["x"], y0, fl["z"]), (fl["x"], y1, fl["z"]), "body" if i == 0 else f"flag.{i:03d}"))
    arm = new_armature(f"{ident}_rig", bones)
    for nm, ob in objs.items():
        if nm == "flag":
            fc = props.coords(ob.data)
            s = (fc[:, 1] - fl["a0"]) / (fl["a1"] - fl["a0"]) * N
            W = np.zeros((len(fc), N + 1))
            W[:, 0] = np.clip(1 - s / 0.5, 0, 1)
            for i in range(N):
                W[:, i + 1] = np.clip(1 - np.abs(s - (i + 0.5)), 0, 1)
            W[s > N - 0.5, N] = 1
            W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
            idx = np.arange(len(fc))
            bind(ob, arm, {bn: (idx, W[:, j]) for j, bn in enumerate(["body"] + [f"flag.{i + 1:03d}" for i in range(N)])})
        else:
            bind(ob, arm, {nm: "ALL"})
    return arm, objs, wheel_info, fl, counts


def anim_ratha(arm, wheel_info, fl):
    F0, F1 = 1, 72
    D = Curve([(1, 0.0), (6, -0.04), (12, 0.05), (40, 2.9), (58, 5.0), (72, 5.6)])   # travel (m) toward -Y
    yr = [w["centre"][1] for w in wheel_info if w["bone"].startswith("wheel.")][0]
    yf = [w["centre"][1] for w in wheel_info if w["bone"].startswith("wheel_front")][0]
    rr = [w for w in wheel_info if w["bone"].startswith("wheel.")][0]
    rf = [w for w in wheel_info if w["bone"].startswith("wheel_front")][0]
    zr, zf = rr["centre"][2], rf["centre"][2]
    frames = np.arange(F0, F1 + 1)
    # chassis pitch / heave from the two axle heights (exact rolling contact), 2 fixed-point passes for the y shift
    def chassis(f, stepped=False):
        d = D.step(f) if stepped else D(f)
        p, dz = 0.0, 0.0
        for _ in range(3):
            M = T(0, -d, dz) @ Rx(p)
            cr = M @ Vector((0, yr, zr)); cf = M @ Vector((0, yf, zf))
            tr = wheel_centre_height(cr.y, rr["radius"]) + (zr - rr["radius"])   # target centre heights
            tf = wheel_centre_height(cf.y, rf["radius"]) + (zf - rf["radius"])
            p = math.atan2(tr - tf, yr - yf) - math.atan2(zr - zf, yr - yf)
            M0 = T(0, -d, 0) @ Rx(p)
            dz = (tr - (M0 @ Vector((0, yr, zr))).z + tf - (M0 @ Vector((0, yf, zf))).z) / 2
        return d, p, dz, T(0, -d, dz) @ Rx(p)
    ch = {int(f): chassis(f) for f in frames}
    # world-space wheel spin = centre arc length / radius  (rolling without slip)
    spin = {w["bone"]: {} for w in wheel_info}
    for w in wheel_info:
        c = Vector(w["centre"]); s = 0.0; prev = None
        for f in frames:
            pos = ch[int(f)][3] @ c
            if prev is not None:
                ds = (pos - prev); s += math.copysign(math.hypot(ds.y, ds.z), -ds.y)
            prev = pos; spin[w["bone"]][int(f)] = s / w["radius"]
    # polish: cabin rock + heave springs driven by chassis acceleration / pitch acceleration (box lags the chassis)
    dt = 1 / 24
    acc = {int(f): (D(f + 1) - 2 * D(f) + D(f - 1)) / dt ** 2 for f in frames}
    pacc = {int(f): (ch.get(int(f) + 1, ch[int(f)])[1] - 2 * ch[int(f)][1] + ch.get(int(f) - 1, ch[int(f)])[1]) / dt ** 2 for f in frames}
    zacc = {int(f): (ch.get(int(f) + 1, ch[int(f)])[2] - 2 * ch[int(f)][2] + ch.get(int(f) - 1, ch[int(f)])[2]) / dt ** 2 for f in frames}
    w0, zeta = 2 * math.pi * 1.8, 0.3
    b = bv = zb = zv = 0.0; rock = {}; heave = {}
    for f in frames:
        for _ in range(10):
            h = dt / 10
            ba = -w0 * w0 * b - 2 * zeta * w0 * bv - 0.85 * acc[int(f)] - 0.6 * pacc[int(f)]
            za = -w0 * w0 * zb - 2 * zeta * w0 * zv - 0.5 * zacc[int(f)]
            bv += ba * h; b += bv * h; zv += za * h; zb += zv * h
        rock[int(f)] = max(-0.05, min(0.05, b)); heave[int(f)] = max(-0.05, min(0.05, zb))
    vmax = max((D(f + 1) - D(f - 1)) / 2 * 24 for f in frames)
    pivot = (0, yr, zr)

    def pose(f, stepped=False):
        f = int(f)
        d, p, dz, Mch = chassis(f, True) if stepped else ch[f]
        P = {"root": T(0, -d, 0) @ rest(arm, "root"), "chassis": Mch @ rest(arm, "chassis"),
             "pole": Mch @ rest(arm, "pole")}
        for w in wheel_info:
            c = w["centre"]
            if stepped:
                ang = (d / w["radius"])                         # blocking: flat-ground estimate
            else:
                ang = spin[w["bone"]][f]
            P[w["bone"]] = Mch @ Rx(ang - p, c) @ rest(arm, w["bone"])
        Mb = Mch if stepped else Mch @ Rx(rock[f], pivot) @ T(0, 0, heave[f])
        P["body"] = Mb @ rest(arm, "body")
        if fl:
            v = 0.0 if stepped else (D(f + 1) - D(f - 1)) / 2 * 24
            sp = max(0.0, min(1.0, abs(v) / vmax))
            M = Mb
            for i in range(4):
                nm = f"flag.{i + 1:03d}"
                head = arm.data.bones[nm].head_local
                wz = (0.35, 0.6, 0.85, 1.0)[i]
                if stepped:
                    az, ax = 0.0, -0.08 * (1 - sp)
                else:
                    t = f / 24
                    az = (0.05 + 0.13 * sp) * wz * math.sin(2 * math.pi * (1.1 + 0.9 * sp) * t - 0.9 * i)
                    lagf = f - 2 * i                             # overlap: 2 frames per link
                    al = acc.get(max(F0, min(F1, lagf)), 0.0)
                    ax = -0.08 * (1 - sp) + 0.012 * al * wz
                M = M @ Rz(az, head) @ Rx(ax, head)
                P[nm] = M @ rest(arm, nm)
        return P

    blk_frames = [1, 6, 12, 26, 40, 50, 58, 66, 72]
    bake(arm, lambda f: pose(f, True), blk_frames, "prop_ratha_roll_blocking", stepped=True)
    act = bake(arm, pose, list(frames), "prop_ratha_roll")
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = F0, F1
    return act, D, ch


def measure_ratha(arm, wheel_info, F0=1, F1=72, h=0.1):
    """slip of the material point at each wheel's ground contact, read back from the evaluated rig
    (velocity by central difference over +-h frame, so the measurement itself adds only ~r*(w*h)^3/6)"""
    sc = bpy.context.scene

    def mats_at(t):
        f = math.floor(t); sc.frame_set(int(f), subframe=float(t - f))
        return {w["bone"]: (arm.matrix_world @ arm.pose.bones[w["bone"]].matrix @
                            arm.data.bones[w["bone"]].matrix_local.inverted()).copy() for w in wheel_info}
    ys = np.linspace(-30, 15, 45001); zs = terrain(ys)
    acc = {w["bone"]: dict(tot=0.0, mx=0.0, gap=0.0, trav=0.0) for w in wheel_info}
    for f in range(F0 + 1, F1):
        Mm, M0, Mp = mats_at(f - h), mats_at(f), mats_at(f + h)
        for w in wheel_info:
            nm = w["bone"]; c0 = Vector(w["centre"]); r = w["radius"]; a = acc[nm]
            c = M0[nm] @ c0
            dd = np.hypot(ys - c.y, zs - c.z); i = int(np.argmin(dd))
            q = Vector((c.x, ys[i], zs[i]))                  # contact point on the terrain
            a["gap"] = max(a["gap"], abs(float(dd[i]) - r))
            m = M0[nm].inverted() @ q                         # material point of the rim at contact
            v = (Mp[nm] @ m - Mm[nm] @ m) / (2 * h)           # metres per frame
            tng = Vector((0, 1, float(zs[min(i + 1, len(ys) - 1)] - zs[max(i - 1, 0)]) / (ys[2] - ys[0]))).normalized()
            sl = abs(v.dot(tng)); a["tot"] += sl; a["mx"] = max(a["mx"], sl)
            a["trav"] += ((Mp[nm] @ c0) - (Mm[nm] @ c0)).length / (2 * h)
    return {nm: dict(slip_total_mm=round(a["tot"] * 1000, 2), slip_max_mm_per_frame=round(a["mx"] * 1000, 3),
                     centre_travel_m=round(a["trav"], 3), slip_pct_of_travel=round(100 * a["tot"] / max(a["trav"], 1e-9), 3),
                     contact_gap_max_mm=round(a["gap"] * 1000, 2)) for nm, a in acc.items()}


def do_ratha(args, out):
    ident = "KRK_ArjunaRatha"
    t = time.time()
    arm, objs, wheel_info, fl, counts = build_ratha(ident)
    act, D, ch = anim_ratha(arm, wheel_info, fl)
    g = ground(14, 34, cy=-5, h=terrain, res=0.05, checker=1.0)
    lights((0, -3, 2.5), 10)
    cam, tgt = camera((10.5, -4.5, 3.6), (0, -1, 2.4), lens=30)
    # follow camera with a 5-frame lag (moving hold on the framing)
    sm = None
    for f in range(1, 73):
        cy = -0.9 - D(f); sm = cy if sm is None else sm + (cy - sm) * 0.22
        tgt.location = (0, sm, 2.2); tgt.keyframe_insert("location", frame=f)
        cam.location = (9.2, sm - 3.6, 3.3); cam.keyframe_insert("location", frame=f)
    meas = measure_ratha(arm, wheel_info)
    pitch = [math.degrees(ch[f][1]) for f in ch]; heave = [ch[f][2] for f in ch]
    info = dict(asset=ident, source=f"{SRC}/{ident}/SM_{ident}.blend", rig="mechanical armature (split by loose parts)",
                bones=[b.name for b in arm.data.bones], objects={k: v.name for k, v in objs.items()},
                verts_per_group=counts, wheels=wheel_info, flag_chain=bool(fl),
                actions=["prop_ratha_roll (1-72, baked spline+polish)", "prop_ratha_roll_blocking (stepped keys)"],
                travel_m=round(D(72), 3), terrain_bump=dict(y=BUMP_Y0, height=BUMP_A, width=BUMP_W),
                chassis_pitch_deg=[round(min(pitch), 2), round(max(pitch), 2)],
                chassis_heave_m=[round(min(heave), 3), round(max(heave), 3)], wheel_slip=meas,
                build_seconds=round(time.time() - t, 1))
    log(json.dumps(meas))
    return info, (1, 72, args.step or 2, 46, "prop_ratha_roll: wheels roll, no slide")


# ==== Gandiva ======================================================================================================
BOW_Z = 1.25
J = [(0.015, 0.22), (0.055, 0.45), (0.13, 0.70)]               # (y, z) limb joints, upper side
TIP = (0.085, 1.04)
CONTACT = (0.224, 0.941)                                       # where the string leaves the recurve
NOCK0 = (0.224, 0.0)
KBEND = (0.10, 0.20, 0.26)                                     # rad per unit bend, joint 0..2


def limb_point(pt, s, sign=1, lag=(0, 0, 0)):
    """forward kinematics of a point on the last limb segment for bend s (per joint s-lag offsets allowed)"""
    y, z = pt[0], pt[1] * sign
    for j in (2, 1, 0):
        a = -KBEND[j] * (s[j] if isinstance(s, (list, tuple)) else s) * sign
        jy, jz = J[j][0], J[j][1] * sign
        dy, dz = y - jy, z - jz
        y, z = jy + dy * math.cos(a) - dz * math.sin(a), jz + dy * math.sin(a) + dz * math.cos(a)
    return y, z


L_STRING = math.hypot(CONTACT[0] - NOCK0[0], CONTACT[1] - NOCK0[1])


def solve_bend(d):
    """bend s so the string half keeps its rest length with the nock pulled d metres toward the archer (+Y)"""
    lo, hi = -1.5, 4.0
    for _ in range(60):
        s = (lo + hi) / 2
        cy, cz = limb_point(CONTACT, s)
        if math.hypot(cy - (NOCK0[0] + d), cz) > L_STRING:
            lo = s
        else:
            hi = s
    return (lo + hi) / 2


def build_gandiva(ident):
    o = open_asset(ident)
    me = o.data
    co, lab, k, lo, hi, cen, ext = part_table(me)
    # the string is the thin part spanning the bow's height; the serving is the short part on the string line
    string = int(np.argmax(np.where(ext[:, 0] < 0.02, ext[:, 2], 0)))
    serving = [i for i in range(k) if i != string and ext[i, 0] < 0.02 and ext[i, 2] < 0.2 and cen[i, 1] > 0.2]
    log("string part", string, "serving", serving)
    bones = [("grip", (0, 0, 0), (0, 0, 0.18), None)]
    for side, sg in (("upper", 1), ("lower", -1)):
        pts = [J[0], J[1], J[2], TIP]
        for i in range(3):
            nm = f"limb_{side}" + ("" if i == 0 else f".{i:03d}")
            par = "grip" if i == 0 else f"limb_{side}" + ("" if i == 1 else f".{i - 1:03d}")
            bones.append((nm, (0, pts[i][0], sg * pts[i][1]), (0, pts[i + 1][0], sg * pts[i + 1][1]), par))
    bones.append(("nock", (0, NOCK0[0], 0), (0, NOCK0[0] + 0.12, 0), "grip"))
    bones.append(("string_upper", (0, CONTACT[0], CONTACT[1]), (0, NOCK0[0], 0.0), "limb_upper.002"))
    bones.append(("string_lower", (0, CONTACT[0], -CONTACT[1]), (0, NOCK0[0], 0.0), "limb_lower.002"))
    arm = new_armature(f"{ident}_rig", bones, loc=(0, 0, BOW_Z))
    # rebuild the string: cut the long straight run between the two recurve contacts, add two tubes to the nock
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    sv = set(np.nonzero(lab == string)[0].tolist())
    cut = [f for f in bm.faces if all(v.index in sv and abs(v.co.z) < 0.95 for v in f.verts)]
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    nold = len(bm.verts)
    tube_side = []
    for sg in (1, -1):
        rings = []
        for i in range(10):
            z = sg * CONTACT[1] * (1 - i / 9)
            ring = [bm.verts.new((0.0028 * math.cos(a), CONTACT[0] + 0.0028 * math.sin(a), z))
                    for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
            rings.append(ring); tube_side += [sg] * 6
        for r0, r1 in zip(rings, rings[1:]):
            for j in range(6):
                f = bm.faces.new((r0[j], r0[(j + 1) % 6], r1[(j + 1) % 6], r1[j])); f.material_index = 1; f.smooth = True
    bm.to_mesh(me); bm.free()
    me.materials.append(mat_simple("M_demo_string", (0.78, 0.72, 0.6), 0.6))
    # weights
    co = props.coords(me); n = len(co)
    labx = np.concatenate([lab, np.full(n - nold, -1)])
    zref = np.abs(co[:, 2]).copy()
    for i in range(k):
        if i != 0 and i != string and i not in serving:            # rigid bindings / grip wrap: weights at their centre
            zref[labx == i] = abs(cen[i, 2])
    w = 0.05
    tj = [np.clip((zref - J[j][1] + w) / (2 * w), 0, 1) for j in range(3)]
    Wseg = [1 - tj[0], tj[0] - tj[1], tj[1] - tj[2], tj[2]]
    up = co[:, 2] >= 0
    groups = {}
    body = labx >= 0
    for side, msk in (("upper", up), ("lower", ~up)):
        names = ["grip", f"limb_{side}", f"limb_{side}.001", f"limb_{side}.002"]
        for nm, ws in zip(names, Wseg):
            sel = np.nonzero(body & msk & (ws > 1e-3))[0]
            if len(sel):
                prev = groups.get(nm)
                groups[nm] = (np.concatenate([prev[0], sel]), np.concatenate([prev[1], ws[sel]])) if prev else (sel, ws[sel])
    for i in serving:
        sel = np.nonzero(labx == i)[0]
        for nm, m in (("string_upper", co[sel, 2] >= 0), ("string_lower", co[sel, 2] < 0)):
            groups[nm] = (sel[m], np.ones(m.sum()))
    # serving verts must not also sit on grip / limb groups
    for i in serving:
        sel = set(np.nonzero(labx == i)[0].tolist())
        for nm in list(groups):
            if not nm.startswith("string"):
                idx, ws = groups[nm]; keep = np.array([x not in sel for x in idx], bool)
                groups[nm] = (idx[keep], ws[keep])
    tube = np.arange(nold, n)
    ts = np.array(tube_side)
    for nm, sg in (("string_upper", 1), ("string_lower", -1)):
        idx = np.concatenate([groups[nm][0], tube[ts == sg]]); ws = np.concatenate([groups[nm][1], np.ones((ts == sg).sum())])
        groups[nm] = (idx, ws)
    bind(o, arm, groups)
    for nm in ("string_upper", "string_lower"):
        c = arm.pose.bones[nm].constraints.new("STRETCH_TO"); c.target = arm; c.subtarget = "nock"
        c.volume = "NO_VOLUME"; c.rest_length = arm.data.bones[nm].length
    # demo arrow (not part of the asset)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.007, depth=0.8, rotation=(math.pi / 2, 0, 0))
    shaft = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.012, depth=0.06, location=(0, -0.43, 0), rotation=(math.pi / 2, 0, 0))
    tip = bpy.context.active_object
    tip.data.materials.append(mat_simple("M_demo_arrowtip", (0.75, 0.6, 0.3), 0.3, 1.0))
    shaft.data.materials.append(mat_simple("M_demo_shaft", (0.35, 0.22, 0.12), 0.6))
    select_only(shaft); tip.select_set(True); bpy.context.view_layer.objects.active = shaft
    bpy.ops.object.join(); shaft.name = "demo_arrow"
    shaft.data.transform(Matrix.Translation((0, -0.4, 0)))            # nock end at the object origin
    return arm, o, shaft, dict(string_part=string, serving_parts=serving, verts=len(co))


def anim_gandiva(arm, arrow):
    F0, F1, REL = 1, 72, 46
    Dk = Curve([(1, 0.0), (8, 0.0), (12, -0.012), (34, 0.46), (44, 0.47), (REL, 0.47, {"tout": -0.12}),
                (REL + 2, 0.0, {"tin": -0.3}), (F1, 0.0)])

    def draw(f, stepped=False):
        if stepped:
            return Dk.step(f)
        if f < REL:
            return Dk(f) + (0.0015 * math.sin(f * 1.7) if 34 < f < REL else 0.0)        # tremor in the anchor hold
        if f < REL + 2:
            u = (f - REL) / 2; return 0.47 * (1 - u * u)                                  # snaps forward, accelerating
        t = f - (REL + 2)
        return -0.055 * math.exp(-t / 6.0) * math.cos(2 * math.pi * t / 6.0)              # string vibration (damped)

    def grip_kick(f):
        if f <= REL: return 0.0
        t = f - REL; return (1 - math.exp(-t / 2.0)) * math.exp(-t / 12.0)

    S = {}
    for f in range(F0 - 3, F1 + 1):
        S[f] = solve_bend(draw(max(F0, f)))

    def pose(f, stepped=False):
        f = int(f)
        d = draw(f, stepped)
        s = solve_bend(d) if stepped else S[f]
        g = 0.0 if stepped else grip_kick(f)
        Mg = T(0, -0.05 * g, 0) @ Rx(0.10 * g)                         # bow-hand follow-through: tips roll forward
        P = {"grip": Mg @ rest(arm, "grip"), "nock": Mg @ T(0, d, 0) @ rest(arm, "nock")}
        for side, sg in (("upper", 1), ("lower", -1)):
            M = Mg
            for i in range(3):
                nm = f"limb_{side}" + ("" if i == 0 else f".{i:03d}")
                # overlap: outer segments lag 0 / 1 / 2 frames after release (limb recoil travels to the tips)
                si = s if (stepped or f <= REL) else S.get(f - i, s)
                a = -KBEND[i] * si * sg
                M = M @ Rx(a, (0, J[i][0], sg * J[i][1]))
                P[nm] = M @ rest(arm, nm)
        return P

    bake(arm, lambda f: pose(f, True), [1, 8, 12, 34, 44, REL, REL + 2, F1], "prop_bow_draw_release_blocking", stepped=True)
    act = bake(arm, pose, list(range(F0, F1 + 1)), "prop_bow_draw_release")
    # arrow rides the nock, leaves the string as it passes brace height, then is gone
    arrow.animation_data_create()
    for f in range(F0, F1 + 1):
        y = NOCK0[0] + draw(f)
        if f >= REL + 2:
            y = NOCK0[0] - 3.0 * (f - REL - 1)
        arrow.location = (0.035, y, BOW_Z); arrow.keyframe_insert("location", frame=f)
        arrow.hide_render = f > REL + 2; arrow.keyframe_insert("hide_render", frame=f)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = F0, F1
    return act, draw, S


def measure_gandiva(arm, draw, F0=1, F1=72, REL=46):
    sc = bpy.context.scene
    stretch_draw = 0.0; stretch_rel = 0.0; tip_max = 0.0
    tip_rest = None
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        pb = arm.pose.bones
        L = (pb["string_upper"].head - pb["nock"].head).length
        e = abs(L / L_STRING - 1)
        if f <= REL: stretch_draw = max(stretch_draw, e)
        else: stretch_rel = max(stretch_rel, e)
        tip = pb["limb_upper.002"].tail.copy()
        if tip_rest is None: tip_rest = tip
        tip_max = max(tip_max, (tip - tip_rest).length)
    return dict(string_stretch_max_pct_draw_and_hold=round(stretch_draw * 100, 3),
                string_stretch_max_pct_release=round(stretch_rel * 100, 3),
                full_draw_m=0.47, tip_travel_max_m=round(tip_max, 3),
                vibration="nock overshoot 55 mm forward, period 6 f, decay tau 6 f; limbs lag 0/1/2 f")


def do_gandiva(args, out):
    ident = "KRK_Gandiva"
    t = time.time()
    arm, o, arrow, gi = build_gandiva(ident)
    act, draw, S = anim_gandiva(arm, arrow)
    ground(8, 8, checker=4.0)
    lights((0, 0.2, BOW_Z), 3)
    camera((3.3, 1.9, 1.55), (0, 0.22, BOW_Z), lens=45)
    meas = measure_gandiva(arm, draw)
    log(json.dumps(meas))
    info = dict(asset=ident, source=f"{SRC}/{ident}/SM_{ident}.blend", rig="bow chain armature + Stretch-To string",
                bones=[b.name for b in arm.data.bones], parts=gi,
                actions=["prop_bow_draw_release (1-72)", "prop_bow_draw_release_blocking (stepped)"],
                contact=meas, build_seconds=round(time.time() - t, 1),
                note="string middle rebuilt as two tubes with a plain string material; arrow is a demo-only object")
    return info, (1, 72, args.step or 2, 40, "prop_bow_draw_release: draw, release, vibration")


# ==== BhimaGada ====================================================================================================
def build_gada(ident):
    o = open_asset(ident)
    me = o.data
    co, lab, k, lo, hi, cen, ext = part_table(me)
    arm = new_armature(f"{ident}_rig", [("root", (0, 0, 0), (0, -0.3, 0), None),
                                         ("grip", (0, 0, 0), (0, 0, 0.3), "root")])
    bind(o, arm, {"grip": "ALL"})
    head = co[co[:, 2] > 0.7]
    return arm, o, head, dict(loose_parts=int(k), split="not split: rigid prop, whole mesh rides the grip bone")


SH, ARM_L = Vector((0, 0.25, 1.45)), 0.62
BLOCK_TOP = 0.45


def gada_matrix(th, ph, l):
    """shoulder arc: th = arm angle from vertical (+ toward the back), ph = wrist lag, l = lunge 0..1"""
    P = SH + Vector((0, -0.35 * l, -0.30 * l))
    th, ph = math.radians(th), math.radians(ph)
    G = P + ARM_L * Vector((0, math.sin(th), math.cos(th)))
    return T(*G) @ Rx(-(th + ph))


def head_min_z(M, head):
    h = np.c_[head, np.ones(len(head))] @ np.array(M).T
    return float(h[:, 2].min()), h


def anim_gada(arm, head):
    F0, F1, IMP = 1, 66, 40
    TH_IMP = -105.0
    lo_, hi_ = -80.0, 40.0
    for _ in range(50):                                           # solve the wrist so the head lands on the block
        ph = (lo_ + hi_) / 2
        z, _ = head_min_z(gada_matrix(TH_IMP, ph, 1.0), head)
        if z > BLOCK_TOP: hi_ = ph
        else: lo_ = ph
    PH_IMP = (lo_ + hi_) / 2
    _, hp = head_min_z(gada_matrix(TH_IMP, PH_IMP, 1.0), head)
    impact_y = float(hp[hp[:, 2] < BLOCK_TOP + 0.05, 1].mean())
    TH = Curve([(1, 30), (8, 32), (20, 18), (26, 14), (34, -25), (IMP, TH_IMP, {"tin": -14.0, "tout": 0.0}),
                (43, -95), (48, -103), (54, -100), (F1, -101)])
    PH = Curve([(1, 70), (8, 72), (22, 150), (28, 152), (35, 110), (IMP, PH_IMP, {"tin": -20.0, "tout": 0.0}),
                (44, PH_IMP + 14), (49, PH_IMP + 3), (55, PH_IMP + 6), (F1, PH_IMP + 5)])
    LU = Curve([(1, 0.0), (20, -0.15), (26, -0.18), (IMP, 1.0, {"tin": 0.12, "tout": 0.0}), (46, 0.9), (F1, 0.92)])

    def angles(f, stepped):
        if stepped:
            return TH.step(f), PH.step(f), LU.step(f)
        th, ph, l = TH(f), PH(f), LU(f)
        if f > 56:                                                # moving hold: breathing drift
            th += 0.6 * math.sin((f - 56) * 0.35)
        return th, ph, l

    def pose(f, stepped=False):
        th, ph, l = angles(f, stepped)
        M = gada_matrix(th, ph, l)
        if not stepped and f > IMP:                               # never sink into the block while settling
            z, hpts = head_min_z(M, head)
            over = abs(float(hpts[hpts[:, 2].argmin(), 1]) - impact_y) < 0.35
            while over and z < BLOCK_TOP - 1e-4:
                ph += 0.2; M = gada_matrix(th, ph, l); z, hpts = head_min_z(M, head)
        return {"root": rest(arm, "root"), "grip": M @ rest(arm, "grip")}

    bake(arm, lambda f: pose(f, True), [1, 8, 20, 26, 34, IMP, 43, 48, 54, F1], "prop_gada_overhead_blocking", stepped=True)
    act = bake(arm, pose, list(range(F0, F1 + 1)), "prop_gada_overhead")
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = F0, F1
    return act, impact_y, PH_IMP, IMP


def measure_gada(arm, head, impact_y, IMP, F0=1, F1=66):
    sc = bpy.context.scene
    pen = 0.0; gap_imp = None; speed = {}
    prev = None
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        M = arm.matrix_world @ arm.pose.bones["grip"].matrix @ arm.data.bones["grip"].matrix_local.inverted()
        z, h = head_min_z(M, head)
        lowp = h[h[:, 2].argmin()]
        if abs(lowp[1] - impact_y) < 0.35:
            pen = max(pen, BLOCK_TOP - z)
        if f == IMP: gap_imp = z - BLOCK_TOP
        c = Vector(h[:, :3].mean(0))
        if prev is not None: speed[f] = (c - prev).length * 24
        prev = c
    return dict(impact_frame=IMP, impact_gap_mm=round(gap_imp * 1000, 2), max_penetration_mm=round(max(0, pen) * 1000, 2),
                head_speed_into_impact_m_s=round(speed.get(IMP, 0), 2),
                head_speed_frame_after_m_s=round(speed.get(IMP + 1, 0), 2),
                head_speed_wind_up_hold_m_s=round(speed.get(26, 0), 2))


def do_gada(args, out):
    ident = "KRK_BhimaGada"
    t = time.time()
    arm, o, head, gi = build_gada(ident)
    act, impact_y, ph_imp, IMP = anim_gada(arm, head)
    ground(8, 8, checker=4.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, impact_y, BLOCK_TOP / 2))
    blk = bpy.context.active_object; blk.name = "demo_target_block"; blk.scale = (0.7, 0.6, BLOCK_TOP)
    blk.data.materials.append(mat_simple("M_demo_stone", (0.42, 0.4, 0.37), 0.9))
    lights((0, -0.4, 1.3), 4)
    camera((4.6, -1.4, 1.75), (0, -0.45, 1.4), lens=40)
    meas = measure_gada(arm, head, impact_y, IMP)
    log(json.dumps(meas))
    info = dict(asset=ident, source=f"{SRC}/{ident}/SM_{ident}.blend", rig="rigid: root + grip pivot", parts=gi,
                bones=[b.name for b in arm.data.bones],
                actions=["prop_gada_overhead (1-66)", "prop_gada_overhead_blocking (stepped)"],
                wrist_angle_at_impact_deg=round(ph_imp, 2), contact=meas, build_seconds=round(time.time() - t, 1),
                note="the swing is driven by an invisible shoulder/arm arc; a stone block is the demo target")
    return info, (1, 66, args.step or 2, IMP, "prop_gada_overhead: anticipation, impact, recoil")


# ---- main ---------------------------------------------------------------------------------------------------------
def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("assets", nargs="*", default=["ratha", "gandiva", "gada"])
    ap.add_argument("--out", default="/mnt/project-files/body-anim/props_game")
    ap.add_argument("--samples", type=int, default=6)
    ap.add_argument("--step", type=int, default=0, help="render every Nth frame (0: per-asset default)")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--test", nargs="*", type=int, default=None, help="render only the key frame (+ listed frames) to <ASSET>_test_NNN.png")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    args = ap.parse_args(argv)
    fns = dict(ratha=do_ratha, gandiva=do_gandiva, gada=do_gada)
    ids = dict(ratha="KRK_ArjunaRatha", gandiva="KRK_Gandiva", gada="KRK_BhimaGada")
    for a in args.assets:
        out = pathlib.Path(args.out) / ids[a]; out.mkdir(parents=True, exist_ok=True)
        info, (fs, fe, step, key, label) = fns[a](args, out)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{ids[a]}_demo.blend"), compress=True)
        info["demo_blend"] = str(out / f"{ids[a]}_demo.blend")
        if not args.no_render:
            info["render"] = render_clip(ids[a], out, fs, fe, step, key, label, args.samples,
                                         args.test if args.test is not None else False)
        (out / f"{ids[a]}_metrics.json").write_text(json.dumps(info, indent=1))
        log(a, "done", json.dumps(info.get("render", {})))


if __name__ == "__main__":
    main()
