#!/usr/bin/env python3
"""Production pass for the Hastinapur chariot horse: the existing white horse refined, retextured and re-rigged.

  python3 -I horse_refine.py before                 before sheet of the current rig (4 views and a trot frame)
  python3 -I horse_refine.py build [--faces 34000] [--tex 4096] [--threads 2] [--retopo voxel|quadriflow] [--reuse-clean]
  python3 -I horse_refine.py after PROD.blend       after sheet, before/after sheet, close-up sheet
  python3 -I horse_refine.py video PROD.blend       480 px MP4 of the gallop cycle

Inputs (read only): studio/assets/hastinapur/hst_white_horse.glb (the 590k-triangle TRELLIS horse, 2K base colour)
and studio/assets/hastinapur/hst_white_horse_rig.blend (horse_rig.py: 90k decimated triangles, 21 bones, bone heat).
`before` renders the rig blend as horse_rig.py left it, posed with horse_gaits.py.

`build` works from the GLB, never from the decimated rig mesh:
  1. Clean-up with retopo.py's own functions (weld the TRELLIS splits, drop floaters, fill holes, Taubin smoothing
     along the normal). The result is HORSE_high, the bake source, kept at the original scale (2.40 m to the ear
     tips, hooves at z 0, facing -Y) so horse_team.py and karna_chariot.py place it exactly as before.
  2. Quad retopology: retopo.voxel_for_faces (all quads), inner cavity shells dropped, relaxed and projected back
     onto the high mesh (retopo.relax_and_project); the head split once, eyes and muzzle twice; the lip line cut
     open for mouth_open. --retopo quadriflow tries QuadriFlow first (retopo.quadriflow) but on this mesh the
     harness straps give the base 500+ handles and QuadriFlow returns lace, so the result is only accepted if it
     covers the high mesh. The plume is cut off (a remesh turns its feather sheets into a blob) and the TRELLIS
     plume itself, decimated, goes back on after the bake with its own UVs and the TRELLIS colour map.
     LOD0 HORSE_body; LOD1 and LOD2 are collapse-decimated copies (same UVs, textures and weights).
  3. UVs with texture.unwrap (smart-projection charts, minimum-stretch flattening, equal texel density, packing).
  4. Cycles CPU bakes from HORSE_high: base colour (emission, no light), tangent normal, AO, position and normal of
     the low mesh. The coat is then repainted in numpy: the TRELLIS blotches and painted shading are replaced by an
     even warm white with soft large-scale variation, a fine hair-direction pattern (noise stretched along a flow
     field that runs back and down the body, down the legs) in the base colour and the normal map, grey-black hooves,
     dark eyes with a wet highlight-friendly roughness, dark nostrils and mouth line, and a slightly cooler,
     stranded mane and tail so they read apart from the neck. The gold harness is found by colour (yellow, saturated)
     and kept with its baked detail, made metallic with a lower roughness. Files textures/white_horse_{BC,N,ORM}.png
     (4K) plus 2K copies for the GLB.
  5. Rig HORSE_rig: every bone of horse_rig.py with the same names, positions and roll (local X = world X), so
     horse_gaits.key/pose work unchanged, plus tail.3, tail.4, ear.L, ear.R, mane.1-4 (along the crest) and a
     forelock bone. Weights: bone heat on the watertight LOD0, then smoothed along the mesh with limits per region
     (shoulder, hip, neck blends widened, legs kept to their side), max 4 influences, normalised.
  6. Shape keys on HORSE_body: nostril_flare, ears_back, eye_blink (+ blink_L, blink_R), mouth_open (+ jawOpen).
  7. Gaits: horse_gaits.GAITS gets walk and canter added at run time (horse_gaits.py itself is not changed), then one
     Action per gait (gait_walk, gait_trot, gait_canter, gait_gallop, gait_stand), one exact cycle each at 24 fps,
     keyed with horse_gaits.pose plus simple secondary motion (lagged tail, mane and ear swing).

Outputs (OUT = /mnt/project-files/production_assets/white_horse/, env PROD_OUT changes the root):
  OUT/white_horse_prod.blend  OUT/white_horse_prod.glb (gait actions)  OUT/white_horse_prod.json (report)
  OUT/textures/*.png  OUT/checks/white_horse_{before,after,before_after,closeup}.jpg  OUT/checks/white_horse_gallop.mp4
Never writes over an existing file (adds _v2, _v3 ...). Renders: Cycles CPU, 2 threads, <= 16 samples.
"""
import argparse, json, math, os, pathlib, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.append(str(HERE.parent))                       # horse_gaits.py
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import common

NAME, IDENT = "white_horse", "HORSE"
ASSETS = REPO / "studio/assets/hastinapur"
GLB = ASSETS / "hst_white_horse.glb"
RIG_BLEND = ASSETS / "hst_white_horse_rig.blend"
OUT = common.OUT_ROOT / NAME
TMP = pathlib.Path("/tmp/prod/horse")
FOCUS = (Vector((-0.45, -1.30, 0.0)), Vector((0.45, 1.30, 2.45)))     # one framing for before and after
VIEWS = (0, 45, 90, 180)
TROT_T = 0.20                                            # seconds into the trot cycle for the trot frame
THREADS = 2
T0 = time.time()
TIMES, WARN = {}, []


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def warn(msg):
    WARN.append(msg); log("WARNING", msg)


def threads(sc, n=THREADS):
    sc.render.threads_mode = "FIXED"; sc.render.threads = n


def gaits():
    """horse_gaits with walk and canter added (in memory only); returns the module"""
    import horse_gaits
    G = horse_gaits.GAITS
    # walk: four-beat lateral sequence (left hind, left fore, right hind, right fore), three hooves down most of the time
    G.setdefault("walk", dict(period=1.10, ph=dict(hL=0.00, fL=0.75, hR=0.50, fR=0.25), stance=0.62,
                              reach=-17, push=14, bob=0.012))
    # canter: three-beat, right lead (left hind; right hind with left fore; right fore), one suspension
    G.setdefault("canter", dict(period=0.62, ph=dict(hL=0.00, hR=0.30, fL=0.30, fR=0.58), stance=0.40,
                                reach=-32, push=26, bob=0.06))
    return horse_gaits


# ----------------------------------------------------------------------------------------------------------- renders
def clear_studio():
    for o in list(bpy.context.scene.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o)


def shoot(objs, prefix, angles, size=450, samples=16, focus=FOCUS, lens=85):
    clear_studio()
    sc = bpy.context.scene
    threads(sc)
    paths = common.camera_views(objs, prefix, angles=angles, size=size, samples=samples, lens=lens, focus=focus)
    return paths


def floor(z=0.0):
    me = bpy.data.meshes.new("check_floor")
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("check_floor", me); o.location.z = z
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("check_floor"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.32, 0.3, 0.28, 1)
    b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    return o


def views_and_trot(rig, meshes, prefix, size=450, samples=16):
    """4 views at rest (gait 'stand' pose off: rest pose), then a side view of the trot frame"""
    hg = gaits()
    for b in rig.pose.bones:
        b.rotation_mode = "XYZ"; b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    bpy.context.view_layer.update()
    fl = floor()
    shots = shoot(meshes + [fl], prefix, VIEWS, size, samples)
    hg.pose(rig, "trot", TROT_T)
    bpy.context.view_layer.update()
    shots += shoot(meshes + [fl], prefix + "_trot", (90,), size, samples)
    for b in rig.pose.bones:
        b.rotation_euler = (0, 0, 0)
    rig.location.z = rig.get("base_z", rig.location.z)
    bpy.data.objects.remove(fl)
    return shots


CLOSE = [  # (tag, focus box, angle, lens)
    ("head_side", (Vector((-0.2, -1.22, 1.45)), Vector((0.2, -0.45, 2.45))), 90, 85),
    ("head_front", (Vector((-0.3, -1.2, 1.45)), Vector((0.3, -0.7, 2.45))), 20, 85),
    ("legs", (Vector((-0.3, -0.75, 0.0)), Vector((0.3, 1.05, 0.75))), 60, 85),
    ("hooves", (Vector((-0.3, -0.62, 0.0)), Vector((0.3, -0.2, 0.32))), 30, 85),
    ("harness", (Vector((-0.4, -0.8, 0.85)), Vector((0.4, 0.2, 1.75))), 40, 85),
]


def closeups(meshes, prefix, size=450, samples=16):
    fl = floor()
    out = []
    for tag, box, ang, lens in CLOSE:
        out += shoot(meshes + [fl], f"{prefix}_{tag}", (ang,), size, samples, focus=box, lens=lens)
    bpy.data.objects.remove(fl)
    return out


