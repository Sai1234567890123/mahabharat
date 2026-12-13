"""Body-animation pass A14, group props_banners: wind on the six war banners (dhvaja).

    python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/props_banners.py
    python3 -I .../props_banners.py --assets Arjuna,Karna --samples 12 --no-render

Source: studio/assets/india_pack/props_vehicles/glb/IPK_Reg_Dhvaja_<Hero>.glb (read only).
Outputs: /mnt/project-files/body-anim/props_banners/IPK_Reg_Dhvaja_<Hero>/
    <id>_demo.blend (rig + three actions), <id>_demo.mp4 (400x400, 3 s loop, rendered on twos, 12 fps,
    name burned in), <id>_key.png (gust peak), <id>_metrics.json (pole-edge slip, amplitudes, timings).

Process (film-studio prop pipeline):
  1 Rig layers. The GLB is one fused mesh with its own 3-bone flag rig; that rig is discarded. The mesh is split by
    loose parts into <id>_pole (plinth, socket, shaft, crossbar, finials) and <id>_cloth (silk field, streamers and
    every ornament sewn on it). Cloth test per loose part: silk material, or starts right of the pole (x > 0.03),
    lies in the cloth band (z from cloth bottom - 0.35 to just under the top edge) and is not a full-height strip.
    The split is checked against the GLB's own weights and the agreement is written to the metrics.
    New armature <id>_rig: root (plinth), pole (socket -> top, sways), flag.001..flag.006 (chain along the cloth's
    top edge from the pole edge to the free edge, parented to pole). Distance weights: the pole shaft blends root->pole
    over its lower third so it flexes instead of hinging; the cloth is weighted by normalised distance from the pole
    edge (linear blend between neighbouring bone centres), pinned to the pole within 6 % of the length (pole edge
    stays fixed) and pinned along the top edge where the crossbar carries it.
  2 Blocking -> spline -> polish. prop_banner_wind_blocking: stepped key poses every 12 frames, no overlap.
    prop_banner_wind_spline: the same keys, Bezier auto-clamped. prop_banner_wind (final, assigned): the full wind
    model sampled every 2 frames: travelling sine wave down the chain (phase lag per bone, amplitude rising toward
    the free edge), a flutter harmonic that only lives near the free edge, twist that swings the lower hem, a lull
    (anticipation) before the gust, the gust itself, a damped settle after it, droop when the wind drops, envelope
    offsets of 2 frames per bone down the chain (overlap) and the pole lagging the gust by 3 frames. Every frequency
    is a whole number of cycles in 72 frames, so the 3 s clip loops; Cycles modifiers on every curve.
  3 Weight/contact: plinth never moves; pole-edge slip (cloth verts at the pole edge vs. the pole) is measured.
  4 Secondary: the whole cloth is the secondary motion of the pole; streamers ride the same chain.
"""
import argparse, json, math, os, subprocess, sys, time

import bpy
import bmesh
from mathutils import Vector, Matrix

SRC = "/home/claude/mahabharat/studio/assets/india_pack/props_vehicles/glb/IPK_Reg_Dhvaja_{}.glb"
OUT = "/mnt/project-files/body-anim/props_banners/{}"
HEROES = ["Arjuna", "Bhishma", "Drona", "Duryodhana", "Karna", "Yudhishthira"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
T = 72            # loop length in frames (3 s at 24 fps)
NB = 6            # flag bones


# ----------------------------------------------------------------------------------------------------- helpers
def smooth(e0, e1, x):
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def loose_parts(bm):
    bm.verts.ensure_lookup_table()
    seen, parts = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index); st.append(y)
        parts.append(comp)
    return parts


def keep_verts(obj, keep):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS")
    bm.to_mesh(obj.data); bm.free(); obj.data.update()


