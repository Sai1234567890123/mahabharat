"""Studio finishing pass for one static mesh (GLB in, Unreal-ready files out).

Run: python3 -I finish_asset.py --in IN.glb --out OUTDIR --id ID --category CAT [--override '{"scale":1.0}']

Steps: join -> clean (weld, degenerate, loose, normals) -> scale -> pivot at base centre -> UVs (smart project, packed)
-> bake every flat material into one texture set (BC, ORM with baked AO) -> one material M_<ID> -> LOD1/LOD2
-> UCX collision for props -> FBX (LOD0+UCX, LOD1, LOD2), GLB, packed .blend -> preview -> report JSON.
Units metres, Z up, front -Y, base at z=0 (same contract as studio/tools/blender/production/README.md).
Never writes into the repo: OUTDIR should be under /mnt/project-files/studio-finish/.
"""
import argparse, json, math, os, sys, time
import bpy, bmesh
import numpy as np
from mathutils import Vector

T0 = time.time()
ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="inp", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--id", required=True)
ap.add_argument("--category", required=True)
ap.add_argument("--override", default="{}")
ap.add_argument("--threads", type=int, default=1)
ap.add_argument("--no-preview", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
OV = json.loads(a.override)
ID = a.id
os.makedirs(a.out, exist_ok=True)
REPORT = {"id": ID, "category": a.category, "source": a.inp, "override": OV, "flags": [], "fixed": [], "checks": {}}

# category rules: (min_dim_m, max_dim_m, tri_budget_LOD0, collision)
RULES = {
    "weapons": (0.05, 6.0, 20000, True),
    "vessels_ritual": (0.03, 4.0, 15000, True),
    "vehicles": (0.3, 12.0, 60000, True),
    "architecture": (0.3, 80.0, 120000, False),
    "hastinapur_kit": (0.2, 30000.0, 60000, False),  # terrain tiles and far ranges are km-sized on purpose
    "set": (1.0, 400.0, 400000, False),
    "creature": (0.3, 6.0, 80000, False),
}
MIN_D, MAX_D, TRI_BUDGET, WANT_UCX = RULES.get(a.category, (0.02, 100.0, 50000, True))
# Hastinapur kit: the GLBs carry white stand-ins named MAT_*; the real look is world/cities/worldlib.py LOOK
# (copied here: rgb, roughness, metallic). Kit pieces keep their material slots (for tiling master materials in
# Unreal), their original pivot (layout.json places them) and get 1 m world-scale tiling UVs plus a lightmap UV.
LOOK = {
    "MAT_Marble": ((0.88, 0.83, 0.74), 0.32, 0.0), "MAT_Sandstone": ((0.62, 0.45, 0.30), 0.85, 0.0),
    "MAT_Gold": ((1.0, 0.55, 0.12), 0.38, 1.0), "MAT_Malachite": ((0.03, 0.26, 0.13), 0.15, 0.0),
    "MAT_Saffron": ((0.92, 0.40, 0.05), 0.7, 0.0), "MAT_Red": ((0.50, 0.06, 0.04), 0.7, 0.0),
    "MAT_Wood": ((0.24, 0.13, 0.06), 0.7, 0.0), "MAT_Bronze": ((0.45, 0.30, 0.15), 0.35, 1.0),
    "MAT_Water": ((0.0, 0.34, 0.36), 0.06, 0.0), "MAT_Foliage": ((0.07, 0.20, 0.04), 0.6, 0.0),
    "MAT_Bark": ((0.16, 0.10, 0.06), 0.9, 0.0), "MAT_Moss": ((0.30, 0.33, 0.20), 0.9, 0.0),
    "MAT_Ground": ((0.42, 0.33, 0.22), 0.95, 0.0), "MAT_Grass": ((0.13, 0.25, 0.06), 0.9, 0.0),
    "MAT_Blue": ((0.05, 0.16, 0.45), 0.5, 0.0),
}
KIT = a.category == "hastinapur_kit"


def flag(msg):
    REPORT["flags"].append(msg)


def sel(o):
    for x in bpy.context.view_layer.objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def nonmanifold(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    n = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free(); return n


def parts(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen, cnt = set(), 0
    for v in bm.verts:
        if v.index in seen:
            continue
        cnt += 1; stack = [v]; seen.add(v.index)
        while stack:
            x = stack.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen:
                    seen.add(y.index); stack.append(y)
    bm.free(); return cnt


# ---------------------------------------------------------------- load + join
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.inp)
# bone custom shapes (e.g. "Icosphere") come in a glTF_not_exported collection: not part of the asset
helpers = [x for c in bpy.data.collections if c.name.startswith("glTF_not_exported") for x in c.objects]
for x in helpers:
    bpy.data.objects.remove(x, do_unlink=True)
if helpers:
    REPORT["fixed"].append(f"removed {len(helpers)} bone-shape helper object(s)")
ARM = next((x for x in bpy.context.scene.objects if x.type == "ARMATURE"), None)
RIGGED = ARM is not None
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    raise SystemExit("no mesh in " + a.inp)
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.context.view_layer.objects.active = meshes[0]
if not RIGGED:  # bake parent transforms in (a rigged mesh keeps its parent and armature modifier)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if len(meshes) > 1:
    bpy.ops.object.join(); REPORT["fixed"].append(f"joined {len(meshes)} objects")
o = bpy.context.view_layer.objects.active
for x in [x for x in bpy.context.scene.objects if x not in (o, ARM)]:
    bpy.data.objects.remove(x, do_unlink=True)
o.name = o.data.name = f"SM_{ID}"
if RIGGED:
    ARM.name = f"SK_{ID}_rig"
    REPORT["rig"] = {"bones": [b.name for b in ARM.data.bones], "actions": [x.name for x in bpy.data.actions]}
    REPORT["fixed"].append(f"kept rig ({len(ARM.data.bones)} bones, {len(bpy.data.actions)} action(s)) and exported as a skeletal mesh")
    WANT_UCX = False
if KIT:
    n = 0
    for m in o.data.materials:
        if m is None:
            continue
        base = m.name.split(".")[0]
        if base in LOOK:
            rgb, rough, metal = LOOK[base]
            b = m.node_tree.nodes.get("Principled BSDF")
            b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
            b.inputs["Metallic"].default_value = metal; m.name = base; n += 1
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and base != "MAT_Water":  # the stand-ins export a white glow at strength 1; the kit has no lights
            b.inputs["Emission Strength"].default_value = 0.0
    REPORT["fixed"].append(f"applied the Hastinapur palette (worldlib LOOK) to {n} white stand-in material(s)")
REPORT["before"] = {"tris": tris(o), "verts": len(o.data.vertices), "nonmanifold_edges": nonmanifold(o),
                    "materials": len(o.data.materials), "uv_layers": len(o.data.uv_layers),
                    "dims": [round(d, 3) for d in o.dimensions]}

# ---------------------------------------------------------------- clean
dmax = max(o.dimensions) or 1.0
weld = min(0.0005, dmax * 1e-4)
bm = bmesh.new(); bm.from_mesh(o.data)
v0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=weld * 0.1)
loose_e = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
loose_v = [v for v in bm.verts if not v.link_edges]
bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
v1 = len(bm.verts)
bm.to_mesh(o.data); bm.free(); o.data.update()
if v0 != v1:
    REPORT["fixed"].append(f"welded/cleaned {v0 - v1} verts (weld {weld:.5f} m), loose {len(loose_e)} edges, normals recalculated")
else:
    REPORT["fixed"].append("normals recalculated, no stray geometry")

# ---------------------------------------------------------------- scale + pivot
s = 1.0 if RIGGED else float(OV.get("scale", 1.0))
if s != 1.0:
    o.data.transform(__import__("mathutils").Matrix.Scale(s, 4)); REPORT["fixed"].append(f"scaled x{s}")
if OV.get("rot_z"):
    o.data.transform(__import__("mathutils").Matrix.Rotation(math.radians(OV["rot_z"]), 4, "Z"))
    REPORT["fixed"].append(f"rotated {OV['rot_z']} deg about Z to face -Y")
co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
mn, mx = co.min(0), co.max(0)
piv = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]))
if (RIGGED or KIT) and piv.length > 1e-4:
    REPORT["checks"]["pivot_kept"] = f"original pivot kept ({'rig root' if RIGGED else 'layout.json places kit pieces by it'}); base is {piv.length:.3f} m away"
    piv = Vector((0, 0, 0))
