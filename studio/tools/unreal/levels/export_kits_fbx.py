"""Blender 5.3 step: turn every world kit, the India pack and the game props into Unreal-ready FBX.

    blender -b --factory-startup -P export_kits_fbx.py -- <repo_root> <out_root> [world ...]

Worlds: exile_camps hill_kingdoms mathura panchala vishvarupa hastinapur india_pack game_props (default: all).

For each world it writes <out_root>/<world>/kit/SM_<World>_<piece>.fbx, <out_root>/<world>/kit/manifest.json
(name, fbx, layout piece, size, tris, material slots with their colours) and <out_root>/<world>/layout.json.
  * exile_camps, hill_kingdoms, mathura, panchala, vishvarupa: the world's own build script is run with
    --no-render into a scratch folder (it writes the layout there; the repo is not touched), then each kit
    mesh that the layout uses is exported.
  * hastinapur: the committed kit/SM_HST_*.glb are converted (the committed layout.json is used).
  * india_pack: the 282 committed GLBs in studio/assets/india_pack/*/glb are converted, grouped by category.
  * game_props: the committed FBX in world/kurukshetra/game_props are listed as they are (no conversion).

FBX settings follow world/ASSEMBLY_METHOD.md step 4: selection only, mesh only, apply_unit_scale,
FBX_SCALE_UNITS, forward -Y, up Z, face smoothing. Metres, Z up, base at Z=0.
"""
import json
import os
import runpy
import shutil
import sys
import tempfile

import bpy

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
REPO, OUT = os.path.abspath(ARGV[0]), os.path.abspath(ARGV[1])
BUILT_WORLDS = ["exile_camps", "hill_kingdoms", "mathura", "panchala", "vishvarupa"]
ALL = BUILT_WORLDS + ["hastinapur", "india_pack", "game_props"]
WANT = ARGV[2:] or ALL
TITLE = {"exile_camps": "Exile", "hill_kingdoms": "Hill", "mathura": "Mathura", "panchala": "Panchala",
         "vishvarupa": "Vish", "hastinapur": "HST", "india_pack": "IPK", "game_props": "KRK"}


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def mat_info(mat):
    """Flat colour, metallic and roughness from a material's Principled BSDF (sRGB-ish base colour as stored)."""
    info = {"rgb": [0.7, 0.7, 0.7], "metallic": 0.0, "roughness": 0.8}
    if mat is None:
        return info
    info["rgb"] = [round(c, 4) for c in list(mat.diffuse_color)[:3]]
    if mat.use_nodes and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bc = n.inputs["Base Color"]
                if not bc.is_linked:
                    info["rgb"] = [round(c, 4) for c in list(bc.default_value)[:3]]
                info["metallic"] = round(float(n.inputs["Metallic"].default_value), 3)
                info["roughness"] = round(float(n.inputs["Roughness"].default_value), 3)
                break
    return info


def export_object(ob, path):
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Y", axis_up="Z",
                             mesh_smooth_type="FACE")


def mesh_row(name, fbx, me, piece, category):
    xs = [v.co.x for v in me.vertices] or [0]
    ys = [v.co.y for v in me.vertices] or [0]
    zs = [v.co.z for v in me.vertices] or [0]
    used = sorted({me.materials[p.material_index].name for p in me.polygons
                   if p.material_index < len(me.materials) and me.materials[p.material_index]})
    return {"name": name, "fbx": fbx, "piece": piece, "category": category,
            "tris": sum(len(p.vertices) - 2 for p in me.polygons),
            "size_m": [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)],
            "materials": used}


def find_mesh(piece):
    for cand in (piece, "SM_" + piece):
        me = bpy.data.meshes.get(cand)
        if me is not None and len(me.vertices):
            return me
    return None


def export_built_world(world):
    src = os.path.join(REPO, "world", "unbuilt_worlds", world)
    script = os.path.join(src, f"build_{world}.py")
    scratch = tempfile.mkdtemp(prefix=f"lvl_{world}_")
    old_argv, old_path = sys.argv, list(sys.path)
    sys.argv = [script, scratch, "--no-render"]
    sys.path.insert(0, src)
    sys.path.insert(0, os.path.join(REPO, "world", "cities"))
    try:
        runpy.run_path(script, run_name="__main__")
    finally:
        sys.argv, sys.path = old_argv, old_path
    lay_path = os.path.join(scratch, "layout.json")
    if not os.path.exists(lay_path):
        lay_path = os.path.join(src, "layout.json")
    layout = json.load(open(lay_path, encoding="utf8"))
    pieces = sorted({p["piece"] for p in (layout.get("placements") or layout.get("instances"))})
    kit_dir = os.path.join(OUT, world, "kit")
    os.makedirs(kit_dir, exist_ok=True)
    rows, missing, mats = [], [], {}
    for piece in pieces:
        me = find_mesh(piece)
        if me is None:
            missing.append(piece)
            continue
        bare = piece[3:] if piece.startswith("SM_") else piece
        name = f"SM_{TITLE[world]}_{bare}" if not bare.startswith(TITLE[world] + "_") else f"SM_{bare}"
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        export_object(ob, os.path.join(kit_dir, name + ".fbx"))
        bpy.data.objects.remove(ob)
        rows.append(mesh_row(name, name + ".fbx", me, piece, "world"))
        for m in me.materials:
            if m is not None and m.name not in mats:
                mats[m.name] = mat_info(m)
    write_json(os.path.join(kit_dir, "manifest.json"), {"world": world, "assets": rows, "materials": mats,
                                                        "missing": missing})
    shutil.copy(lay_path, os.path.join(OUT, world, "layout.json"))
    idx = os.path.join(src, "world_index.json")
    if os.path.exists(idx):
        shutil.copy(idx, os.path.join(OUT, world, "world_index.json"))
    shutil.rmtree(scratch, ignore_errors=True)
    print(f"EXPORTED {world}: {len(rows)} meshes, {len(missing)} missing {missing[:8]}", flush=True)


