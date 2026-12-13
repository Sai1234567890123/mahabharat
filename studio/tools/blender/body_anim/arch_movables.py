"""Body-animation pass, group `arch`: the few architecture and kit pieces that have a moving part.

  cd /tmp && python3 -I /home/claude/mahabharat/studio/tools/blender/body_anim/arch_movables.py [ASSET ...] [--no-render]

Assets (all fused single-mesh GLBs; the moving part is picked by material inside a box, found by probing each file):
  IPK_Arch_FortGate_Sand      two teak + iron gate leaves, hinged at the outer jambs, heavy swing inward
  IPK_Arch_DoorFrame_Teak     two dark-teak door leaves with brass studs, hinged at the frame
  SM_HST_banner_pole_0 / _1   hanging saffron / red banner on a gold crossbar: bone chain, wind sway
Not rigged: SM_HST_gate_gopura and SM_HST_palace_gate, whose "doors" are one placeholder slab with no leaves to hinge.

Studio process applied (see GUIDE.md):
  1. Rig layers: armature <ASSET>_rig with `root` (static architecture) and one bone per moving part: `door.L`,
     `door.R` on the vertical hinge axis, or `banner.001`..`banner.006` from the crossbar down the cloth.
  2. Blocking -> spline -> polish: `arch_<move>_blocking` (stepped key poses, fake user) and the final `arch_<move>`
     (eased spline plus polish baked per frame: the right leaf trails the left by 3 frames, overshoot and settle).
  3. Weight: anticipation (a small pull back against the swing), heavier doors are slower and settle longer.
  4. Secondary: banner cloth gets a travelling wave down the chain with amplitude growing to the free edge, gusts.
  5. Demo: 400x400, Cycles 8 spp + denoise, threads=1, 3-point light, ground, rendered on twos (12 fps),
     asset id burned in with ffmpeg. Outputs /mnt/project-files/body-anim/arch/<ASSET>/.
"""
import bpy, json, math, os, subprocess, sys, time
from mathutils import Vector, Matrix

REPO = "/home/claude/mahabharat"
OUT = "/mnt/project-files/body-anim/arch"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FPS = 24

ASSETS = {
    # id: (path, kind, materials of the moving part, box (xmin,xmax,ymin,ymax,zmin,zmax), seconds, swing deg, swing dir)
    "IPK_Arch_FortGate_Sand": ("studio/assets/india_pack/architecture/glb/IPK_Arch_FortGate_Sand.glb", "doors",
                               ("M_teak", "M_iron"), (-1.75, 1.75, -2.3, -1.9, 0.0, 5.0), 3.5, 82, +1),
    "IPK_Arch_DoorFrame_Teak": ("studio/assets/india_pack/architecture/glb/IPK_Arch_DoorFrame_Teak.glb", "doors",
                                ("M_teak_dark", "M_brass"), (-1.14, 1.14, -0.30, 0.30, 0.02, 2.89), 2.5, 88, +1),
    "SM_HST_banner_pole_0": ("world/unbuilt_worlds/hastinapur/kit/SM_HST_banner_pole_0.glb", "banner",
                             ("MAT_Saffron",), (-0.75, 0.75, -0.05, 0.05, 4.6, 10.2), 3.0, 0, 0),
    "SM_HST_banner_pole_1": ("world/unbuilt_worlds/hastinapur/kit/SM_HST_banner_pole_1.glb", "banner",
                             ("MAT_Red",), (-0.75, 0.75, -0.05, 0.05, 4.6, 10.2), 3.0, 0, 0),
}


def all_fcurves(act):
    """F-curves of an action in Blender 5 (layered/slotted actions) or older."""
    if hasattr(act, "layers") and act.layers:
        return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    return list(getattr(act, "fcurves", []))