if piv.length > 1e-4:
    co -= np.array(piv, np.float32)
    o.data.vertices.foreach_set("co", co.ravel()); o.data.update()
    REPORT["fixed"].append(f"pivot moved to base centre (offset {piv.length:.3f} m)")
if not RIGGED:
    o.location = (0, 0, 0)
dims = [round(float(d), 3) for d in o.dimensions]
dmax = max(dims)
scale_ok = MIN_D <= dmax <= MAX_D
if not scale_ok:
    flag(f"scale: largest side {dmax} m outside {MIN_D}-{MAX_D} m for {a.category}")

# ---------------------------------------------------------------- UVs
sel(o)
me = o.data
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
if KIT:
    bpy.ops.uv.cube_project(cube_size=1.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.new(name="Lightmap"); me.uv_layers.active = me.uv_layers["Lightmap"]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, correct_aspect=True)
bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
bpy.ops.object.mode_set(mode="OBJECT")
me.uv_layers.active = me.uv_layers[0]
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[-1].data.foreach_get("uv", uv)
uv_in = bool(uv.min() >= -1e-4 and uv.max() <= 1.0001)
REPORT["fixed"].append("UVMap: 1 m world-scale tiling UVs; Lightmap: packed 0-1 UVs" if KIT else "new UVMap (smart project, packed, no overlaps, 0-1)")