def convert_glbs(world, items, kit_dir):
    """items: (glb_path, name, piece, category). Imports each GLB, joins it into one mesh, exports FBX."""
    os.makedirs(kit_dir, exist_ok=True)
    rows, mats, failed = [], {}, []
    for glb, name, piece, category in items:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:
            bpy.ops.import_scene.gltf(filepath=glb)
        except Exception as exc:  # one bad file must not stop the batch
            failed.append([name, str(exc)[:120]])
            continue
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        if not meshes:
            failed.append([name, "no mesh"])
            continue
        for o in bpy.context.scene.objects:
            o.select_set(o in meshes)
        bpy.context.view_layer.objects.active = meshes[0]
        if len(meshes) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        mw = ob.matrix_world.copy()
        ob.parent = None
        ob.matrix_world = mw
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        ob.name = name
        ob.data.name = name
        export_object(ob, os.path.join(kit_dir, name + ".fbx"))
        rows.append(mesh_row(name, name + ".fbx", ob.data, piece, category))
        for m in ob.data.materials:
            if m is not None and m.name not in mats:
                mats[m.name] = mat_info(m)
    write_json(os.path.join(kit_dir, "manifest.json"), {"world": world, "assets": rows, "materials": mats,
                                                        "failed": failed})
    print(f"EXPORTED {world}: {len(rows)} meshes, {len(failed)} failed", flush=True)


def export_hastinapur():
    """Rebuilds the kit with build_hastinapur.py --export-kit (the committed kit/ lacks fg_pier); falls back to it."""
    src = os.path.join(REPO, "world", "unbuilt_worlds", "hastinapur")
    kit_src = os.path.join(src, "kit")
    scratch = tempfile.mkdtemp(prefix="lvl_hastinapur_")
    old_argv, old_path = sys.argv, list(sys.path)
    sys.argv = [os.path.join(src, "build_hastinapur.py"), scratch, "--no-render", "--export-kit",
                os.path.join(scratch, "kit"), "--blend", os.path.join(scratch, "hastinapur.blend")]
    sys.path.insert(0, src)
    sys.path.insert(0, os.path.join(REPO, "world", "cities"))
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
        if os.path.exists(os.path.join(scratch, "kit", "kit_manifest.json")):
            kit_src = os.path.join(scratch, "kit")
    except Exception as exc:  # fall back to the committed GLBs
        print("hastinapur rebuild failed, using committed kit:", exc, flush=True)
    finally:
        sys.argv, sys.path = old_argv, old_path
    man = json.load(open(os.path.join(kit_src, "kit_manifest.json"), encoding="utf8"))
    items = [(os.path.join(kit_src, r["glb"]), f"SM_HST_{r['piece']}", r["piece"], r.get("group", "city"))
             for r in man]
    convert_glbs("hastinapur", items, os.path.join(OUT, "hastinapur", "kit"))
    shutil.copy(os.path.join(src, "layout.json"), os.path.join(OUT, "hastinapur", "layout.json"))
    shutil.copy(os.path.join(src, "world_index.json"), os.path.join(OUT, "hastinapur", "world_index.json"))


def export_india_pack():
    root = os.path.join(REPO, "studio", "assets", "india_pack")
    items = []
    for cat in sorted(os.listdir(root)):
        idx = os.path.join(root, cat, "kit_index.json")
        if not os.path.exists(idx):
            continue
        for r in json.load(open(idx, encoding="utf8")):
            items.append((os.path.join(root, cat, r["glb"]), "SM_" + r["name"], r["name"], cat))
    convert_glbs("india_pack", items, os.path.join(OUT, "india_pack", "kit"))


def export_game_props():
    root = os.path.join(REPO, "world", "kurukshetra", "game_props")
    kit_dir = os.path.join(OUT, "game_props", "kit")
    os.makedirs(kit_dir, exist_ok=True)
    rows = []
    for d in sorted(os.listdir(root)):
        fbx = os.path.join(root, d, f"SM_{d}.fbx")
        if os.path.exists(fbx):
            shutil.copy(fbx, os.path.join(kit_dir, f"SM_{d}.fbx"))
            for tex in os.listdir(os.path.join(root, d)):
                if tex.startswith("T_") and tex.endswith(".png"):
                    shutil.copy(os.path.join(root, d, tex), os.path.join(kit_dir, tex))
            rows.append({"name": f"SM_{d}", "fbx": f"SM_{d}.fbx", "piece": d, "category": "game_props",
                         "textures": {k: f"T_{d}_{k}.png" for k in ("BC", "N", "ORM")}})
    write_json(os.path.join(kit_dir, "manifest.json"), {"world": "game_props", "assets": rows, "materials": {}})
    print(f"EXPORTED game_props: {len(rows)} meshes", flush=True)


for w in WANT:
    if w in BUILT_WORLDS:
        export_built_world(w)
    elif w == "hastinapur":
        export_hastinapur()
    elif w == "india_pack":
        export_india_pack()
    elif w == "game_props":
        export_game_props()
    else:
        print("UNKNOWN world", w)
print("EXPORT_DONE", OUT, flush=True)