def cmd_before(a):
    common.load(RIG_BLEND)
    rig = bpy.data.objects["HORSE_rig"]; body = bpy.data.objects["HORSE_body"]
    chk = common.out_dir(NAME, "checks")
    TMP.mkdir(parents=True, exist_ok=True)
    shots = views_and_trot(rig, [body], str(TMP / "before"), a.size, a.samples)
    sheet = common.contact_sheet(shots, common.no_overwrite(chk / f"{NAME}_before.jpg"), cols=len(shots))
    close = closeups([body], str(TMP / "before_close"), a.size, a.samples)
    common.contact_sheet(close, common.no_overwrite(chk / f"{NAME}_closeup_before.jpg"), cols=len(close))
    st = common.stats(body)
    rep = dict(stage="before", input=str(RIG_BLEND), body=st, bones=len(rig.data.bones),
               bone_names=[b.name for b in rig.data.bones], vertex_groups=len(body.vertex_groups),
               shape_keys=0 if not body.data.shape_keys else len(body.data.shape_keys.key_blocks),
               textures={i.name: list(i.size) for i in bpy.data.images if i.size[0]},
               shots=shots, sheet=str(sheet))
    common.report(TMP / "before.json", rep)
    shutil.copy(TMP / "before.json", common.no_overwrite(OUT / f"{NAME}_before.json"))

# ------------------------------------------------------------------------------------------------------ landmarks
# measured on the GLB (side renders with markers, rays from +X); x is found again by ray casting at build time
EYE = (0.123, -0.951, 1.821)
NOSTRIL_YZ = (-1.135, 1.532)
MOUTH_Z, MOUTH_Y0 = 1.495, -1.035          # lip line height, and how far back the mouth slit runs (corner)
EAR_BASE, EAR_TIP = (0.10, -0.885, 2.00), (0.08, -0.955, 2.12)
PLUME = ((0.0, -0.865, 2.08), (0.0, -0.80, 2.38))
COAT = np.array([0.885, 0.87, 0.835], np.float32)             # sRGB warm white


def in_plume(c):
    """the green feather plume and its gold holder on the poll (thin sheets a voxel remesh turns into a blob)"""
    x, y, z = c[0], c[1], c[2]
    return (z > 2.14 and -1.0 < y < -0.5 and abs(x) < 0.17) or (z > 2.06 and abs(x) < 0.035 and -0.93 < y < -0.79)


def ray_x(bvh, y, z, side=1):
    h = bvh.ray_cast(Vector((0.6 * side, y, z)), Vector((-side, 0, 0)), 1.0)
    return h[0]


def crest_profile(bvh):
    """top of the neck along the centre line (rays down from just under the plume), y -> z"""
    ys = np.arange(-0.86, -0.12, 0.02)
    zs = []
    for y in ys:
        h = bvh.ray_cast(Vector((0, y, 2.06)), Vector((0, 0, -1)), 1.5)
        zs.append(h[0].z if h[0] is not None else np.nan)
    zs = np.array(zs)
    ok = np.isfinite(zs)
    return ys[ok], zs[ok]


# ------------------------------------------------------------------------------------------------------ geometry
def import_high(rep):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    high = next(o for o in bpy.data.objects if o.type == "MESH")
    for o in list(bpy.data.objects):
        if o is not high:
            bpy.data.objects.remove(o)
    high.name = high.data.name = f"{IDENT}_high"
    me = high.data
    keep = next(u.name for u in me.uv_layers if u.active_render)
    for n in [u.name for u in me.uv_layers if u.name != keep]:
        me.uv_layers.remove(me.uv_layers[n])
    common.apply_all_transforms([high])
    rep["high_in"] = dict(verts=len(me.vertices), faces=len(me.polygons), dims=[round(x, 3) for x in high.dimensions])
    log("imported", rep["high_in"])
    return high


def densify(o, mask_fn, rounds=1):
    """split the quads whose vertices all pass MASK_FN once per round (4 quads each), ring triangles joined back
    into quads: the same method as retopo.densify_face, with any region"""
    n = 0
    for _ in range(rounds):
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        faces = [f for f in bm.faces if all(mask_fn(v.co) for v in f.verts)]
        if not faces:
            bm.free(); break
        edges = list({e for f in faces for e in f.edges})
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, quad_corner_type="INNER_VERT")
        ng = [f for f in bm.faces if len(f.verts) > 4]
        if ng:
            tri = bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")["faces"]
            bmesh.ops.join_triangles(bm, faces=tri, angle_face_threshold=math.pi, angle_shape_threshold=math.pi)
        bm.to_mesh(me); bm.free(); me.update()
        n += len(faces)
    return n


def remove_plume(lod0, rep):
    """cut the remeshed plume blob off LOD0 and close the poll (the TRELLIS plume goes back on after the bake)"""
    me = lod0.data
    bm = bmesh.new(); bm.from_mesh(me)
    kill = [v for v in bm.verts if in_plume(v.co)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bnd = [e for e in bm.edges if e.is_boundary]
    nf = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)["faces"]
    if nf:
        tri = bmesh.ops.triangulate(bm, faces=nf)["faces"]
        bmesh.ops.join_triangles(bm, faces=tri, angle_face_threshold=math.pi, angle_shape_threshold=math.pi)
    bm.to_mesh(me); bm.free(); me.update()
    rep["plume"] = dict(lod0_verts_removed=len(kill), holes_closed=len(nf))


def attach_plume(body, high, faces, tex_dir, rep):
    """the TRELLIS plume itself, collapse-decimated to FACES, with its own UVs and the TRELLIS colour texture
    (thin feather sheets keep their shape this way; a remesh turns them into a blob). Weights: holder on the head,
    feathers on the plume bone."""
    hb = bmesh.new(); hb.from_mesh(high.data)
    drop = [v for v in hb.verts if not in_plume(v.co)]
    bmesh.ops.delete(hb, geom=drop, context="VERTS")
    pm = bpy.data.meshes.new("plume_src"); hb.to_mesh(pm); hb.free()
    for n in [u.name for u in pm.uv_layers][1:]:
        pm.uv_layers.remove(pm.uv_layers[n])
    pm.uv_layers[0].name = body.data.uv_layers.active.name
    po = bpy.data.objects.new("plume_src", pm); bpy.context.scene.collection.objects.link(po)
    n0 = len(pm.polygons)
    d = po.modifiers.new("dec", "DECIMATE"); d.ratio = min(1.0, faces / max(n0, 1))
    with bpy.context.temp_override(object=po, active_object=po, selected_objects=[po], selected_editable_objects=[po]):
        bpy.ops.object.modifier_apply(modifier=d.name)
    bm = bmesh.new(); bm.from_mesh(po.data)
    bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=math.radians(30),
                             angle_shape_threshold=math.radians(30), cmp_uvs=True)
    bm.to_mesh(po.data); bm.free()
    for p in po.data.polygons:
        p.use_smooth = True
    # material: the TRELLIS colour map, saved next to the other textures
    src = next(m for m in high.data.materials if m)
    import texture
    img = texture.upstream_image(next(n for n in src.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]).image
    path = common.no_overwrite(tex_dir / f"{NAME}_plume_BC.png")
    im2 = img.copy(); im2.filepath_raw = str(path); im2.file_format = "PNG"; im2.save()
    mat = bpy.data.materials.new(f"{IDENT}_plume")
    nt = mat.node_tree if mat.node_tree else None
    if nt is None:
        mat.use_nodes = True; nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(path), check_existing=True)
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    po.data.materials.append(mat)
    co = np.array([v.co[:] for v in po.data.vertices])
    wp = np.clip((co[:, 2] - 2.08) / 0.08, 0.3, 1.0)
    gp, gh = po.vertex_groups.new(name="plume"), po.vertex_groups.new(name="head")
    for i, w in enumerate(wp):
        gp.add([i], float(w), "REPLACE"); gh.add([i], float(1 - w), "REPLACE")
    n1 = len(po.data.polygons)
    with bpy.context.temp_override(active_object=body, selected_editable_objects=[body, po], selected_objects=[body, po]):
        bpy.ops.object.join()
    rep["plume"].update(trellis_faces=n0, kept_faces=n1, texture=str(path))
    log("plume", rep["plume"])


def cut_mouth(o):
    """open a lip line: bisect the muzzle at MOUTH_Z ahead of the mouth corners and split the cut edges"""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    faces = [f for f in bm.faces if all(v.co.y < MOUTH_Y0 and abs(v.co.z - MOUTH_Z) < 0.04 for v in f.verts)]
    geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, MOUTH_Z), plane_no=(0, 0, 1))
    cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng, quad_method="BEAUTY", ngon_method="BEAUTY")
    cut = [e for e in cut if e.is_valid]
    bmesh.ops.split_edges(bm, edges=cut)
    bm.to_mesh(me); bm.free(); me.update()
    return len(cut)