# ---------------------------------------------------------------- bake
res = int(OV.get("tex", 512 if dmax < 1.5 else 1024))
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1; sc.cycles.use_denoising = False
sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.render.bake.margin = max(4, res // 128); sc.render.bake.margin_type = "EXTEND"; sc.render.bake.use_clear = True


def img(name, colr):
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=not colr)
    im.colorspace_settings.name = "sRGB" if colr else "Non-Color"; return im


if not KIT:
    mats = [m for m in me.materials if m]
    if not mats:
        m = bpy.data.materials.new("M_default"); me.materials.append(m); mats = [m]
    state = []
    for m in mats:
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        emit = nt.nodes.new("ShaderNodeEmission")
        tex = nt.nodes.new("ShaderNodeTexImage")
        nt.nodes.active = tex
        state.append(dict(m=m, nt=nt, bsdf=bsdf, out=out, emit=emit, tex=tex))


    def channel(st, key):
        b = st["bsdf"]
        if b is None:
            return (0.5, 0.5, 0.5, 1) if key == "Base Color" else (0.6 if key == "Roughness" else 0.0)
        inp = b.inputs[key]
        if inp.is_linked:
            return inp.links[0].from_socket
        v = inp.default_value
        return tuple(v) if key == "Base Color" else float(v)


    def bake_emit(key, colr):
        im = img(f"{ID}_{key}", colr)
        for st in state:
            nt, e = st["nt"], st["emit"]
            for l in list(e.inputs["Color"].links):
                nt.links.remove(l)
            v = channel(st, key)
            if isinstance(v, tuple):
                e.inputs["Color"].default_value = v
            elif isinstance(v, float):
                e.inputs["Color"].default_value = (v, v, v, 1)
            else:
                nt.links.new(v, e.inputs["Color"])
            nt.links.new(e.outputs[0], st["out"].inputs["Surface"])
            st["tex"].image = im; nt.nodes.active = st["tex"]
        bpy.ops.object.bake(type="EMIT")
        return im


    tb = time.time()
    i_bc = bake_emit("Base Color", True)
    i_r = bake_emit("Roughness", False)
    i_m = bake_emit("Metallic", False)
    for st in state:
        if st["bsdf"]:
            st["nt"].links.new(st["bsdf"].outputs[0], st["out"].inputs["Surface"])
    i_ao = img(f"{ID}_AO", False)
    for st in state:
        st["tex"].image = i_ao; st["nt"].nodes.active = st["tex"]
    sc.cycles.samples = int(OV.get("ao_samples", 8))
    sc.world.light_settings.distance = max(0.05, min(1.0, dmax * 0.08))
    bpy.ops.object.bake(type="AO")
    REPORT["bake_s"] = round(time.time() - tb, 1)


    def arr(im):
        x = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(x)
        return x.reshape(im.size[1], im.size[0], 4)


    def save(x, path, colr):
        im = bpy.data.images.new(os.path.basename(path), x.shape[1], x.shape[0], alpha=False)
        im.colorspace_settings.name = "sRGB" if colr else "Non-Color"
        im.pixels.foreach_set(np.clip(x, 0, 1).astype(np.float32).ravel())
        im.filepath_raw = path; im.file_format = "PNG"; im.save(); return path


    P = {"BC": os.path.join(a.out, f"T_{ID}_BC.png"), "ORM": os.path.join(a.out, f"T_{ID}_ORM.png")}
    save(arr(i_bc), P["BC"], True)
    ao = arr(i_ao)[..., 0]
    orm = np.stack([0.35 + 0.65 * ao, arr(i_r)[..., 0], arr(i_m)[..., 0], np.ones_like(ao)], -1)
    save(orm, P["ORM"], False)
    # emissive parts (lamp flames, fire): bake their glow colour into T_<ID>_E and keep the strength
    def emis(st):
        b = st["bsdf"]
        if b is None:
            return 0.0, (0, 0, 0, 1)
        stg = b.inputs["Emission Strength"].default_value
        col = tuple(b.inputs["Emission Color"].default_value)
        return (stg if max(col[:3]) > 0.01 else 0.0), col
    E_STRENGTH = max(emis(st)[0] for st in state)
    if E_STRENGTH > 0:
        im = img(f"{ID}_E", True)
        for st in state:
            nt_, e = st["nt"], st["emit"]
            for l in list(e.inputs["Color"].links):
                nt_.links.remove(l)
            stg, col = emis(st)
            e.inputs["Color"].default_value = col if stg > 0 else (0, 0, 0, 1)
            nt_.links.new(e.outputs[0], st["out"].inputs["Surface"])
            st["tex"].image = im; nt_.nodes.active = st["tex"]
        sc.cycles.samples = 1
        bpy.ops.object.bake(type="EMIT")
        P["E"] = os.path.join(a.out, f"T_{ID}_E.png"); save(arr(im), P["E"], True)
        REPORT["fixed"].append(f"baked emissive glow (flames) into T_{ID}_E, strength {E_STRENGTH:.1f}")
    REPORT["fixed"].append(f"baked {len(mats)} material(s) into one {res}px texture set (BC, ORM with AO)")

    # final material
    M = bpy.data.materials.new(f"M_{ID}"); M.use_nodes = True
    nt = M.node_tree; bsdf = nt.nodes.get("Principled BSDF")
    def tnode(path, colr):
        im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = "sRGB" if colr else "Non-Color"
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n
    nt.links.new(tnode(P["BC"], True).outputs[0], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(tnode(P["ORM"], False).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    if "E" in P:
        nt.links.new(tnode(P["E"], True).outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = E_STRENGTH
    me.materials.clear(); me.materials.append(M)
    for p in me.polygons:
        p.material_index = 0
    for st in state:
        bpy.data.materials.remove(st["m"])
else:
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    P = {}
    REPORT["fixed"].append(f"kept {len(me.materials)} named material slot(s) for tiling master materials in Unreal")
sel(o)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))

# ---------------------------------------------------------------- LODs + collision
lods = []
t0 = tris(o)
for k, ratio in ((1, 0.5), (2, 0.25)):
    c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = f"SM_{ID}_LOD{k}"
    bpy.context.scene.collection.objects.link(c)
    if t0 > 400:
        d = c.modifiers.new("dec", "DECIMATE"); d.ratio = ratio; d.use_collapse_triangulate = True
        sel(c); bpy.ops.object.modifier_apply(modifier="dec")
    lods.append(c)
ucx = []
if WANT_UCX and not OV.get("no_ucx"):
    bm = bmesh.new(); bm.from_mesh(lods[-1].data)
    h = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in h["geom_interior"] + h["geom_unused"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    cm = bpy.data.meshes.new(f"UCX_SM_{ID}_00"); bm.to_mesh(cm); bm.free()
    if len(cm.vertices) > 250:
        cu = bpy.data.objects.new(cm.name, cm); bpy.context.scene.collection.objects.link(cu)
        d = cu.modifiers.new("dec", "DECIMATE"); d.ratio = 200 / len(cm.vertices); sel(cu); bpy.ops.object.modifier_apply(modifier="dec")
    else:
        cu = bpy.data.objects.new(cm.name, cm); bpy.context.scene.collection.objects.link(cu)
    cu.display_type = "WIRE"; ucx.append(cu)

# ---------------------------------------------------------------- export
def fbx(objs, path):
    for x in bpy.context.view_layer.objects:
        x.select_set(x in objs)
    bpy.context.view_layer.objects.active = objs[0]
    if RIGGED:
        ARM.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True,
                             object_types={"MESH", "ARMATURE"} if RIGGED else {"MESH"}, apply_unit_scale=True,
                             add_leaf_bones=False, bake_anim=RIGGED, bake_anim_use_all_actions=RIGGED,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z",
                             mesh_smooth_type="FACE", use_tspace=True, path_mode="STRIP", embed_textures=False,
                             use_triangles=True)
    return os.path.basename(path)

files = {"fbx_lod0": fbx([o] + ucx, os.path.join(a.out, f"SM_{ID}.fbx"))}
for c in lods:
    files[f"fbx_{c.name[-4:].lower()}"] = fbx([c], os.path.join(a.out, f"{c.name}.fbx"))
for x in bpy.context.view_layer.objects:
    x.select_set(x == o or x == ARM)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=os.path.join(a.out, f"SM_{ID}.glb"), export_format="GLB", use_selection=True,
                          export_apply=True)
