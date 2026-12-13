"""Unreal 5.8 step: import the exported kits and build one level per world (run inside the editor's Python).

    py "<repo>/studio/tools/unreal/levels/ue_build_levels.py" "<out_root>" [world ...] [--reimport] [--no-gallery]

<out_root> is the folder export_kits_fbx.py wrote (default ~/MahabharatBuild/levels).
Worlds: exile_camps hill_kingdoms mathura panchala vishvarupa hastinapur (default: every one found).

For each world:
  1. imports <out_root>/<world>/kit/*.fbx (manifest.json) to /Game/Mahabharata/<Title>/Kit as SM_<...>,
     combined into one mesh, Nanite on (except water), simple collision on small pieces and
     complex-as-simple on terrain, water and anything over 200 m;
  2. builds flat master materials M_<slot> in /Game/Mahabharata/<Title>/Materials from the colours in the
     manifest and maps each material slot to them by name;
  3. creates /Game/Mahabharata/<Title>/L_<Title> and places every layout.json instance as one
     InstancedStaticMeshComponent per piece (cheap on an 8 GB PC);
  4. adds sun, sky atmosphere, sky light, height fog and the world's cameras from world_index.json;
  5. adds the India pack and game props listed for that world in level_dressing.json.
Then it builds /Game/Mahabharata/Kit/L_KitGallery with every India pack asset and game prop in rows.

Blender (metres, Z up, right-handed) to Unreal (cm, left-handed): x*100, -y*100, z*100; yaw -> -yaw,
rx -> roll, ry -> -pitch. Same rule as world/cities/ue_assemble_cities.py.
Re-running replaces only actors whose label starts with MBL_. --reimport imports the FBX again.
"""
import json
import math
import os
import sys

import unreal

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
REIMPORT = "--reimport" in sys.argv
GALLERY = "--no-gallery" not in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = ARGS[0] if ARGS else os.path.join(os.path.expanduser("~"), "MahabharatBuild", "levels")
WORLD_ORDER = ["hastinapur", "mathura", "panchala", "hill_kingdoms", "exile_camps", "vishvarupa"]
WORLDS = ARGS[1:] or [w for w in WORLD_ORDER if os.path.exists(os.path.join(OUT, w, "kit", "manifest.json"))]
TITLE = {"hastinapur": "Hastinapur", "mathura": "Mathura", "panchala": "Panchala", "hill_kingdoms": "HillKingdoms",
         "exile_camps": "ExileCamps", "vishvarupa": "Vishvarupa"}
ROOT = "/Game/Mahabharata"
PREFIX = "MBL_"
BIG_M = 200.0

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
REPORT = []


def log(msg):
    unreal.log(f"[MBL] {msg}")


def load_json(path):
    with open(path, encoding="utf8") as f:
        return json.load(f)


# ------------------------------------------------------------ materials
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def flat_material(path, spec):
    """Constant base colour / metallic / roughness master. Kept if it already exists (edit it freely)."""
    if eal.does_asset_exist(path) and not REIMPORT:
        return eal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    mat = eal.load_asset(path) if eal.does_asset_exist(path) else \
        asset_tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    r, g, b = [srgb_to_linear(c) for c in spec.get("rgb", [0.7, 0.7, 0.7])]
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(r, g, b, 1))
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for value, prop, y in ((min(spec.get("metallic", 0.0), 0.7), unreal.MaterialProperty.MP_METALLIC, 200),
                           (max(spec.get("roughness", 0.8), 0.05), unreal.MaterialProperty.MP_ROUGHNESS, 300)):
        k = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", value)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def slot_key(slot_name, known):
    """Unreal may add suffixes (MAT_Gold_001, MAT_Gold.001); match the longest known material name."""
    s = str(slot_name)
    for k in sorted(known, key=len, reverse=True):
        if s == k or s.startswith(k + "_") or s.startswith(k + ".") or s.startswith(k):
            return k
    return None


# ------------------------------------------------------------ import
def import_fbx(path, dest, name, collision):
    t = unreal.AssetImportTask()
    t.filename = path
    t.destination_path = dest
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = True
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_as_skeletal = False
    opts.import_materials = False
    opts.import_textures = False
    opts.import_animations = False
    opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    smd = opts.static_mesh_import_data
    smd.combine_meshes = True
    smd.generate_lightmap_u_vs = False
    smd.auto_generate_collision = collision
    smd.import_uniform_scale = 1.0
    t.options = opts
    asset_tools.import_asset_tasks([t])
    return eal.load_asset(f"{dest}/{name}")