def ease_io(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, path))
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    ob = [o for o in bpy.data.objects if o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def part_verts(ob, mats, box):
    """Vertices of whole mesh islands of the given materials that lie entirely inside the box (so a lintel bar or a
    frame post that crosses the box edge stays on the static root)."""
    me = ob.data
    ids = {i for i, m in enumerate(me.materials) if m and m.name.split(".")[0] in mats}
    x0, x1, y0, y1, z0, z1 = box
    inside = lambda c: x0 <= c.x <= x1 and y0 <= c.y <= y1 and z0 <= c.z <= z1
    # vertex islands via union-find over polygon edges
    par = list(range(len(me.vertices)))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for p in me.polygons:
        vs = p.vertices
        for k in range(1, len(vs)):
            ra, rb = find(vs[0]), find(vs[k])
            if ra != rb:
                par[ra] = rb
    # the kit meshes are often exported face by face with split vertices: join vertices that share a position
    seen = {}
    for v in me.vertices:
        key = (round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4))
        if key in seen:
            ra, rb = find(v.index), find(seen[key])
            if ra != rb:
                par[ra] = rb
        else:
            seen[key] = v.index
    good, bad, members = set(), set(), {}
    for p in me.polygons:
        r = find(p.vertices[0])
        if p.material_index not in ids:
            continue
        members.setdefault(r, set()).update(p.vertices)
    for r, vs in members.items():
        (good if all(inside(me.vertices[i].co) for i in vs) else bad).add(r)
    return sorted(i for r in good for i in members[r])