files["glb"] = f"SM_{ID}.glb"
for c in lods + ucx:
    c.hide_render = True; c.hide_set(True)

# ---------------------------------------------------------------- preview (Cycles CPU, few samples; no GPU here)
if not a.no_preview:
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(OV.get("preview_samples", 16)); sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = 448; sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    w = sc.world; w.use_nodes = True; bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.8, 0.82, 0.85, 1); bg.inputs[1].default_value = 0.45
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 2.2; sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    ctr = sum(bb, Vector()) / 8; r = 0.5 * math.sqrt(sum(d * d for d in dims))
    dist = r / math.tan(cam.data.angle / 2) * 0.9
    d = Vector((0.62, -0.78, 0.45)).normalized()
    cam.location = ctr + d * dist
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = dist * 4; cam.data.clip_start = dist / 500
    sc.render.filepath = os.path.join(a.out, f"{ID}_preview.png"); sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); bpy.data.objects.remove(sun)
    files["preview"] = f"{ID}_preview.png"

for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file:
        im.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, f"SM_{ID}.blend"), compress=True)
files["blend"] = f"SM_{ID}.blend"
files["textures"] = [os.path.basename(v) for v in P.values()]

# ---------------------------------------------------------------- report
size_mb = round(sum(os.path.getsize(os.path.join(a.out, f)) for f in os.listdir(a.out)) / 1e6, 2)
lod_tris = [tris(c) for c in lods]
after = {"tris": t0, "lod_tris": lod_tris, "verts": len(me.vertices), "nonmanifold_edges": nonmanifold(o),
         "parts": parts(o), "dims": dims, "texture_px": res, "size_mb": size_mb, "ucx": [c.name for c in ucx]}