def manifold_fix(o, rounds=4):
    """QuadriFlow refuses voxel meshes with a few non-manifold vertices where thin parts touch: cut those out and
    close the holes again"""
    me = o.data
    total = 0
    for _ in range(rounds):
        bm = bmesh.new(); bm.from_mesh(me)
        # voxel meshes keep separate, coincident vertices where two surfaces touch; QuadriFlow's own weld joins
        # them into non-manifold fans, so weld them here and cut the fans out
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bad = [v for v in bm.verts if not v.is_manifold or v.is_boundary]
        bad += [v for e in bm.edges if not e.is_manifold for v in e.verts]
        bad = list(set(bad))
        if not bad:
            bm.free(); break
        total += len(bad)
        bmesh.ops.delete(bm, geom=bad, context="VERTS")
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bnd = [e for e in bm.edges if e.is_boundary]
        nf = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)["faces"]
        if nf:
            bmesh.ops.triangulate(bm, faces=nf)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me); bm.free(); me.update()
    return total


def drop_inner_shells(o):
    """delete closed shells with a negative signed volume: the cavities a voxel remesh of the TRELLIS mesh makes
    inside the body (they face inward, waste faces, and make bone heat and the unwrap fail)"""
    import retopo
    me = o.data
    co, tot, loops = retopo.mesh_arrays(me)
    lab = retopo.components(len(co), retopo.edge_array(me))
    start = np.zeros(len(tot), np.int64); start[1:] = np.cumsum(tot)[:-1]
    fl = lab[loops[start]]
    V = np.zeros(lab.max() + 1)
    for k in range(1, tot.max() - 1):                       # fan triangles (0, k, k+1) of every face
        m = tot > k + 1
        a, b, c = co[loops[start[m]]], co[loops[start[m] + k]], co[loops[start[m] + k + 1]]
        np.add.at(V, fl[m], (a * np.cross(b, c)).sum(1) / 6)
    roots = np.unique(lab)
    bad = roots[V[roots] <= 0]
    log("shell volumes (m3)", sorted(np.round(V[roots], 4).tolist())[:6], "...", sorted(np.round(V[roots], 4).tolist())[-3:])
    if len(bad):
        kill = np.isin(lab, bad)
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(kill)[0]], context="VERTS")
        bm.to_mesh(me); bm.free(); me.update()
    return int(len(bad))


def orient_high(high, low):
    """turn every face of the bake source to face the same way as the nearest LOD0 surface: the clean-up's
    normal recalculation flips whole regions of the non-manifold TRELLIS mesh, and a flipped source bakes
    inverted normals and black AO"""
    bvh = BVHTree.FromObject(low, bpy.context.evaluated_depsgraph_get())
    me = high.data
    n = len(me.polygons)
    cen = np.empty(n * 3); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3)
    nor = np.empty(n * 3); me.polygons.foreach_get("normal", nor); nor = nor.reshape(-1, 3)
    flip = np.zeros(n, bool)
    for i in range(n):
        r = bvh.find_nearest(Vector(cen[i]))
        if r[1] is not None and (r[1].x * nor[i, 0] + r[1].y * nor[i, 1] + r[1].z * nor[i, 2]) < 0:
            flip[i] = True
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for i in np.nonzero(flip)[0]:
        bm.faces[int(i)].normal_flip()
    bm.to_mesh(me); bm.free(); me.update()
    return int(flip.sum())


def make_lod0(high, a, rep):
    import retopo
    H = high.dimensions.z
    cache = TMP / "high_clean.blend"
    if a.reuse_clean and cache.exists():                 # development: skip the four-minute clean-up
        with bpy.data.libraries.load(str(cache), link=False) as (src, dst):
            dst.meshes = [f"{IDENT}_high"]
        old = high.data; high.data = dst.meshes[0]; bpy.data.meshes.remove(old)
        high.data.name = f"{IDENT}_high"
        rep["cleanup"] = dict(reused=str(cache))
    else:
        retopo.cleanup(high, H, a.min_island, rep)
        retopo.sculpt_cleanup(high, H, a.smooth, rep)
        for p in high.data.polygons:
            p.use_smooth = True
        if a.reuse_clean:
            bpy.data.libraries.write(str(cache), {high.data}, compress=True)
    TIMES["cleanup"] = round(time.time() - T0, 1)
    area_log = lambda tag: log("surface m2", tag, round(sum(p.area for p in lod0.data.polygons), 3))
    t = time.time()
    # QuadriFlow needs a modest, manifold input: a voxel remesh at about QF_INPUT x the target faces (finer bases
    # either run out of memory here or fail on the harness straps' many handles), welded and fan-free
    area = sum(p.area for p in high.data.polygons)
    import glob
    before_qf = set(glob.glob("/tmp/prod/stage1/qf_*"))
    arrs = None
    tries = ((a.qf_input, 0), (a.qf_input * 0.75, 1)) if a.retopo == "quadriflow" else ()
    for k, (mult, seed) in enumerate(tries):
        voxel = math.sqrt(area / (a.faces * mult))
        base = retopo.voxel_copy(high, voxel, f"{IDENT}_voxel")
        shells, dropped = retopo.keep_main_shells(base, frac=0.002)
        inner = drop_inner_shells(base)
        cut = manifold_fix(base)
        me = base.data
        genus = (2 - (len(me.vertices) - len(me.edges) + len(me.polygons))) // 2
        rep.setdefault("quadriflow_tries", []).append(dict(voxel_mm=round(voxel * 1000, 2), faces_in=len(me.polygons),
                                                           genus=int(genus), fans_cut=cut, seed=seed,
                                                           inner_shells_dropped=inner))
        arrs, dt = retopo.quadriflow(base, a.faces, False, a.qf_timeout, seed=seed)
        rep["quadriflow_tries"][-1].update(ok=arrs is not None, seconds=round(dt, 1))
        log("quadriflow try", rep["quadriflow_tries"][-1])
        bpy.data.objects.remove(base)
        if arrs is not None:
            # QuadriFlow on a base with hundreds of handles can return lace: a surface with big holes that still
            # passes its own checks. Accept it only if it covers the high mesh.
            me = retopo.mesh_from_arrays("qf_check", *arrs)
            qo = bpy.data.objects.new("qf_check", me); bpy.context.scene.collection.objects.link(qo)
            retopo.tidy_lod(qo)
            dist = retopo.distances(qo, BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get()), high, H, 20000)
            bpy.data.objects.remove(qo); bpy.data.meshes.remove(me)
            rep["quadriflow_tries"][-1]["coverage"] = dist
            if dist["high_to_lod_p95_mm"] > 12:
                log("QuadriFlow result does not cover the high mesh", dist); arrs = None; continue
            break
    for d in set(glob.glob("/tmp/prod/stage1/qf_*")) - before_qf:          # leftovers of failed tries
        shutil.rmtree(d, ignore_errors=True)
    if arrs is None:
        if tries:
            warn("QuadriFlow gave no usable mesh (see quadriflow_tries), voxel quad remesh used")
        lod0, _ = retopo.voxel_for_faces(high, a.faces, H, f"{IDENT}_body")
    else:
        me = retopo.mesh_from_arrays(f"{IDENT}_body", *arrs)
        lod0 = bpy.data.objects.new(f"{IDENT}_body", me); bpy.context.scene.collection.objects.link(lod0)
    rep["retopo_method"] = "quadriflow" if arrs is not None else "voxel"
    area_log("quadriflow")
    rep["tidy"] = retopo.tidy_lod(lod0)
    # QuadriFlow on this many handles leaves zero-length edges and a few non-manifold fans; bone heat and the
    # minimum-stretch unwrap both fail on those, so weld, dissolve and cut them out
    bm = bmesh.new(); bm.from_mesh(lod0.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    ng = [f for f in bm.faces if len(f.verts) > 4]
    if ng:
        bmesh.ops.triangulate(bm, faces=ng)
    bm.to_mesh(lod0.data); bm.free(); lod0.data.update()
    rep["tidy"]["fans_cut"] = manifold_fix(lod0)
    rep["tidy"]["inner_shells_dropped"] = drop_inner_shells(lod0)
    area_log("tidy")
    bvh = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
    retopo.relax_and_project(lod0, bvh, H, iters=3)
    TIMES["retopo"] = round(time.time() - t, 1)
    area_log("relax")
    log("LOD0", retopo.topology(lod0))
    # more edges where the face has to move: the head once, the eyes, nostrils and lips twice
    eL = Vector(EYE); eR = Vector((-EYE[0], EYE[1], EYE[2]))
    head = lambda c: c.y < -0.70 and c.z > 1.38 and not in_plume(c)
    n1 = densify(lod0, head)
    feat = lambda c: ((c - eL).length < 0.055 or (c - eR).length < 0.055 or
                      (c.y < -1.0 and 1.43 < c.z < 1.62))
    n2 = densify(lod0, feat)
    area_log("densify")
    retopo.relax_and_project(lod0, bvh, H, iters=1)
    area_log("relax2")
    rep["densified_faces"] = dict(head=n1, eyes_muzzle=n2)
    remove_plume(lod0, rep)
    area_log("plume")
    rep["mouth_cut_edges"] = cut_mouth(lod0)
    area_log("mouth")
    for p in lod0.data.polygons:
        p.use_smooth = True
    rep["high_faces_flipped"] = orient_high(high, lod0)
    log("high faces turned outward", rep["high_faces_flipped"])
    rep["lod0_topology"] = retopo.topology(lod0)
    rep["lod0_vs_high"] = retopo.distances(lod0, bvh, high, H, samples=30000)
    log("LOD0 final", rep["lod0_topology"], rep["lod0_vs_high"])
    return lod0, bvh


# ------------------------------------------------------------------------------------------------------ painting
_PERM = np.random.default_rng(7).random(1 << 20).astype(np.float32)


def vnoise(P):
    """value noise in 0..1 at points P (N x 3), smooth trilinear interpolation of a hashed lattice"""
    i = np.floor(P); f = (P - i).astype(np.float32); i = i.astype(np.int64)
    u = f * f * (3 - 2 * f)
    def h(dx, dy, dz):
        k = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791)
        return _PERM[k & ((1 << 20) - 1)]
    x0 = h(0, 0, 0) * (1 - u[:, 0]) + h(1, 0, 0) * u[:, 0]
    x1 = h(0, 1, 0) * (1 - u[:, 0]) + h(1, 1, 0) * u[:, 0]
    x2 = h(0, 0, 1) * (1 - u[:, 0]) + h(1, 0, 1) * u[:, 0]
    x3 = h(0, 1, 1) * (1 - u[:, 0]) + h(1, 1, 1) * u[:, 0]
    y0 = x0 * (1 - u[:, 1]) + x1 * u[:, 1]; y1 = x2 * (1 - u[:, 1]) + x3 * u[:, 1]
    return y0 * (1 - u[:, 2]) + y1 * u[:, 2]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def flow_field(P, N):
    """hair direction: back and a little down on the body, down the legs, down and back on the neck, toward the
    muzzle on the face, down the tail; made tangent to the surface"""
    y, z = P[:, 1], P[:, 2]
    F = np.tile(np.array([0, 1.0, -0.35], np.float32), (len(P), 1))
    neck = smoothstep(-0.15, -0.35, y) * smoothstep(1.35, 1.5, z)
    F = F * (1 - neck[:, None]) + neck[:, None] * np.array([0, 0.45, -1.0], np.float32)
    head = smoothstep(-0.78, -0.88, y) * smoothstep(1.4, 1.5, z)
    F = F * (1 - head[:, None]) + head[:, None] * np.array([0, -1.0, -0.7], np.float32)
    legs = smoothstep(0.95, 0.80, z)
    F = F * (1 - legs[:, None]) + legs[:, None] * np.array([0, 0.05, -1.0], np.float32)
    tail = smoothstep(1.0, 1.08, y) * smoothstep(1.45, 1.35, z)
    F = F * (1 - tail[:, None]) + tail[:, None] * np.array([0, 0.15, -1.0], np.float32)
    F -= (F * N).sum(1, keepdims=True) * N
    return F / np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-6)