def finish_mesh(sm, row, mats):
    big = max(row.get("size_m", [0, 0, 0])) > BIG_M
    water = any("water" in m.lower() for m in row.get("materials", []))
    ns = sm.get_editor_property("nanite_settings")
    ns.enabled = not water
    sm.set_editor_property("nanite_settings", ns)
    if big or water:
        body = sm.get_editor_property("body_setup")
        if body is not None:
            body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    for i, slot in enumerate(sm.static_materials):
        key = slot_key(slot.material_slot_name, mats)
        if key is not None:
            sm.set_material(i, mats[key])
    eal.save_loaded_asset(sm)


def import_kit(src, dest, mat_dir):
    man = load_json(os.path.join(src, "manifest.json"))
    mats = {k: flat_material(f"{mat_dir}/M_{k.replace('.', '_')}", v) for k, v in man.get("materials", {}).items()}
    kit, failed = {}, []
    rows = man["assets"]
    with unreal.ScopedSlowTask(len(rows), f"Importing {dest}") as task:
        task.make_dialog(True)
        for row in rows:
            task.enter_progress_frame(1, row["name"])
            path = f"{dest}/{row['name']}"
            try:
                if eal.does_asset_exist(path) and not REIMPORT:
                    sm = eal.load_asset(path)
                else:
                    big = max(row.get("size_m", [0, 0, 0])) > BIG_M
                    sm = import_fbx(os.path.join(src, row["fbx"]), dest, row["name"], collision=not big)
                    if sm is None:
                        raise RuntimeError("import returned nothing")
                    finish_mesh(sm, row, mats)
                kit[row["piece"]] = sm
                kit[row["name"]] = sm
            except Exception as exc:  # one bad piece must not stop the build
                failed.append([row["name"], str(exc)[:160]])
    if failed:
        unreal.log_warning(f"[MBL] {len(failed)} imports failed in {dest}: {failed[:5]}")
    return kit, failed, man


def game_prop_materials(src, man, dest):
    """Textured materials for the game props (BC/N/ORM), on the master made by ue_import_krk_game_props.py if present."""
    for row in man["assets"]:
        sm = eal.load_asset(f"{dest}/{row['name']}")
        tex = row.get("textures")
        if sm is None or not tex:
            continue
        mi_path = f"{dest}/MI_{row['piece']}"
        if eal.does_asset_exist(mi_path) and not REIMPORT:
            continue
        loaded = {}
        for k, f in tex.items():
            p = os.path.join(src, f)
            if not os.path.exists(p):
                continue
            t = unreal.AssetImportTask()
            t.filename, t.destination_path, t.automated, t.replace_existing, t.save = p, dest, True, True, True
            asset_tools.import_asset_tasks([t])
            a = eal.load_asset(f"{dest}/{os.path.splitext(f)[0]}")
            if a is not None and k in ("N", "ORM"):
                a.set_editor_property("srgb", False)
                if k == "N":
                    a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                eal.save_loaded_asset(a)
            loaded[k] = a
        mat = textured_master(f"{dest}/M_MBL_PropMaster")
        mi = eal.load_asset(mi_path) if eal.does_asset_exist(mi_path) else asset_tools.create_asset(
            f"MI_{row['piece']}", dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, mat)
        for k, param in (("BC", "BaseColor"), ("N", "Normal"), ("ORM", "ORM")):
            if loaded.get(k) is not None:
                mel.set_material_instance_texture_parameter_value(mi, param, loaded[k])
        eal.save_loaded_asset(mi)
        sm.set_material(0, mi)
        eal.save_loaded_asset(sm)