# ----------------------------------------------------------------------------------------------------- 1 rig
def build(hero):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC.format(hero))
    aid = f"IPK_Reg_Dhvaja_{hero}"
    src = bpy.data.objects[f"SM_{aid}"]
    me = src.data
    W = src.matrix_world.copy()
    # remember the GLB's own split (any flag* weight dominant) only to check ours against it
    gname = {g.index: g.name for g in src.vertex_groups}
    def glb_is_flag(vi):
        ws = {}
        for g in me.vertices[vi].groups:
            ws[gname[g.group]] = ws.get(gname[g.group], 0) + g.weight
        return bool(ws) and max(ws, key=ws.get) != "root"

    co = [W @ v.co for v in me.vertices]
    silk_v = set(v for p in me.polygons if "silk" in me.materials[p.material_index].name.lower() for v in p.vertices)
    silk_main = [co[i] for i in silk_v]
    # the main field is the silk part touching the top: its top edge is the hang line
    ztop = max(c.z for c in silk_main)
    bm = bmesh.new(); bm.from_mesh(me)
    parts = loose_parts(bm); bm.free()
    field = max((p for p in parts if p[0] in silk_v), key=len)
    fz0 = min(co[i].z for i in field)
    x0 = min(co[i].x for i in field); x1 = max(co[i].x for i in field)

    cloth, agree, total = set(), 0, 0
    for p in parts:
        pc = [co[i] for i in p]
        a = Vector([min(c[k] for c in pc) for k in range(3)]); b = Vector([max(c[k] for c in pc) for k in range(3)])
        cz = sum(c.z for c in pc) / len(pc)
        is_cloth = (p[0] in silk_v) or (a.x > 0.03 and a.z >= fz0 - 0.35 and cz < ztop - 0.01 and b.z - a.z < 2.0)
        if is_cloth:
            cloth.update(p)
        total += 1
        agree += int(is_cloth == glb_is_flag(p[0]))

    # discard the GLB rig, its display sphere and its action; bake the mesh in world space
    for o in list(bpy.data.objects):
        if o is not src:
            bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for m in list(src.modifiers):
        src.modifiers.remove(m)
    src.parent = None
    me.transform(W); src.matrix_world = Matrix.Identity(4)
    src.vertex_groups.clear()

    cl = src.copy(); cl.data = src.data.copy(); bpy.context.scene.collection.objects.link(cl)
    keep_verts(cl, cloth)
    keep_verts(src, set(range(len(co))) - cloth)
    src.name = f"{aid}_pole"; src.data.name = f"{aid}_pole"
    cl.name = f"{aid}_cloth"; cl.data.name = f"{aid}_cloth"
    pole_top = max((src.matrix_world @ v.co).z for v in src.data.vertices)
    # crossbar end: furthest pole-object vertex at the hang line
    xbar = max([v.co.x for v in src.data.vertices if ztop - 0.01 <= v.co.z <= ztop + 0.08] or [x0])

    # armature
    arm = bpy.data.armatures.new(f"{aid}_rig"); rig = bpy.data.objects.new(f"{aid}_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    r = eb.new("root"); r.head = (0, 0, 0); r.tail = (0, 0, 0.6)
    pb = eb.new("pole"); pb.head = (0, 0, 0.75); pb.tail = (0, 0, pole_top); pb.parent = r
    prev = None
    for i in range(NB):
        b = eb.new(f"flag.{i + 1:03d}")
        b.head = (x0 + (x1 - x0) * i / NB, 0, ztop); b.tail = (x0 + (x1 - x0) * (i + 1) / NB, 0, ztop)
        b.roll = 0.0
        b.parent = prev or pb
        b.use_connect = prev is not None
        prev = b
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in rig.pose.bones:
        p.rotation_mode = "XYZ"

    # distance weights: pole
    gr, gp = src.vertex_groups.new(name="root"), src.vertex_groups.new(name="pole")
    for v in src.data.vertices:
        w = smooth(0.75, 0.75 + (pole_top - 0.75) * 0.33, v.co.z)
        if w < 1: gr.add([v.index], 1 - w, "REPLACE")
        if w > 0: gp.add([v.index], w, "REPLACE")
    # distance weights: cloth
    gpc = cl.vertex_groups.new(name="pole")
    gf = [cl.vertex_groups.new(name=f"flag.{i + 1:03d}") for i in range(NB)]
    L = x1 - x0
    for v in cl.data.vertices:
        s = (v.co.x - x0) / L
        pin_edge = 1 - smooth(0.0, 0.06, s)
        pin_bar = smooth(ztop - 0.22, ztop - 0.01, v.co.z) * (1 - smooth(xbar - 0.15, xbar + 0.10, v.co.x))
        pin = max(pin_edge, pin_bar)
        c = s * NB - 0.5
        i0 = max(0, min(NB - 1, math.floor(c))); f = min(1.0, max(0.0, c - i0))
        if c < 0: i0, f = 0, 0.0
        if i0 == NB - 1: f = 0.0
        if pin > 0: gpc.add([v.index], pin, "REPLACE")
        if (1 - pin) * (1 - f) > 0: gf[i0].add([v.index], (1 - pin) * (1 - f), "REPLACE")
        if (1 - pin) * f > 0: gf[i0 + 1].add([v.index], (1 - pin) * f, "REPLACE")
    for o in (src, cl):
        o.parent = rig
        m = o.modifiers.new("Armature", "ARMATURE"); m.object = rig
    info = dict(asset=aid, source=SRC.format(hero), x0=x0, x1=x1, ztop=ztop, cloth_bottom=fz0, xbar=xbar,
                pole_top=pole_top, parts=total, split_agrees_with_glb_weights=f"{agree}/{total}",
                cloth_verts=len(cl.data.vertices), pole_verts=len(src.data.vertices))
    return aid, rig, src, cl, info


# ----------------------------------------------------------------------------------------------------- 2 motion
def gauss_p(tau, c, w):
    return sum(math.exp(-((tau - c + k) / w) ** 2) for k in (-1, 0, 1))


def wind(tau):
    """Wind strength 0..1 over the loop: base breeze, lull (anticipation), gust, damped settle."""
    tau %= 1.0
    g = gauss_p(tau, 0.47, 0.12)
    lull = 0.28 * gauss_p(tau, 0.27, 0.06)
    settle = 0.0
    if tau > 0.58:
        settle = 0.18 * math.sin(2 * math.pi * 6 * (tau - 0.58)) * math.exp(-(tau - 0.58) / 0.12) * (1 - smooth(0.9, 1.0, tau))
    return max(0.0, 0.45 + 0.55 * g - lull + settle)


def pose_at(t, polish=True):
    """Euler XYZ per bone at frame offset t (0..T). Bone axes (roll 0, bone along +X): local Z = yaw (cloth swings
    in world Y), local Y = twist about the top edge (lower hem swings in Y), local X = pitch (droop/lift)."""
    tau = t / T
    out = {}
    for i in range(NB):
        u = (i + 1) / NB
        d = (2 * i if polish else 0) / T                       # overlap: envelope arrives 2 frames later per bone
        wv = wind(tau - d)
        amp = 0.35 + 0.65 * u ** 1.3
        ph = 2 * math.pi * 0.22 * i
        wave = math.sin(2 * math.pi * 3 * tau - ph)
        if polish:
            wave += 0.35 * u * u * math.sin(2 * math.pi * 7 * tau - 2 * math.pi * 0.45 * i)   # flutter at the free edge
        yaw = math.radians(7.0) * amp * (0.5 + 0.8 * wv) * wave
        twist = math.radians(5.0) * u * (0.4 + 0.8 * wv) * math.sin(2 * math.pi * 2 * tau - 2 * math.pi * 0.18 * i + 0.7)
        droop = math.radians(3.2) * (0.5 + u) * (1 - wv) if polish else math.radians(1.6) * (0.5 + u)
        out[f"flag.{i + 1:03d}"] = (-droop, twist, yaw)
    dp = 3 / T if polish else 0
    g = wind(tau - dp)
    lean = math.radians(0.55) * (g - 0.45)
    sway = math.radians(0.22) * math.sin(2 * math.pi * 2 * (tau - dp) + 1.1)
    out["pole"] = (sway, 0.0, -lean)
    return out


def bag_for(rig, act):
    slot = act.slots.new(id_type="OBJECT", name=rig.name)
    layer = act.layers.new("Layer"); strip = layer.strips.new(type="KEYFRAME")
    return slot, strip.channelbag(slot, ensure=True)


def make_action(rig, name, frames, polish, interp):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    slot, cb = bag_for(rig, act)
    samples = {f: pose_at(f - 1, polish) for f in frames}
    for b in ["pole"] + [f"flag.{i + 1:03d}" for i in range(NB)]:
        for k in range(3):
            fc = cb.fcurves.new(f'pose.bones["{b}"].rotation_euler', index=k, group_name=b)
            fc.keyframe_points.add(len(frames))
            fc.keyframe_points.foreach_set("co", [c for f in frames for c in (f, samples[f][b][k])])
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.modifiers.new("CYCLES")
            fc.update()
    return act, slot


def animate(rig):
    blk, _ = make_action(rig, "prop_banner_wind_blocking", list(range(1, T + 2, 12)), False, "CONSTANT")
    spl, _ = make_action(rig, "prop_banner_wind_spline", list(range(1, T + 2, 12)), False, "BEZIER")
    fin, slot = make_action(rig, "prop_banner_wind", list(range(1, T + 2, 2)), True, "BEZIER")
    rig.animation_data_create()
    rig.animation_data.action = fin
    rig.animation_data.action_slot = slot
    sc = bpy.context.scene
    sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = T
    return [blk.name, spl.name, fin.name]


# ----------------------------------------------------------------------------------------------------- 3 measure
def measure(rig, pole, cloth, info):
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    rest_c = [v.co.copy() for v in cloth.data.vertices]
    rest_p = [v.co.copy() for v in pole.data.vertices]
    x0, L = info["x0"], info["x1"] - info["x0"]
    edge = [i for i, c in enumerate(rest_c) if c.x <= x0 + 0.01]
    free = [i for i, c in enumerate(rest_c) if c.x >= info["x1"] - 0.02]
    base = [i for i, c in enumerate(rest_p) if c.z <= 0.28]
    topi = max(range(len(rest_p)), key=lambda i: rest_p[i].z)
    pbone = rig.data.bones["pole"]
    slip = base_mv = tip = top = 0.0
    for f in range(1, T + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        ce = cloth.evaluated_get(dg).data.vertices; pe = pole.evaluated_get(dg).data.vertices
        M = rig.pose.bones["pole"].matrix @ pbone.matrix_local.inverted()
        for i in edge:
            slip = max(slip, (ce[i].co - M @ rest_c[i]).length)
        for i in free:
            tip = max(tip, (ce[i].co - rest_c[i]).length)
        for i in base:
            base_mv = max(base_mv, (pe[i].co - rest_p[i]).length)
        top = max(top, (pe[topi].co - rest_p[topi]).length)
    # loop seam: pose at frame 1 vs frame T+1
    sc.frame_set(1); a = [tuple(p.rotation_euler) for p in rig.pose.bones]
    sc.frame_set(T + 1); b = [tuple(p.rotation_euler) for p in rig.pose.bones]
    seam = max(abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q))
    sc.frame_set(1)
    return dict(pole_edge_slip_m=round(slip, 5), plinth_motion_m=round(base_mv, 6),
                free_edge_max_disp_m=round(tip, 3), pole_top_max_disp_m=round(top, 4),
                loop_seam_rad=round(seam, 6), pole_edge_verts=len(edge))


# ----------------------------------------------------------------------------------------------------- 5 demo
def stage(info, samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.render.threads_mode = "FIXED"; sc.render.threads = 1
    sc.render.resolution_x = sc.render.resolution_y = 400; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.36, 0.42, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0.8, 0, 0))
    gnd = bpy.context.active_object; gnd.name = "ground"
    gm = bpy.data.materials.new("ground_grey"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.41, 0.39, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    gnd.data.materials.append(gm)
    tgt = Vector((0.75, 0, info["pole_top"] * 0.52))
    def light(name, loc, energy, size, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = col
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    light("key", (-5, -7, 9), 2600, 4, (1.0, 0.93, 0.82))
    light("fill", (7, -5, 3), 700, 5, (0.8, 0.88, 1.0))
    light("rim", (3, 8, 8), 1800, 3, (1.0, 0.95, 0.9))
    cd = bpy.data.cameras.new("cam"); cd.lens = 50
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam)
    az = math.radians(-32)
    dist = info["pole_top"] * 1.62
    cam.location = tgt + Vector((math.sin(az) * dist, -math.cos(az) * dist, 0.9))
    cam.rotation_euler = (tgt + Vector((0, 0, 0.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam


def render(aid, outdir, step):
    sc = bpy.context.scene
    fdir = os.path.join(outdir, "frames"); os.makedirs(fdir, exist_ok=True)
    t0 = time.time(); n = 0
    for f in range(1, T + 1, step):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(fdir, f"f_{n:03d}.png")
        bpy.ops.render.render(write_still=True); n += 1
    sc.frame_set(1 + int(round(0.47 * T)))                    # gust peak
    sc.render.filepath = os.path.join(outdir, f"{aid}_key.png")
    bpy.ops.render.render(write_still=True)
    mp4 = os.path.join(outdir, f"{aid}_demo.mp4")
    txt = aid
    vf = (f"drawtext=fontfile={FONT}:text='{txt}':x=10:y=h-th-10:fontsize=15:fontcolor=white:"
          f"box=1:boxcolor=black@0.45:boxborderw=5")
    subprocess.run(["/usr/bin/ffmpeg", "-y", "-loglevel", "error", "-framerate", str(24 // step),
                    "-i", os.path.join(fdir, "f_%03d.png"), "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-threads", "1", mp4], check=True)
    return round(time.time() - t0, 1), n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=",".join(HEROES))
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args(sys.argv[1:])
    for hero in a.assets.split(","):
        aid, rig, pole, cloth, info = build(hero)
        outdir = OUT.format(aid); os.makedirs(outdir, exist_ok=True)
        info["actions"] = animate(rig)
        info.update(measure(rig, pole, cloth, info))
        stage(info, a.samples)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, f"{aid}_demo.blend"), compress=True)
        if not a.no_render:
            info["render_s"], info["frames_rendered"] = render(aid, outdir, a.step)
        json.dump(info, open(os.path.join(outdir, f"{aid}_metrics.json"), "w"), indent=1)
        print("RESULT", json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