def hair_noise(P, F, kc, ka):
    """noise stretched along F: streaks about 1/kc wide and 1/ka long"""
    s = (P * F).sum(1, keepdims=True)
    Q = P * kc + (ka - kc) * s * F
    return vnoise(Q)


def rgb_hsv(c):
    mx, mn = c.max(-1), c.min(-1); d = mx - mn
    h = np.zeros_like(mx)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = d > 1e-6
    hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
    h[hr] = ((g - b)[hr] / d[hr]) % 6; h[hg] = (b - r)[hg] / d[hg] + 2; h[hb] = (r - g)[hb] / d[hb] + 4
    return h / 6, np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0), mx


def dilate(m, r):
    import texture
    return texture.box(m.astype(np.float32), r) > 0.01


def erode(m, r):
    import texture
    return texture.box(m.astype(np.float32), r) > 0.99


def paint(bc, nm, ao, pos, nrm, cov, eyes, nostrils, crest, density, rep):
    """returns new BC (sRGB), N (0..1) and ORM, plus a class map for the mask sheet"""
    import texture
    S = bc.shape[0]
    t = time.time()
    hsv_h, hsv_s, hsv_v = rgb_hsv(bc)
    sat = texture.box(hsv_s, 1)
    colour = (sat > 0.17) & cov
    rs = max(1, S // 1024)
    colour = erode(dilate(colour, 3 * rs), 3 * rs)            # close the dark outlines inside the harness
    colour = dilate(erode(colour, rs), rs)                    # drop specks in the coat (thin tassels must stay)
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    hoof = colour & (z < 0.25)
    hoof = dilate(hoof, 2) & (z < 0.2)
    plume = colour & (z > 2.08) & (np.abs(x) < 0.12) & (y > -0.95) & (y < -0.55)
    harness = colour & ~hoof & (pos[..., 2] > 0.75)              # no harness on the lower legs: warm specks there are coat
    coat = cov & ~harness & ~hoof
    # ---- coat colour ----
    idx = np.flatnonzero(cov.ravel())
    P = pos.reshape(-1, 3)[idx]; Nn = nrm.reshape(-1, 3)[idx]
    Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-6)
    F = flow_field(P, Nn)
    kc = max(density / 2.6, 150.0)
    hair = np.zeros(len(P), np.float32); low = np.zeros(len(P), np.float32)
    CH = 1_500_000
    for i in range(0, len(P), CH):
        p, f = P[i:i + CH], F[i:i + CH]
        hair[i:i + CH] = 0.6 * hair_noise(p, f, kc, kc / 9) + 0.4 * hair_noise(p + 17.3, f, kc * 2.1, kc / 7)
        low[i:i + CH] = 0.65 * vnoise(p * 3.0 + 5.1) + 0.35 * vnoise(p * 9.0 + 2.7)
    del F
    hmap = np.full(S * S, 0.5, np.float32); hmap[idx] = hair; hmap = hmap.reshape(S, S)
    lmap = np.full(S * S, 0.5, np.float32); lmap[idx] = low; lmap = lmap.reshape(S, S)
    del hair, low, P, Nn
    col = np.broadcast_to(COAT, bc.shape).copy()
    col *= (1 + 0.07 * (lmap - 0.5))[..., None]
    col *= (1 + 0.06 * (hmap - 0.5))[..., None]
    # grey horse details: slightly greyer lower legs and muzzle, pink-grey skin round the nostrils
    legs = smoothstep(0.42, 0.18, z)[..., None]
    col = col * (1 - 0.18 * legs) + 0.18 * legs * np.array([0.66, 0.65, 0.63], np.float32)
    muz = smoothstep(-1.04, -1.12, y)[..., None] * (z < 1.68)[..., None]
    col = col * (1 - 0.35 * muz) + 0.35 * muz * np.array([0.60, 0.55, 0.55], np.float32)
    # mane and tail: cooler, stranded, with a soft dark line where the mane meets the neck
    cz = np.interp(y, crest[0], crest[1], left=np.nan, right=np.nan)
    depth = cz - z
    in_mane = np.isfinite(cz) & (np.abs(x) < 0.10) & (depth < 0.055) & (depth > -0.05)
    mane_edge = np.isfinite(cz) & (np.abs(x) < 0.11) & (np.abs(depth - 0.058) < 0.008)
    tail = (y > 1.02) & (z < 1.42)
    hairy = (in_mane | tail)[..., None]
    strand = 0.5 + 1.8 * (hmap - 0.5)
    hcol = np.array([0.76, 0.775, 0.80], np.float32)[None, None] * (0.86 + 0.28 * strand)[..., None]
    col = np.where(hairy, hcol, col)
    col = np.where(mane_edge[..., None], col * 0.72, col)
    cav = (0.80 + 0.20 * ao)[..., None]
    col *= cav
    # eyes, nostrils, lip line
    eye_m = np.zeros((S, S), np.float32); eye_ring = np.zeros((S, S), np.float32)
    for c in eyes:
        d = np.linalg.norm(pos - np.array(c, np.float32), axis=-1)
        eye_m = np.maximum(eye_m, smoothstep(0.019, 0.014, d))
        eye_ring = np.maximum(eye_ring, smoothstep(0.027, 0.020, d))
    nos_m = np.zeros((S, S), np.float32)
    for c in nostrils:
        dy, dz = (y - c[1]) / 0.012, (z - c[2]) / 0.020
        dx = (x - c[0]) / 0.03
        d = np.sqrt(dx * dx + dy * dy + dz * dz)
        nos_m = np.maximum(nos_m, smoothstep(1.0, 0.55, d))
    lip = smoothstep(0.006, 0.002, np.abs(z - MOUTH_Z)) * (y < MOUTH_Y0 + 0.01) * smoothstep(1.62, 1.55, z)
    col = col * (1 - 0.65 * eye_ring[..., None]) + 0.65 * eye_ring[..., None] * np.array([0.22, 0.20, 0.20], np.float32)
    iris = np.array([0.06, 0.04, 0.03], np.float32) * (0.8 + 0.4 * lmap)[..., None]
    col = col * (1 - eye_m[..., None]) + eye_m[..., None] * iris
    col = col * (1 - 0.92 * nos_m[..., None]) + 0.92 * nos_m[..., None] * np.array([0.10, 0.075, 0.075], np.float32)
    col = col * (1 - 0.8 * lip[..., None]) + 0.8 * lip[..., None] * np.array([0.20, 0.15, 0.15], np.float32)
    out = np.where(coat[..., None], col, bc)
    # hooves: dark horn with faint vertical grain, a thin gold shoe at the ground
    grain = 0.85 + 0.3 * hmap
    horn = np.array([0.16, 0.145, 0.135], np.float32)[None, None] * grain[..., None]
    shoe = smoothstep(0.022, 0.015, z)[..., None]
    hc = horn * (1 - shoe) + shoe * np.array([0.80, 0.62, 0.30], np.float32)
    out = np.where(hoof[..., None], hc, out)
    # ---- metal / roughness ----
    # the saddle cloth is embroidered in the same orange-gold as the metal: there only bright yellow trim is metal
    saddle = (y > -0.28) & (y < 0.58) & (z > 0.82) & (z < 1.62)
    gold = harness & (hsv_h > 0.08) & (hsv_h < 0.18) & (hsv_v > 0.45) & ~plume
    gold &= ~saddle | ((hsv_v > 0.74) & (hsv_h > 0.105))
    enamel = harness & (hsv_h > 0.25) & (hsv_h < 0.62) & ~plume
    cloth = harness & ~gold & ~enamel & ~plume
    rough = np.full((S, S), 0.62, np.float32) + 0.06 * (hmap - 0.5)
    rough = np.where(hairy[..., 0] & coat, 0.5, rough)
    rough = np.where(hoof, 0.42 - 0.12 * shoe[..., 0], rough)
    rough = np.where(cloth, 0.82, rough); rough = np.where(enamel, 0.28, rough)
    rough = np.where(gold, 0.30, rough); rough = np.where(plume, 0.55, rough)
    rough = np.where(coat & (eye_m > 0.5), 0.08, rough)
    rough = np.where(coat & (nos_m > 0.5), 0.45, rough)
    metal = (gold | (hoof & (shoe[..., 0] > 0.5))).astype(np.float32)
    metal = texture.box(metal, 1); rough = texture.box(rough, 1)
    orm = np.stack([ao, rough, metal], -1)
    # ---- normal: calm the TRELLIS bumps on the coat, add the hair grain ----
    n = nm * 2 - 1
    sm = np.stack([texture.box(n[..., k], 3) for k in range(3)], -1)
    calm = coat[..., None] & ~hairy
    n = np.where(calm, 0.35 * n + 0.65 * sm, n)
    gy, gx = np.gradient(hmap)
    edge = ~(erode(cov, 2))
    gx[edge] = 0; gy[edge] = 0
    k = np.where(coat & ~(eye_m > 0.2), 0.9 if not hairy.any() else 0.9, 0.0) * np.where(hairy[..., 0], 2.0, 1.0)
    n[..., 0] -= k * gx * 3.0; n[..., 1] -= k * gy * 3.0
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    nout = n * 0.5 + 0.5
    cls = np.zeros((S, S, 3), np.float32)
    for m, c in ((coat, (0.9, 0.9, 0.9)), (hairy[..., 0] & coat, (0.5, 0.6, 0.9)), (gold, (1, 0.8, 0.1)),
                 (enamel, (0.1, 0.7, 0.5)), (cloth, (0.8, 0.3, 0.2)), (plume, (0.2, 0.9, 0.2)), (hoof, (0.2, 0.2, 0.2)),
                 (eye_m > 0.5, (1, 0, 0)), (nos_m > 0.5, (0, 0, 1))):
        cls[m] = c
    cls[~cov] = 0
    share = lambda m: round(float((m & cov).sum() / max(cov.sum(), 1)), 4)
    rep["paint"] = dict(seconds=round(time.time() - t, 1), hair_kc_per_m=round(kc, 1),
                        share=dict(coat=share(coat), mane_tail=share(hairy[..., 0] & coat), gold=share(gold),
                                   enamel=share(enamel), cloth=share(cloth), plume=share(plume), hoof=share(hoof)))
    log("paint", rep["paint"])
    return out.astype(np.float32), nout.astype(np.float32), orm.astype(np.float32), cls