def textured_master(path):
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    folder, name = path.rsplit("/", 1)
    mat = asset_tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    bc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 0)
    bc.set_editor_property("parameter_name", "BaseColor")
    mel.connect_material_property(bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    nm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 300)
    nm.set_editor_property("parameter_name", "Normal")
    nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    orm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -600, 600)
    orm.set_editor_property("parameter_name", "ORM")
    orm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    mel.connect_material_property(orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(orm, "B", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


# ------------------------------------------------------------ placement
def ue_loc(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def ue_transform(p):
    s = float(p.get("s", 1.0))
    sz = float(p.get("sz", s))
    rot = unreal.Rotator(roll=float(p.get("rx", 0.0)), pitch=-float(p.get("ry", 0.0)), yaw=-float(p.get("yaw", 0.0)))
    return unreal.Transform(ue_loc(p["x"], p["y"], p["z"]), rot, unreal.Vector(s, s, sz))


def spawn_instanced(label, folder, mesh, transforms):
    actor = actor_sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = sds.k2_gather_subobject_data_for_instance(actor)[0]
    params = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                          blueprint_context=None)
    handle, fail = sds.add_new_subobject(params)
    if not fail.is_empty():
        raise RuntimeError(f"could not add ISM component for {label}: {fail}")
    bfl = unreal.SubobjectDataBlueprintFunctionLibrary
    data = bfl.get_data(handle)
    comp = bfl.get_associated_object(data) if hasattr(bfl, "get_associated_object") else bfl.get_object(data)
    comp.set_static_mesh(mesh)
    comp.add_instances(transforms, False)
    return actor


def spawn_single(label, folder, mesh, p):
    tr = ue_transform(p)
    a = actor_sub.spawn_actor_from_object(mesh, tr.translation, tr.rotation.rotator())
    a.set_actor_scale3d(tr.scale3d)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def open_level(path):
    if eal.does_asset_exist(path):
        level_sub.load_level(path)
    else:
        level_sub.new_level(path)
    n = 0
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            actor_sub.destroy_actor(a)
            n += 1
    log(f"{path}: removed {n} old {PREFIX} actors")


def environment(title, idx):
    folder = f"{title}/Env"
    sun = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 50000),
                                           unreal.Rotator(roll=0, pitch=-35, yaw=-60))
    sun.set_actor_label(f"{PREFIX}{title}_Sun")
    sun.set_folder_path(folder)
    lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_editor_property("intensity", 8.0)
    lc.set_light_color(unreal.LinearColor(1.0, 0.85, 0.65, 1))
    lc.set_editor_property("atmosphere_sun_light", True)
    for cls, name in ((unreal.SkyAtmosphere, "Sky"), (unreal.SkyLight, "SkyLight")):
        a = actor_sub.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
        a.set_actor_label(f"{PREFIX}{title}_{name}")
        a.set_folder_path(folder)
        if cls is unreal.SkyLight:
            sk = a.get_component_by_class(unreal.SkyLightComponent)
            sk.set_editor_property("real_time_capture", True)
            sk.set_editor_property("lower_hemisphere_is_black", False)
    fog = actor_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.set_actor_label(f"{PREFIX}{title}_Haze")
    fog.set_folder_path(folder)
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density", 0.012)
    fc.set_editor_property("fog_height_falloff", 0.08)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.75, 0.82, 0.9, 1))
    cams = idx.get("cameras") or {}
    if isinstance(cams, list):
        cams = {c.get("name", f"cam{i}"): c for i, c in enumerate(cams)}
    if not cams and idx.get("_extent"):
        # no saved cameras: one overview camera from the south, looking at the middle of the layout
        (x0, y0, x1, y1, zt) = idx["_extent"]
        cx, cy, span = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0, 50.0)
        cams = {"overview": {"loc": [cx, cy - 0.9 * span, zt + 0.35 * span], "target": [cx, cy, zt], "lens": 24}}
    for name, c in cams.items():
        loc, tgt = c.get("loc"), c.get("target")
        if not (isinstance(loc, list) and isinstance(tgt, list) and len(loc) == 3 and len(tgt) == 3):
            continue
        if not all(isinstance(v, (int, float)) for v in loc + tgt):
            continue
        dx, dy, dz = tgt[0] - loc[0], -(tgt[1] - loc[1]), tgt[2] - loc[2]
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        cam = actor_sub.spawn_actor_from_class(unreal.CineCameraActor, ue_loc(*loc), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
        cam.set_actor_label(f"{PREFIX}{title}_CAM_{name}")
        cam.set_folder_path(f"{title}/Cameras")
        cam.get_cine_camera_component().set_editor_property("current_focal_length", float(c.get("lens", 28)))


def dress(world, title, dressing, extra_kits):
    rows = dressing.get(world, [])
    placed = 0
    for i, d in enumerate(rows):
        mesh = None
        for kit in extra_kits:
            mesh = kit.get(d["asset"]) or kit.get("SM_" + d["asset"])
            if mesh is not None:
                break
        if mesh is None:
            unreal.log_warning(f"[MBL] {world}: dressing asset not imported: {d['asset']}")
            continue
        spawn_single(f"{PREFIX}{title}_Dress_{i:02d}_{d['asset']}", f"{title}/Dressing", mesh, d)
        placed += 1
    return placed


def build_world(world, dressing, extra_kits):
    src = os.path.join(OUT, world)
    title = TITLE.get(world, world.title().replace("_", ""))
    kit, failed, _ = import_kit(os.path.join(src, "kit"), f"{ROOT}/{title}/Kit", f"{ROOT}/{title}/Materials")
    lay = load_json(os.path.join(src, "layout.json"))
    idx_path = os.path.join(src, "world_index.json")
    idx = load_json(idx_path) if os.path.exists(idx_path) else {}
    open_level(f"{ROOT}/{title}/L_{title}")
    groups = {}
    for p in lay.get("placements") or lay.get("instances") or []:
        groups.setdefault(p["piece"], []).append(p)
    placed, skipped = 0, []
    with unreal.ScopedSlowTask(len(groups), f"Placing {title}") as task:
        task.make_dialog(True)
        for piece, items in groups.items():
            task.enter_progress_frame(1, piece)
            mesh = kit.get(piece)
            if mesh is None:
                skipped.append(piece)
                continue
            grp = items[0].get("group", "world")
            spawn_instanced(f"{PREFIX}{title}_{piece}", f"{title}/{grp}", mesh, [ue_transform(p) for p in items])
            placed += len(items)
    pts = [p for p in (lay.get("placements") or lay.get("instances") or []) if abs(p["x"]) < 5000 and abs(p["y"]) < 5000]
    if pts:
        idx["_extent"] = (min(p["x"] for p in pts), min(p["y"] for p in pts), max(p["x"] for p in pts),
                          max(p["y"] for p in pts), sorted(p["z"] for p in pts)[len(pts) // 2])
    environment(title, idx)
    dressed = dress(world, title, dressing, extra_kits)
    level_sub.save_current_level()
    res = {"world": world, "level": f"{ROOT}/{title}/L_{title}", "kit": len({id(v) for v in kit.values()}),
           "instances": placed, "dressing": dressed, "missing_pieces": skipped, "failed": failed}
    log(json.dumps(res))
    return res


def build_gallery(ipk, ipk_man, props, props_man):
    open_level(f"{ROOT}/Kit/L_KitGallery")
    x0, y, row_gap, placed = 0.0, 0.0, 6.0, 0
    sections = {}
    for r in ipk_man["assets"]:
        sections.setdefault(r["category"], []).append(r)
    if props_man:
        sections["game_props"] = props_man["assets"]
    for cat, rows in sections.items():
        x = x0
        depth = 0.0
        for r in rows:
            mesh = (props if cat == "game_props" else ipk).get(r["name"])
            if mesh is None:
                continue
            w, d = (r.get("size_m") or [2, 2, 2])[:2]
            if x > 120.0:
                x, y, depth = x0, y + depth + row_gap, 0.0
            spawn_single(f"{PREFIX}Gallery_{r['name']}", f"Gallery/{cat}", mesh,
                         {"x": x + w / 2, "y": y, "z": 0.0, "yaw": 0.0})
            x += w + 1.5
            depth = max(depth, d)
            placed += 1
        label = actor_sub.spawn_actor_from_class(unreal.TextRenderActor, ue_loc(x0 - 4, y, 1.0),
                                                 unreal.Rotator(roll=0, pitch=0, yaw=180))
        label.set_actor_label(f"{PREFIX}Gallery_Label_{cat}")
        label.set_folder_path("Gallery/Labels")
        tc = label.get_component_by_class(unreal.TextRenderComponent)
        tc.set_editor_property("text", cat)
        tc.set_editor_property("world_size", 80.0)
        y += depth + row_gap * 2
    environment("Gallery", {})
    level_sub.save_current_level()
    log(f"gallery: {placed} assets")
    return placed


def main():
    dpath = os.path.join(HERE, "level_dressing.json")
    dressing = load_json(dpath) if os.path.exists(dpath) else {}
    ipk, ipk_man, props, props_man = {}, None, {}, None
    if os.path.exists(os.path.join(OUT, "india_pack", "kit", "manifest.json")):
        ipk, f1, ipk_man = import_kit(os.path.join(OUT, "india_pack", "kit"), f"{ROOT}/Kit/IndiaPack",
                                      f"{ROOT}/Kit/Materials")
        REPORT.append({"kit": "india_pack", "meshes": len(ipk_man["assets"]), "failed": f1})
    if os.path.exists(os.path.join(OUT, "game_props", "kit", "manifest.json")):
        src = os.path.join(OUT, "game_props", "kit")
        props, f2, props_man = import_kit(src, f"{ROOT}/Kit/GameProps", f"{ROOT}/Kit/Materials")
        game_prop_materials(src, props_man, f"{ROOT}/Kit/GameProps")
        REPORT.append({"kit": "game_props", "meshes": len(props_man["assets"]), "failed": f2})
    for w in WORLDS:
        try:
            REPORT.append(build_world(w, dressing, [ipk, props]))
        except Exception as exc:  # keep going so one world cannot stop the rest
            unreal.log_error(f"[MBL] {w} failed: {exc}")
            REPORT.append({"world": w, "error": str(exc)[:300]})
    if GALLERY and ipk_man:
        REPORT.append({"gallery": build_gallery(ipk, ipk_man, props, props_man)})
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    rpath = os.path.join(OUT, "ue_build_report.json")
    with open(rpath, "w", encoding="utf8") as f:
        json.dump(REPORT, f, indent=1)
    print("MBL_LEVELS_DONE", rpath)


main()