def make_rig(name):
    arm = bpy.data.armatures.new(name + "_rig")
    rig = bpy.data.objects.new(name + "_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm.edit_bones.new("root"); root.head = (0, 0, 0); root.tail = (0, 0, 0.5)
    return rig, arm, root


def build_doors(ob, name, mats, box):
    vs = part_verts(ob, mats, box)
    co = [ob.data.vertices[i].co.copy() for i in vs]
    y_mid = sum(c.y for c in co) / len(co)
    zmin, zmax = min(c.z for c in co), max(c.z for c in co)
    left = [i for i, c in zip(vs, co) if c.x < 0]
    right = [i for i, c in zip(vs, co) if c.x >= 0]
    xL = min(c.x for c in co); xR = max(c.x for c in co)
    rig, arm, root = make_rig(name)
    for side, x in (("L", xL), ("R", xR)):
        b = arm.edit_bones.new("door." + side)
        b.head = (x, y_mid, zmin); b.tail = (x, y_mid, zmax); b.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")
    for g in ("root", "door.L", "door.R"):
        ob.vertex_groups.new(name=g)
    moving = set(vs)
    ob.vertex_groups["root"].add([v.index for v in ob.data.vertices if v.index not in moving], 1.0, "REPLACE")
    ob.vertex_groups["door.L"].add(left, 1.0, "REPLACE")
    ob.vertex_groups["door.R"].add(right, 1.0, "REPLACE")
    info = dict(part_verts=len(vs), leaf_L=len(left), leaf_R=len(right), hinge_x=[round(xL, 3), round(xR, 3)],
                leaf_height=round(zmax - zmin, 3), leaf_width=round((xR - xL) / 2, 3))
    return rig, ["door.L", "door.R"], info


def densify(ob, mats, box, cuts=14):
    """The kit banners are single low-poly slabs (8 corners each); give the cloth enough rows to bend."""
    import bmesh
    me = ob.data
    ids = {i for i, m in enumerate(me.materials) if m and m.name.split(".")[0] in mats}
    bm = bmesh.new(); bm.from_mesh(me)
    x0, x1, y0, y1, z0, z1 = box
    edges = {e for f in bm.faces if f.material_index in ids
             and all(x0 <= v.co.x <= x1 and y0 <= v.co.y <= y1 and z0 <= v.co.z <= z1 for v in f.verts)
             for e in f.edges}
    bmesh.ops.subdivide_edges(bm, edges=list(edges), cuts=cuts, use_grid_fill=True)
    bm.to_mesh(me); bm.free(); me.update()


def build_banner(ob, name, mats, box, n=6):
    densify(ob, mats, box)
    vs = part_verts(ob, mats, box)
    co = [ob.data.vertices[i].co.copy() for i in vs]
    ztop, zbot = max(c.z for c in co), min(c.z for c in co)
    rig, arm, root = make_rig(name)
    prev = root; bones = []
    for k in range(n):
        za = ztop - (ztop - zbot) * k / n; zb = ztop - (ztop - zbot) * (k + 1) / n
        b = arm.edit_bones.new("banner.%03d" % (k + 1))
        b.head = (0, 0, za); b.tail = (0, 0, zb); b.parent = prev
        b.use_connect = k > 0
        prev = b; bones.append(b.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.vertex_groups.new(name="root")
    moving = set(vs)
    ob.vertex_groups["root"].add([v.index for v in ob.data.vertices if v.index not in moving], 1.0, "REPLACE")
    for b in bones:
        ob.vertex_groups.new(name=b)
    seg = (ztop - zbot) / n
    for i, c in zip(vs, co):          # linear blend between the two nearest bones along the drop
        s = (ztop - c.z) / seg - 0.5
        k0 = max(0, min(n - 1, int(math.floor(s)))); k1 = min(n - 1, k0 + 1); w1 = max(0.0, min(1.0, s - k0))
        ob.vertex_groups[bones[k0]].add([i], 1.0 - w1, "ADD")
        if k1 != k0:
            ob.vertex_groups[bones[k1]].add([i], w1, "ADD")
    return rig, bones, dict(part_verts=len(vs), drop=round(ztop - zbot, 3), chain=n)


def bind(ob, rig):
    mod = ob.modifiers.new("Armature", "ARMATURE"); mod.object = rig
    ob.parent = rig


def door_angle(t, T, deg, lag):
    """Polished swing (degrees) at time t: hold, anticipation, eased swing, overshoot, damped settle."""
    t = t - lag
    a0, a1, s0, s1 = 0.12 * T, 0.22 * T, 0.22 * T, 0.72 * T
    if t < a0:
        return 0.0
    if t < a1:                                   # anticipation: small pull against the swing
        return -3.0 * math.sin(math.pi * (t - a0) / (a1 - a0))
    if t < s1:
        u = (t - s0) / (s1 - s0)
        return (deg + 4.0) * (u * u * (3 - 2 * u)) ** 1.15
    d = t - s1                                    # overshoot settles back to deg
    return deg + 4.0 * math.exp(-3.2 * d) * math.cos(2 * math.pi * 1.1 * d)


def animate_doors(rig, bones, T, deg, sign):
    sc = bpy.context.scene
    nf = int(T * FPS)
    sc.frame_start, sc.frame_end = 1, nf
    keys = [0.0, 0.12 * T, 0.22 * T, 0.72 * T, T]
    # blocking: stepped key poses (fake user, for the pass comparison)
    blk = bpy.data.actions.new("arch_door_open_blocking"); blk.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = blk
    for bn in bones:
        pb = rig.pose.bones[bn]; pb.rotation_mode = "XYZ"
    for t in keys:
        for bn, s in zip(bones, (-1, 1)):
            pb = rig.pose.bones[bn]
            pb.rotation_euler = (0, 0, 0)
            pb.rotation_euler[1] = math.radians(s * sign * door_angle(t, T, deg, 0.0))
            pb.keyframe_insert("rotation_euler", frame=1 + t * FPS)
    for fc in all_fcurves(blk):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    fin = bpy.data.actions.new("arch_door_open"); fin.use_fake_user = True
    rig.animation_data.action = fin
    out = []
    for f in range(1, nf + 1):
        t = (f - 1) / FPS
        for bn, s, lag in zip(bones, (-1, 1), (0.0, 3.0 / FPS)):     # right leaf trails by 3 frames
            pb = rig.pose.bones[bn]
            pb.rotation_euler = (0, math.radians(s * sign * door_angle(t, T, deg, lag)), 0)
            pb.keyframe_insert("rotation_euler", frame=f)
        out.append(round(door_angle(t, T, deg, 0.0), 2))
    return dict(frames=nf, peak_deg=max(out), end_deg=out[-1], clip="arch_door_open")


def animate_banner(rig, bones, T):
    sc = bpy.context.scene
    nf = int(T * FPS)
    sc.frame_start, sc.frame_end = 1, nf
    rig.animation_data_create()
    blk = bpy.data.actions.new("arch_banner_wind_blocking"); blk.use_fake_user = True
    rig.animation_data.action = blk
    for bn in bones:
        rig.pose.bones[bn].rotation_mode = "XYZ"
    for f in (1, nf // 3, 2 * nf // 3, nf):
        for k, bn in enumerate(bones):
            rig.pose.bones[bn].rotation_euler = (math.radians(6 * math.sin(f / nf * 6.28 + k)), 0, 0)
            rig.pose.bones[bn].keyframe_insert("rotation_euler", frame=f)
    fin = bpy.data.actions.new("arch_banner_wind"); fin.use_fake_user = True
    rig.animation_data.action = fin
    n = len(bones)
    for f in range(1, nf + 1):
        t = (f - 1) / FPS
        gust = 1.0 + 0.6 * math.exp(-((t - 0.45 * T) / 0.35) ** 2)
        for k, bn in enumerate(bones):
            amp = (3.0 + 9.0 * (k + 1) / n) * gust        # grows toward the free edge
            ph = 2 * math.pi * (0.9 * t) - 0.55 * k       # wave travels down the chain
            rx = amp * math.sin(ph) + 4.0 * gust          # wind pushes the cloth back (+Y)
            rz = 0.35 * amp * math.sin(ph * 1.7 + 0.8)    # small twist
            rig.pose.bones[bn].rotation_euler = (math.radians(rx), 0, math.radians(rz))
            rig.pose.bones[bn].keyframe_insert("rotation_euler", frame=f)
    return dict(frames=nf, clip="arch_banner_wind")


def stage(ob, kind):
    sc = bpy.context.scene
    bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    size = (mx - mn).length
    bpy.ops.mesh.primitive_plane_add(size=size * 6, location=(0, 0, 0))
    g = bpy.context.object; gm = bpy.data.materials.new("ground"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.40, 0.37, 1)
    g.data.materials.append(gm)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.2, 0.24, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    c = (mn + mx) / 2
    for nm, loc, e in (("key", (-1.2, -1.6, 1.6), 2.2), ("fill", (1.6, -0.8, 0.8), 0.6), ("rim", (0.4, 1.8, 1.4), 1.4)):
        ld = bpy.data.lights.new(nm, "SUN"); ld.energy = e
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector(loc) * -1).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cd.lens = 40
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    if kind == "doors":                      # frame the doorway three-quarter from the front, so the swing reads
        dm = [ob.matrix_world @ ob.data.vertices[i].co for g in ("door.L", "door.R")
              for i in [v.index for v in ob.data.vertices
                        if ob.vertex_groups[g].index in [x.group for x in v.groups]]]
        dmn = Vector((min(v.x for v in dm), min(v.y for v in dm), min(v.z for v in dm)))
        dmx = Vector((max(v.x for v in dm), max(v.y for v in dm), max(v.z for v in dm)))
        c = (dmn + dmx) / 2
        d = max(dmx.x - dmn.x, dmx.z - dmn.z) * 1.9
        cam.location = c + Vector((-0.45 * d, -0.95 * d, 0.18 * d))
    else:
        d = (mx.z - mn.z) * 1.15
        cam.location = c + Vector((-0.6 * d, -0.9 * d, 0.0))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    r = sc.render
    r.engine = "CYCLES"; sc.cycles.samples = 8; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    r.resolution_x = r.resolution_y = 400; r.resolution_percentage = 100
    r.threads_mode = "FIXED"; r.threads = 1
    r.fps = FPS
    return cam


def render(name, outdir, nf):
    sc = bpy.context.scene
    fr = os.path.join("/tmp/arch_frames", name); os.makedirs(fr, exist_ok=True)
    t0 = time.time(); idx = 0
    for f in range(1, nf + 1, 2):
        sc.frame_set(f); sc.render.filepath = os.path.join(fr, "f_%04d.png" % idx); idx += 1
        bpy.ops.render.render(write_still=True)
    mid = os.path.join(fr, "f_%04d.png" % (idx * 2 // 3))
    subprocess.run(["cp", mid, os.path.join(outdir, name + "_key.png")], check=True)
    mp4 = os.path.join(outdir, name + "_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", os.path.join(fr, "f_%04d.png"),
                    "-vf", f"drawtext=fontfile={FONT}:text='{name}':x=10:y=10:fontsize=16:fontcolor=white:"
                           "box=1:boxcolor=black@0.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4], check=True)
    return time.time() - t0, idx


PREVIEW = {"MAT_Marble": (0.86, 0.84, 0.80), "MAT_Sandstone": (0.72, 0.55, 0.38), "MAT_Gold": (0.83, 0.62, 0.22),
           "MAT_Wood": (0.30, 0.17, 0.08), "MAT_Saffron": (0.95, 0.45, 0.08), "MAT_Red": (0.70, 0.06, 0.05)}


def preview_colours(ob):
    """The Hastinapur kit ships placeholder white materials (texturing is another thread's work). For the demo only,
    tint them by name and switch off their white emission so the moving part reads; the source GLB is not changed."""
    for m in ob.data.materials:
        if not m or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        key = m.name.split(".")[0]
        if b and key in PREVIEW and not b.inputs["Base Color"].links and min(b.inputs["Base Color"].default_value[:3]) > 0.99:
            b.inputs["Base Color"].default_value = (*PREVIEW[key], 1)
            b.inputs["Emission Strength"].default_value = 0.0      # placeholders glow white; off for the demo
            if key == "MAT_Gold":
                b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.35


def run(name, do_render=True):
    path, kind, mats, box, T, deg, sign = ASSETS[name]
    outdir = os.path.join(OUT, name); os.makedirs(outdir, exist_ok=True)
    ob = load(path)
    preview_colours(ob)
    if kind == "doors":
        rig, bones, info = build_doors(ob, name.upper(), mats, box)
        bind(ob, rig); info.update(animate_doors(rig, bones, T, deg, sign))
    else:
        rig, bones, info = build_banner(ob, name.upper(), mats, box)
        bind(ob, rig); info.update(animate_banner(rig, bones, T))
    # contact check: the fixed architecture must not move at all
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    probe = [v.index for v in ob.data.vertices if ob.vertex_groups["root"].index in [g.group for g in v.groups]][:200]
    sc.frame_set(1); a = [(ob.evaluated_get(dg).data.vertices[i].co.copy()) for i in probe]
    sc.frame_set(sc.frame_end); dg = bpy.context.evaluated_depsgraph_get()
    b = [(ob.evaluated_get(dg).data.vertices[i].co.copy()) for i in probe]
    info["static_part_drift_mm"] = round(max((x - y).length for x, y in zip(a, b)) * 1000, 3) if probe else None
    stage(ob, kind)
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, name + "_demo.blend"), compress=True)
    info.update(asset=name, source=path, kind=kind, rig=rig.name, bones=bones,
                actions=sorted(a.name for a in bpy.data.actions))
    if do_render:
        rt, n = render(name, outdir, sc.frame_end)
        info.update(render_s=round(rt, 1), rendered_frames=n)
    json.dump(info, open(os.path.join(outdir, name + "_report.json"), "w"), indent=1)
    print("ARCHDONE", json.dumps(info))


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(ASSETS)
    for a in ids:
        try:
            run(a, "--no-render" not in sys.argv)
        except Exception:
            import traceback; traceback.print_exc()