def texture_body(body, high, a, rep, tex_dir, chk):
    import texture
    S = a.tex
    H = 2.4
    t = time.time()
    high.hide_set(True)
    texture.select_only([body], body)
    margin = 6.0 / 2048
    rep["uv_method"] = texture.unwrap(body, 60.0, margin, 1.0, H, False)
    rep["uv"], _, _ = texture.uv_stats(body, [S, 2048], H)
    TIMES["uv"] = round(time.time() - t, 1)
    log("uv", rep["uv"])
    high.hide_set(False)
    texture.prepare_high(high)
    mixes = [n for m in high.data.materials if m for n in m.node_tree.nodes if n.type == "MIX_SHADER"]
    baker = texture.Baker(body, high, 0.008 * H, 0.025 * H, a.threads)
    aux = texture.aux_bake(baker, body, S)
    cov = aux["pos"][..., 3] > 0.5
    pos = texture.pushpull(aux["pos"][..., :3], cov); nrm = texture.pushpull(aux["nrm"][..., :3], cov)
    del aux
    for m in mixes:
        m.inputs[0].default_value = 0.0
    def bake(kind, label, cs, size=S, samples=1):
        img = texture.new_img(f"{NAME}_{label}", size, cs)
        arr = baker.run(kind, img, samples=samples, label=label)
        bpy.data.images.remove(img)
        return arr
    bc = bake("EMIT", "base_colour", "sRGB")
    nm = bake("NORMAL", "normal", "Non-Color")
    bpy.context.scene.world.light_settings.distance = 0.10 * H
    aos = min(S, 2048)
    ao = bake("AO", "ao", "Non-Color", size=aos, samples=a.ao_samples)
    miss = {k: round(float((cov & ~(v[..., 3] > 0.5)).sum() / max(cov.sum(), 1)), 5) for k, v in (("bc", bc), ("n", nm))}
    rep["bake"] = dict(seconds=baker.times, missed=miss, size=S, ao_size=aos)
    log("bake", rep["bake"])
    bc = texture.pushpull(bc[..., :3], bc[..., 3] > 0.5)
    nm = texture.pushpull(nm[..., :3], nm[..., 3] > 0.5)
    ao = texture.pushpull(ao[..., :1], ao[..., 3] > 0.5)[..., 0]
    ao = np.clip(texture.resize_smooth(ao, S), 0, 1).astype(np.float32)
    bvh = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())
    eyes, nostrils = [], []
    for sd in (1, -1):
        e = ray_x(bvh, EYE[1], EYE[2], sd); eyes.append(tuple(e) if e else (sd * EYE[0], EYE[1], EYE[2]))
        n_ = ray_x(bvh, NOSTRIL_YZ[0], NOSTRIL_YZ[1], sd)
        nostrils.append(tuple(n_) if n_ else (sd * 0.05, *NOSTRIL_YZ))
    rep["landmarks"] = dict(eyes=[[round(v, 3) for v in e] for e in eyes], nostrils=[[round(v, 3) for v in e] for e in nostrils])
    crest = crest_profile(bvh)
    dens = rep["uv"].get(f"texel_density_px_per_m_{S}", 1000.0)
    bco, nmo, orm, cls = paint(bc, nm, ao, pos, nrm, cov, eyes, nostrils, crest, dens, rep)
    paths = {}
    for key, arr, cs in (("BC", bco, "sRGB"), ("N", nmo, "Non-Color"), ("ORM", orm, "Non-Color")):
        paths[key] = texture.save_png(arr, tex_dir / f"{NAME}_{key}.png", cs)
        paths[f"{key}_2048"] = texture.save_png(arr, tex_dir / f"{NAME}_{key}_2k.png", cs, size=2048)
    paths["mask"] = texture.save_png(cls, tex_dir / f"{NAME}_mask.png", "sRGB", size=2048)
    TMP.mkdir(parents=True, exist_ok=True)
    texture.map_sheet([bc, bco, nmo, orm, cls], ["baked", "BC", "N", "ORM", "mask"],
                      common.no_overwrite(chk / f"{NAME}_maps.jpg"), TMP)
    bpy.data.materials.remove(baker.mat)
    rep["textures"] = {k: str(v) for k, v in paths.items()}
    TIMES["texture"] = round(time.time() - t, 1)
    return paths, eyes, nostrils, crest