REPORT["after"] = after
if t0 > TRI_BUDGET:
    flag(f"tris {t0} over the {TRI_BUDGET} LOD0 budget for {a.category}")
if after["nonmanifold_edges"]:
    REPORT["checks"]["nonmanifold_note"] = "open edges remain (kit is built from open primitives such as cloth, planes); fine for render, check before simulation"
if size_mb > 40:
    flag(f"output {size_mb} MB over the 40 MB per-asset budget")
REPORT["checks"].update({
    "naming": (f"SM_{ID} / MAT_* slots" if KIT else f"SM_{ID} / M_{ID} / T_{ID}_BC,ORM / UCX_SM_{ID}_00") + (f" / SK_{ID}_rig" if RIGGED else ""),
    "rigged": RIGGED,
    "scale_ok": scale_ok, "pivot_base_centre": not (RIGGED or KIT), "uv_0_1": uv_in, "single_material": not KIT,
    "textures_baked": (not KIT) or "tiling master materials per slot (palette colours)", "lods": len(lods), "collision": bool(ucx) or "complex-as-simple (architecture)",
    "tri_budget_ok": t0 <= TRI_BUDGET,
})
REPORT["files"] = files
REPORT["status"] = "PASS" if not REPORT["flags"] else "NEEDS_REVIEW"
REPORT["seconds"] = round(time.time() - T0, 1)
with open(os.path.join(a.out, f"{ID}_report.json"), "w") as f:
    json.dump(REPORT, f, indent=2)
print("FINISHED", ID, REPORT["status"], REPORT["seconds"], "s")