# ------------------------------------------------------------------------------------------------------ rig
def bone_table(crest, tail_tip):
    import horse_rig
    B = dict(horse_rig.BONES)
    B["tail.3"] = (B["tail.2"][1], tuple(tail_tip), "tail.2")
    for s, sg in (("L", 1), ("R", -1)):
        B[f"ear.{s}"] = ((sg * EAR_BASE[0], EAR_BASE[1], EAR_BASE[2]), (sg * EAR_TIP[0], EAR_TIP[1], EAR_TIP[2]), "head")
    B["plume"] = (PLUME[0], PLUME[1], "head")
    ys = [-0.80, -0.64, -0.48, -0.33, -0.19]
    zs = [float(np.interp(v, crest[0], crest[1])) - 0.035 for v in ys]
    par = ["neck.2", "neck.2", "neck.1", "neck.1"]
    for i in range(4):
        B[f"mane.{i + 1}"] = ((0, ys[i], zs[i]), (0, ys[i + 1], zs[i + 1]), par[i])
    return B


def build_rig(body, B, rep):
    arm = bpy.data.armatures.new(f"{IDENT}_rig"); rig = bpy.data.objects.new(f"{IDENT}_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for n, (h, t, p) in B.items():
        b = arm.edit_bones.new(n); b.head, b.tail = Vector(h), Vector(t)
        b.align_roll(Vector((1, 0, 0)))
        eb[n] = b
    for n, (h, t, p) in B.items():
        if p:
            eb[n].parent = eb[p]; eb[n].use_connect = (Vector(h) - eb[p].tail).length < 1e-4
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in arm.bones:
        b.use_deform = b.name != "root"
    rig.show_in_front = True
    # bone heat on the watertight LOD0
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    t = time.time()
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    rep["heat_s"] = round(time.time() - t, 1)
    return rig


def nb_mean(W, e):
    """mean of the neighbours of each vertex, any number of columns (retopo.neighbour_mean only does 3)"""
    n = len(W)
    c = np.maximum(np.bincount(e[:, 0], minlength=n) + np.bincount(e[:, 1], minlength=n), 1)
    out = np.empty_like(W)
    for k in range(W.shape[1]):
        out[:, k] = (np.bincount(e[:, 0], W[e[:, 1], k], n) + np.bincount(e[:, 1], W[e[:, 0], k], n)) / c
    return out


def weight_matrix(body, names):
    nv = len(body.data.vertices)
    W = np.zeros((nv, len(names)), np.float32)
    gi = {body.vertex_groups[n].index: j for j, n in enumerate(names) if n in body.vertex_groups}
    for v in body.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] = g.weight
    return W


def clean_weights(body, rig, B, rep):
    """smooth the heat weights along the mesh, keep each leg to its side and lower leg bones off the barrel,
    widen the shoulder / hip / neck blends, max 4 influences, normalised"""
    import retopo
    names = [b.name for b in rig.data.bones if b.use_deform]
    W = weight_matrix(body, names)
    co, _, _ = retopo.mesh_arrays(body.data)
    e = retopo.edge_array(body.data)
    unweighted0 = int((W.sum(1) < 1e-3).sum())
    side = np.array([1 if n.endswith(".L") else -1 if n.endswith(".R") else 0 for n in names])
    legs = np.array([n.startswith(("fore_", "hind_")) for n in names])
    lower = np.array([n.startswith(("fore_arm", "fore_cannon", "hind_gaskin", "hind_cannon")) for n in names])
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    wrong = ((np.sign(x)[:, None] != side[None]) & (side[None] != 0) & (np.abs(x)[:, None] > 0.04) & legs[None])
    barrel = (z > 1.0)[:, None] & lower[None]
    # joint zones get more smoothing: shoulders, hips (stifle), neck base, poll
    joint = np.zeros(len(co), np.float32)
    for c, r in (((0.17, -0.38, 1.2), 0.28), ((-0.17, -0.38, 1.2), 0.28), ((0.17, 0.55, 1.2), 0.3),
                 ((-0.17, 0.55, 1.2), 0.3), ((0, -0.5, 1.55), 0.3), ((0, -0.8, 2.05), 0.18)):
        d = np.linalg.norm(co - np.array(c), axis=1)
        joint = np.maximum(joint, np.clip(1 - d / r, 0, 1))
    lam = (0.35 + 0.5 * joint)[:, None]
    mouth_free = (co[:, 1] < -0.98) & (np.abs(co[:, 2] - MOUTH_Z) < 0.08)
    for it in range(14):
        W[wrong | barrel] = 0
        m = nb_mean(W, e)
        W = (W * (1 - lam) + m * lam).astype(np.float32) if it < 10 else np.where(joint[:, None] > 0, W * (1 - lam) + m * lam, W).astype(np.float32)
    W[wrong | barrel] = 0
    # head region: the muzzle and mouth all head (the split lips must not pull apart from the neck)
    hj = names.index("head")
    W[mouth_free] = 0; W[mouth_free, hj] = 1
    # the TRELLIS plume is open sheets that bone heat cannot solve: holder half head, feathers on the plume bone
    pl = np.array([in_plume(c) for c in co])
    pj = names.index("plume")
    W[pl] = 0
    W[pl, pj] = np.clip((co[pl, 2] - 2.08) / 0.08, 0.3, 1.0)
    W[pl, hj] = 1 - W[pl, pj]
    # limit to 4 and normalise
    order = np.argsort(-W, axis=1)
    cut = np.take_along_axis(W, order, 1); cut[:, 4:] = 0
    W2 = np.zeros_like(W); np.put_along_axis(W2, order, cut, 1)
    W2[W2 < 0.01] = 0
    s = W2.sum(1, keepdims=True)
    empty = s[:, 0] < 1e-6
    if empty.any():                                         # nearest bone for anything heat missed
        mids = np.array([(np.array(B[n][0]) + np.array(B[n][1])) / 2 for n in names])
        d = np.linalg.norm(co[empty][:, None] - mids[None], axis=2)
        W2[np.nonzero(empty)[0], d.argmin(1)] = 1; s = W2.sum(1, keepdims=True)
    W2 /= np.maximum(s, 1e-6)
    for g in list(body.vertex_groups):
        body.vertex_groups.remove(g)
    for j, n in enumerate(names):
        g = body.vertex_groups.new(name=n)
        idx = np.nonzero(W2[:, j] > 0)[0]
        for w in np.unique(np.round(W2[idx, j], 3)):
            sel = idx[np.round(W2[idx, j], 3) == w]
            g.add(sel.tolist(), float(w), "REPLACE")
    infl = (W2 > 0).sum(1)
    rep["weights"] = dict(unweighted_after_heat=unweighted0, max_influences=int(infl.max()),
                          mean_influences=round(float(infl.mean()), 2), filled_by_nearest=int(empty.sum()),
                          deform_bones=len(names))
    log("weights", rep["weights"])


# ------------------------------------------------------------------------------------------------------ shape keys
def shape_keys(body, eyes, nostrils, rep):
    import retopo
    me = body.data
    body.shape_key_add(name="Basis", from_mix=False)
    co, _, _ = retopo.mesh_arrays(me)
    nrm = retopo.vertex_normals(me)
    plume = np.array([in_plume(c) for c in co])
    keys = {}

    def add(name, new):
        k = body.shape_key_add(name=name, from_mix=False)
        k.data.foreach_set("co", new.astype(np.float32).ravel())
        keys[name] = int((np.linalg.norm(new - co, axis=1) > 1e-5).sum())
        return k

    def rot_x(P, pivot, ang, w):
        c, s = math.cos(ang), math.sin(ang)
        d = P - pivot
        r = np.stack([d[:, 0], d[:, 1] * c - d[:, 2] * s, d[:, 1] * s + d[:, 2] * c], 1)
        return P + (r + pivot - P) * w[:, None]

    # nostril flare: the rim grows out from the nostril centre and the nostril skin lifts a little
    new = co.copy()
    for c in nostrils:
        c = np.array(c)
        d = co - c
        r = np.linalg.norm(d / np.array([1.6, 1.0, 0.75]), axis=1)
        w = smoothstep(0.045, 0.012, r) * (np.sign(co[:, 0]) == np.sign(c[0]))
        tang = d - (d * nrm).sum(1, keepdims=True) * nrm
        new += w[:, None] * (0.35 * tang + 0.004 * nrm)
    add("nostril_flare", new)
    # ears back: each ear turns back about a cross axis at its base, and a little out
    new = co.copy()
    for sg in (1, -1):
        base = np.array([sg * EAR_BASE[0], EAR_BASE[1], EAR_BASE[2] - 0.01])
        ear = (np.sign(co[:, 0]) == sg) & (np.abs(co[:, 0]) > 0.035) & (co[:, 1] < -0.80) & (co[:, 1] > -1.02) & ~plume
        w = smoothstep(1.985, 2.04, co[:, 2]) * ear
        new = rot_x(new, base, math.radians(-50), w)
        new[:, 0] += sg * 0.025 * w * smoothstep(2.0, 2.12, co[:, 2])
    add("ears_back", new)
    # eye blink: the lids close onto a line just under the eye centre (both eyes, and each eye alone)
    blinks = []
    for c in eyes:
        c = np.array(c); new = co.copy()
        d = co - c
        r = np.sqrt(d[:, 1] ** 2 + d[:, 2] ** 2)
        side = (np.sign(co[:, 0]) == np.sign(c[0])) & (np.abs(d[:, 0]) < 0.04)
        w = smoothstep(0.036, 0.016, r) * side
        line = c[2] - 0.006
        new[:, 2] += w * (line - co[:, 2]) * np.where(co[:, 2] > line, 0.95, 0.6)
        new[:, 0] += np.sign(c[0]) * 0.003 * w
        blinks.append(new)
    add("eye_blink", co + (blinks[0] - co) + (blinks[1] - co))
    add("blink_L" if eyes[0][0] > 0 else "blink_R", blinks[0])
    add("blink_R" if eyes[0][0] > 0 else "blink_L", blinks[1])
    # mouth open: the lower jaw turns down about the jaw hinge; the lips are split along MOUTH_Z
    hinge = np.array([0, -0.86, 1.72])
    # the split lip vertices sit exactly on MOUTH_Z in pairs: a vertex belongs to the lower lip when the faces
    # around it lie below the plane
    _, tot, loops = retopo.mesh_arrays(me)
    fc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", fc); fcz = fc.reshape(-1, 3)[:, 2]
    lz = np.repeat(fcz, tot)
    vz = np.bincount(loops, lz, len(co)) / np.maximum(np.bincount(loops, minlength=len(co)), 1)
    below = np.where(np.abs(co[:, 2] - MOUTH_Z) < 2e-4, vz < MOUTH_Z, co[:, 2] < MOUTH_Z)
    lower = below & (co[:, 1] < -0.86)
    w = smoothstep(-0.90, MOUTH_Y0 - 0.01, co[:, 1]) * lower
    jaw = rot_x(co, hinge, math.radians(11), w)
    add("mouth_open", jaw)
    add("jawOpen", jaw)
    for k in me.shape_keys.key_blocks:
        k.value = 0.0
    body.active_shape_key_index = 0; body.show_only_shape_key = False
    rep["shape_keys"] = keys
    log("shape keys", keys)


def mouth_bag(body):
    """a dark inner mouth inside the muzzle, seen when the lips part (second material on HORSE_body)"""
    me = body.data
    bm = bmesh.new(); bm.from_mesh(me)
    n0 = len(bm.verts)
    res = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    hd = Matrix.Translation((0, -1.085, MOUTH_Z - 0.004)) @ Matrix.Diagonal((0.028, 0.075, 0.02, 1))
    bmesh.ops.transform(bm, matrix=hd, verts=res["verts"])
    mat = bpy.data.materials.new(f"{IDENT}_mouth")
    b = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
    if b is None:
        mat.use_nodes = True; b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.09, 0.025, 0.025, 1); b.inputs["Roughness"].default_value = 0.6
    me.materials.append(mat)
    faces = {f for v in res["verts"] for f in v.link_faces}
    for f in faces:
        f.material_index = len(me.materials) - 1; f.smooth = True
    bm.to_mesh(me); bm.free(); me.update()
    hg = body.vertex_groups["head"]
    hg.add(list(range(n0, len(me.vertices))), 1.0, "REPLACE")


# ------------------------------------------------------------------------------------------------------ gaits
SEC = dict(stand=0.25, walk=0.45, trot=0.7, canter=0.9, gallop=1.0)
ORDER = ("stand", "walk", "trot", "canter", "gallop")


def pose_full(rig, gait, t, speed=1.0):
    """horse_gaits.pose, then simple secondary motion: tail, mane, ears and plume swing with a lag"""
    hg = gaits()
    hg.pose(rig, gait, t, 0.0, speed)
    g = hg.GAITS[gait]
    period = g["period"] if g else 2.0
    p = (t / period * speed) % 1.0
    a = SEC[gait]
    w = lambda lag: math.sin(2 * math.pi * p - lag)
    pb = rig.pose.bones
    r = math.radians
    for s, sg in (("L", 1), ("R", -1)):
        pb[f"ear.{s}"].rotation_euler.x = r(6 * a * w(0.9) - (4 if gait == "gallop" else 0))
        pb[f"ear.{s}"].rotation_euler.z = r(sg * 4 * a * w(1.5))
    for i in range(1, 5):
        pb[f"mane.{i}"].rotation_euler.x = r(3 * a * w(0.6 + 0.45 * i))
        pb[f"mane.{i}"].rotation_euler.z = r(2.5 * a * w(1.1 + 0.45 * i))
    pb["tail.2"].rotation_euler.z = r(5 * a * w(1.6))
    pb["tail.3"].rotation_euler.x = pb["tail.3"].rotation_euler.x + r(14 * a * w(2.2) + (10 if gait in ("canter", "gallop") else 0))
    pb["tail.3"].rotation_euler.z = r(7 * a * w(2.4))
    pb["plume"].rotation_euler.x = r(9 * a * w(1.7))
    pb["plume"].rotation_euler.z = r(4 * a * w(2.3))
    if gait == "stand":                                          # a slow idle: breathing in the chest, ear flicks
        pb["chest"].rotation_euler.x = r(0.6 * w(0))
        pb["ear.L"].rotation_euler.x = r(-8 * max(0.0, math.sin(2 * math.pi * p * 2 - 1) ** 9))


def bake_gaits(rig, rep, fps=24):
    hg = gaits()
    rig.animation_data_create()
    acts = {}
    for gait in ORDER:
        g = hg.GAITS[gait]
        period = g["period"] if g else 2.0
        n = max(8, round(period * fps))
        speed = period * fps / n                               # exactly one cycle in n frames, loops cleanly
        act = bpy.data.actions.new(f"gait_{gait}")
        act.use_fake_user = True
        rig.animation_data.action = act
        for f in range(1, n + 2):
            pose_full(rig, gait, (f - 1) / fps, speed)
            for b in rig.pose.bones:
                b.keyframe_insert("rotation_euler", frame=f)
            rig.keyframe_insert("location", index=2, frame=f)
        tr = rig.animation_data.nla_tracks.new(); tr.name = act.name
        tr.strips.new(act.name, 1, act); tr.mute = True
        rig.animation_data.action = None
        acts[act.name] = dict(frames=[1, n + 1], period_s=round(n / fps, 3), loop=True)
    for b in rig.pose.bones:
        b.rotation_euler = (0, 0, 0)
    rig.location.z = rig.get("base_z", 0.0)
    rep["actions"] = acts
    log("actions", acts)


# ------------------------------------------------------------------------------------------------------ LODs
def make_lods(body, rep):
    lods = []
    for i, ratio in ((1, 0.3), (2, 0.1)):
        o = body.copy(); o.data = body.data.copy(); o.name = o.data.name = f"{IDENT}_body_LOD{i}"
        bpy.context.scene.collection.objects.link(o)
        for m in list(o.modifiers):
            if m.type != "ARMATURE":
                o.modifiers.remove(m)
        d = o.modifiers.new("dec", "DECIMATE"); d.ratio = ratio; d.use_collapse_triangulate = False
        d.use_symmetry = False
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.modifier_move_to_index(modifier="dec", index=0)
        bpy.ops.object.modifier_apply(modifier="dec")
        bm = bmesh.new(); bm.from_mesh(o.data)
        tris = [f for f in bm.faces if len(f.verts) == 3]
        bmesh.ops.join_triangles(bm, faces=tris, angle_face_threshold=math.radians(40), angle_shape_threshold=math.radians(40),
                                 cmp_uvs=True, cmp_materials=True)
        bm.to_mesh(o.data); bm.free()
        o.hide_render = True; o.hide_set(True)
        lods.append(o)
        rep[f"lod{i}"] = common.stats(o)
    return lods


# ------------------------------------------------------------------------------------------------------ build
def cmd_build(a):
    import texture
    rep = dict(stage="production_refine", name=NAME, input_glb=str(GLB), input_rig=str(RIG_BLEND), args=vars(a))
    out = common.out_dir(NAME); chk = common.out_dir(NAME, "checks"); tex_dir = common.out_dir(NAME, "textures")
    TMP.mkdir(parents=True, exist_ok=True)
    high = import_high(rep)
    body, bvh = make_lod0(high, a, rep)
    paths, eyes, nostrils, crest = texture_body(body, high, a, rep, tex_dir, chk)
    mat, nodes = texture.build_material(IDENT, paths)
    body.data.materials.clear(); body.data.materials.append(mat)
    # tail tip: the lowest point of the tail
    co = np.array([v.co[:] for v in body.data.vertices])
    tl = co[(co[:, 1] > 0.98) & (np.abs(co[:, 0]) < 0.12) & (co[:, 2] < 1.0)]
    tip = tl[tl[:, 2].argmin()] if len(tl) else np.array([0, 1.08, 0.40])
    tip = (0.0, float(tip[1]), float(tip[2]) + 0.03)
    B = bone_table(crest, tip)
    t = time.time()
    rig = build_rig(body, B, rep)
    clean_weights(body, rig, B, rep)
    TIMES["rig"] = round(time.time() - t, 1)
    attach_plume(body, high, a.plume_faces, tex_dir, rep)
    lods = make_lods(body, rep)
    mouth_bag(body)
    shape_keys(body, eyes, nostrils, rep)
    for o in [body] + lods:
        o.parent = rig
        mod = next((m for m in o.modifiers if m.type == "ARMATURE"), None) or o.modifiers.new("rig", "ARMATURE")
        mod.object = rig
    bake_gaits(rig, rep)
    rep["body"] = common.stats(body)
    import retopo
    rep["body_topology"] = retopo.topology(body)
    rep["bones"] = dict(count=len(rig.data.bones), deform=sum(b.use_deform for b in rig.data.bones),
                        names=[b.name for b in rig.data.bones])
    # drop the bake source, save
    hm = high.data; bpy.data.objects.remove(high); bpy.data.meshes.remove(hm)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)
    blend = common.no_overwrite(out / f"{NAME}_prod.blend")
    for img in bpy.data.images:
        if img.filepath and not img.packed_file:
            img.filepath = bpy.path.relpath(bpy.path.abspath(img.filepath), start=str(blend.parent))
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, relative_remap=False)
    log("saved", blend); rep["blend"] = str(blend)
    # glb with the 2K set
    for key, n in nodes.items():
        n.image = bpy.data.images.load(str(paths[f"{key}_2048"]), check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if key == "BC" else "Non-Color"
    glb = common.no_overwrite(out / f"{NAME}_prod.glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in (rig, body):
        o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_animations=True,
                              export_animation_mode="ACTIONS", export_apply=False, export_yup=True,
                              export_morph=True, export_skins=True)
    rep["glb"] = str(glb); rep["glb_mb"] = round(glb.stat().st_size / 1e6, 1)
    rep["times_s"] = TIMES; rep["warnings"] = WARN; rep["seconds_total"] = round(time.time() - T0, 1)
    common.report(common.no_overwrite(out / f"{NAME}_prod.json"), rep)
    log("done", blend, glb)

# ------------------------------------------------------------------------------------------------------ after
def open_prod(path):
    common.load(path)
    rig = bpy.data.objects[f"{IDENT}_rig"]; body = bpy.data.objects[f"{IDENT}_body"]
    for o in bpy.data.objects:
        if o.name.startswith(f"{IDENT}_body_LOD"):
            o.hide_render = True
    if rig.animation_data:
        rig.animation_data.action = None
        for tr in rig.animation_data.nla_tracks:
            tr.mute = True
    return rig, body


def play(rig, action, frame):
    rig.animation_data.action = bpy.data.actions[action]
    if hasattr(rig.animation_data, "action_slot") and rig.animation_data.action_slot is None:
        slots = bpy.data.actions[action].slots
        if len(slots):
            rig.animation_data.action_slot = slots[0]
    bpy.context.scene.frame_set(frame)


def cmd_after(a):
    rig, body = open_prod(a.blend)
    chk = common.out_dir(NAME, "checks")
    shots = views_and_trot(rig, [body], str(TMP / "after"), a.size, a.samples)
    after = common.contact_sheet(shots, common.no_overwrite(chk / f"{NAME}_after.jpg"), cols=len(shots))
    before = [str(TMP / f"before_{v:03d}.png") for v in VIEWS] + [str(TMP / "before_trot_090.png")]
    if all(pathlib.Path(p).exists() for p in before):
        common.contact_sheet(before + shots, common.no_overwrite(chk / f"{NAME}_before_after.jpg"), cols=len(shots))
    else:
        warn("before renders missing in /tmp/prod/horse: run `before` first for the before/after sheet")
    close = closeups([body], str(TMP / "after_close"), a.size, a.samples)
    common.contact_sheet(close, common.no_overwrite(chk / f"{NAME}_closeup.jpg"), cols=len(close))
    bclose = [str(TMP / f"before_close_{t}_{ang:03d}.png") for t, _, ang, _ in CLOSE]
    if all(pathlib.Path(p).exists() for p in bclose):
        common.contact_sheet(bclose + close, common.no_overwrite(chk / f"{NAME}_closeup_before_after.jpg"), cols=len(close))
    # face shape keys, head side view
    kb = body.data.shape_keys.key_blocks
    fl = floor()
    head = CLOSE[0][1]
    face = []
    for k in ("Basis", "nostril_flare", "ears_back", "eye_blink", "mouth_open"):
        for b in kb:
            b.value = 0.0
        if k != "Basis":
            kb[k].value = 1.0
        face += shoot([body, fl], str(TMP / f"after_key_{k}"), (70,), 360, a.samples, focus=head)
    for b in kb:
        b.value = 0.0
    common.contact_sheet(face, common.no_overwrite(chk / f"{NAME}_face_keys.jpg"), cols=len(face))
    # gallop joints: four frames of the gallop action, side and three-quarter
    act = bpy.data.actions["gait_gallop"]
    f1 = int(act.frame_range[1])
    frames = [1 + round(i * (f1 - 1) / 4) for i in range(4)]
    joints = []
    for ang in (90, 35):
        for f in frames:
            play(rig, "gait_gallop", f)
            joints += shoot([body, fl], str(TMP / f"after_gallop_{ang}_{f:02d}"), (ang,), 360, a.samples)
    common.contact_sheet(joints, common.no_overwrite(chk / f"{NAME}_gallop_joints.jpg"), cols=4)
    log("after sheets done")


def cmd_video(a):
    rig, body = open_prod(a.blend)
    chk = common.out_dir(NAME, "checks")
    fd = TMP / "video"; shutil.rmtree(fd, ignore_errors=True); fd.mkdir(parents=True)
    fl = floor(); fl.scale = (4, 4, 1)
    clear_studio()
    sc = common.studio_scene(size=480, samples=a.samples)
    threads(sc)
    sc.render.resolution_x, sc.render.resolution_y = 480, 320
    cam_d = bpy.data.cameras.new("vcam"); cam_d.lens = 38
    cam = bpy.data.objects.new("vcam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (4.5, -1.7, 1.45)
    cam.rotation_euler = (Vector((0, 0.0, 1.22)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    act = bpy.data.actions[a.action]
    n = int(act.frame_range[1]) - 1                               # last key repeats the first
    for f in range(1, n + 1):
        play(rig, a.action, f)
        sc.render.filepath = str(fd / f"f_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    mp4 = common.no_overwrite(chk / f"{NAME}_{a.action.replace('gait_', '')}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", str(a.loops - 1), "-framerate", "24",
           "-i", str(fd / "f_%03d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)]
    subprocess.run(cmd, check=True)
    log("video", mp4, f"{n} frames x {a.loops}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("before"); b.add_argument("--size", type=int, default=450); b.add_argument("--samples", type=int, default=16)
    b = sub.add_parser("build")
    b.add_argument("--faces", type=int, default=34000, help="LOD0 quads before the head is densified")
    b.add_argument("--tex", type=int, default=4096)
    b.add_argument("--plume-faces", type=int, default=7000)
    b.add_argument("--reuse-clean", action="store_true", help="development: cache the cleaned high mesh in /tmp/prod/horse")
    b.add_argument("--threads", type=int, default=THREADS)
    b.add_argument("--ao-samples", type=int, default=16)
    b.add_argument("--min-island", type=float, default=0.006)
    b.add_argument("--smooth", type=int, default=4)
    b.add_argument("--retopo", choices=("voxel", "quadriflow"), default="voxel",
                   help="quad method: voxel (retopo.voxel_for_faces; default, robust on this many-handled mesh) or quadriflow")
    b.add_argument("--qf-input", type=float, default=2.3, help="voxel base faces for QuadriFlow, x --faces")
    b.add_argument("--qf-timeout", type=int, default=900)
    b = sub.add_parser("after"); b.add_argument("blend")
    b.add_argument("--size", type=int, default=450); b.add_argument("--samples", type=int, default=16)
    b = sub.add_parser("video"); b.add_argument("blend"); b.add_argument("--action", default="gait_gallop")
    b.add_argument("--samples", type=int, default=12); b.add_argument("--loops", type=int, default=4)
    a = ap.parse_args(common.argv())
    {"before": cmd_before, "build": cmd_build, "after": cmd_after, "video": cmd_video}[a.cmd](a)


if __name__ == "__main__":
    main()
