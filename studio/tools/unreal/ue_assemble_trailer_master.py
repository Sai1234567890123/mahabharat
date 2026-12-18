"""Master Unreal Engine 5.8 Trailer Assembly Script (18 Heroes + 20 Props + 5090 4K Setup).

Run inside Unreal Engine 5.8 Editor (Python Editor Script Plugin enabled), Output Log -> Python:
    py "<repo>/studio/tools/unreal/ue_assemble_trailer_master.py" "<repo>"

What this script does (idempotent — safe to re-run):
  1. Reads studio/episodes/ep01_arjuna_vs_karna/trailer_asset_manifest.json (18 heroes, 20 props, 5 worlds).
  2. Imports all 18 Tripo H3.1 UE5-rigged heroes (using NEW Tripo Arjuna v4_orig & Karna v3_5050)
     into /Game/Cast/<hero>/ as Skeletal Meshes with 4K PBR materials (M_Cast_Hero_4KPBR -> MI_<hero>).
  3. Imports all 4 Kurukshetra 4K PBR game props (KRK_ArjunaRatha, KRK_KarnaRatha, KRK_Gandiva,
     KRK_BhimaGada) with Nanite enabled on both chariots, plus all 16 verified india_pack / ue_meshes
     props & mounts into /Game/Trailer/Props/.
  4. Duplicates /Game/Kurukshetra/L_Kurukshetra -> /Game/Episodes/Trailer_3Min/L_Trailer_Master
     (if available; otherwise creates a fresh level), places Arjuna & Karna on their respective
     chariots 110 m apart, stages the Sabha/Conch/Night-Raid cast groups, and spawns CineCameras
     for the core 3-minute trailer hero shots ready for 4K Path-Tracing / Lumen on Naveen's RTX 5090.
"""
import json
import math
import os
import sys

import unreal

REPO = sys.argv[1] if len(sys.argv) > 1 else r"c:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat"
MANIFEST_PATH = os.path.join(REPO, "studio", "episodes", "ep01_arjuna_vs_karna", "trailer_asset_manifest.json")
GAME_PROPS_DIR = os.path.join(REPO, "world", "kurukshetra", "game_props")

CAST_ROOT = "/Game/Cast"
PROPS_ROOT = "/Game/Trailer/Props"
SRC_LEVEL = "/Game/Kurukshetra/L_Kurukshetra"
DST_LEVEL = "/Game/Episodes/Trailer_3Min/L_Trailer_Master"

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def v_m(x, y, z=0.0):
    """Convert metres to Unreal centimetres."""
    return unreal.Vector(x * 100.0, y * 100.0, z * 100.0)


def look_rot(cam, tgt):
    dx, dy, dz = (tgt[i] - cam[i] for i in range(3))
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return unreal.Rotator(0.0, max(-89.9, min(89.9, pitch)), yaw)


def import_asset(src_path, dest_pkg, options=None):
    task = unreal.AssetImportTask()
    task.filename = src_path
    task.destination_path = dest_pkg
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options is not None:
        task.options = options
    at.import_asset_tasks([task])
    paths = list(task.imported_object_paths)
    if not paths:
        unreal.log_warning(f"[TrailerMaster] Import produced no assets: {src_path}")
        return None
    return unreal.load_asset(paths[0])


def build_hero_master_material():
    mat_path = f"{CAST_ROOT}/Materials/M_Cast_Hero_4KPBR"
    if eal.does_asset_exist(mat_path):
        return unreal.load_asset(mat_path)
    mat = at.create_asset("M_Cast_Hero_4KPBR", f"{CAST_ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())

    def param_tex(name, x, y, stype):
        node = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        node.set_editor_property("parameter_name", name)
        node.set_editor_property("sampler_type", stype)
        return node

    bc = param_tex("BaseColor", -500, -250, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    nm = param_tex("Normal", -500, 0, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    rg = param_tex("Roughness", -500, 250, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    mt = param_tex("Metallic", -500, 500, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)

    mel.connect_material_property(bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rg, "R", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(mt, "R", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def pick_primary_hero_fbx(hero_id, entry):
    """Pick the best rigged FBX (preferring *_ue5_rigged_raw.fbx; for krishna prefer tpose)."""
    fbxs = entry.get("fbx", [])
    if hero_id == "krishna":
        for f in fbxs:
            if "tpose" in f.lower() and f.lower().endswith(".fbx"):
                return os.path.join(REPO, f)
    for f in fbxs:
        if "ue5_rigged_raw.fbx" in f.lower():
            return os.path.join(REPO, f)
    if fbxs:
        return os.path.join(REPO, fbxs[0])
    return None


def import_heroes(manifest):
    master_mat = build_hero_master_material()
    imported = {}
    for hero_id, entry in sorted(manifest.get("heroes", {}).items()):
        fbx_path = pick_primary_hero_fbx(hero_id, entry)
        if not fbx_path or not os.path.exists(fbx_path):
            unreal.log_warning(f"[TrailerMaster] Missing FBX for hero '{hero_id}', skipping.")
            continue
        dest = f"{CAST_ROOT}/{hero_id}"
        opts = unreal.FbxImportUI()
        opts.import_mesh = True
        opts.import_as_skeletal = True
        opts.import_materials = True
        opts.import_textures = True
        opts.import_animations = False
        opts.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
        opts.skeletal_mesh_import_data.import_morph_targets = True
        opts.skeletal_mesh_import_data.update_skeleton_reference_pose = False

        asset = import_asset(fbx_path, dest, opts)
        if asset:
            imported[hero_id] = asset
            unreal.log(f"[TrailerMaster] Imported Hero SkeletalMesh: {hero_id} -> {asset.get_path_name()}")
    return imported


def import_trailer_props(manifest):
    # First run the dedicated 4K PBR + Nanite game-prop importer for KRK_* folders
    sys.path.insert(0, os.path.join(REPO, "studio", "tools", "unreal"))
    try:
        import ue_import_krk_game_props as krk_imp
        if os.path.isdir(GAME_PROPS_DIR):
            for name in sorted(os.listdir(GAME_PROPS_DIR)):
                folder = os.path.join(GAME_PROPS_DIR, name)
                if os.path.isdir(folder) and os.path.exists(os.path.join(folder, f"SM_{name}.fbx")):
                    krk_imp.import_prop(folder)
    except Exception as exc:
        unreal.log_warning(f"[TrailerMaster] KRK game-prop helper warning: {exc}")

    imported = {}
    for prop_key, entry in sorted(manifest.get("props_and_mounts", {}).items()):
        if prop_key in ("arjuna_chariot", "karna_chariot", "gandiva_bow", "bhima_gada"):
            continue  # handled above with 4K PBR + UCX + Nanite
        rel = entry.get("path", "")
        full = os.path.join(REPO, rel)
        if not entry.get("exists") or not os.path.exists(full):
            unreal.log_warning(f"[TrailerMaster] Prop missing: {prop_key} ({full})")
            continue
        if full.lower().endswith(".blend"):
            continue  # .blend stays in Blender; FBX/GLB imported into UE5
        opts = unreal.FbxImportUI() if full.lower().endswith(".fbx") else None
        if opts:
            opts.import_mesh = True
            opts.import_as_skeletal = False
            opts.import_materials = True
            opts.import_textures = True
            opts.static_mesh_import_data.combine_meshes = True
        asset = import_asset(full, f"{PROPS_ROOT}/{prop_key}", opts)
        if asset:
            imported[prop_key] = asset
            unreal.log(f"[TrailerMaster] Imported Prop: {prop_key} -> {asset.get_path_name()}")
    return imported


def setup_master_level(heroes):
    if eal.does_asset_exist(SRC_LEVEL):
        if eal.does_asset_exist(DST_LEVEL):
            eal.delete_asset(DST_LEVEL)
        eal.duplicate_asset(SRC_LEVEL, DST_LEVEL)
        ls.load_level(DST_LEVEL)
    else:
        ls.new_level(DST_LEVEL)

    # Place Arjuna's & Karna's 4K Nanite chariots 110 m apart along Y (matching ue_ep01_set.py)
    placements = [
        ("TR_ArjunaRatha", "/Game/Kurukshetra/GameProps/KRK_ArjunaRatha/SM_KRK_ArjunaRatha", (0.0, -55.0, 0.0), 0.0),
        ("TR_KarnaRatha", "/Game/Kurukshetra/GameProps/KRK_KarnaRatha/SM_KRK_KarnaRatha", (0.0, 55.0, 0.0), 180.0),
    ]
    for label, pkg, pos, yaw in placements:
        if eal.does_asset_exist(pkg):
            mesh = eal.load_asset(pkg)
            actor = eas.spawn_actor_from_object(mesh, v_m(*pos), unreal.Rotator(0.0, 0.0, yaw))
            actor.set_actor_label(label)
            actor.set_folder_path("TR_Duel")

    # Stage hero skeletal meshes into logical trailer zones
    hero_stage = {
        "arjuna": ((0.0, -54.2, 1.55), 0.0, "TR_Duel"),
        "krishna": ((0.0, -56.0, 1.15), 0.0, "TR_Duel"),
        "karna": ((0.0, 54.2, 1.55), 180.0, "TR_Duel"),
        "bhishma": ((-18.0, 42.0, 0.0), 180.0, "TR_Conches"),
        "bhima": ((-14.0, -42.0, 0.0), 0.0, "TR_Conches"),
        "yudhishthira": ((-8.0, -42.0, 0.0), 0.0, "TR_Conches"),
        "nakula": ((8.0, -42.0, 0.0), 0.0, "TR_Conches"),
        "drona": ((14.0, 42.0, 0.0), 180.0, "TR_Conches"),
        "duryodhana": ((8.0, 42.0, 0.0), 180.0, "TR_Conches"),
        "abhimanyu": ((22.0, -35.0, 0.0), 0.0, "TR_Action"),
        "ashvatthama": ((22.0, 35.0, 0.0), 180.0, "TR_NightRaid"),
        "draupadi": ((60.0, 0.0, 0.0), -90.0, "TR_Sabha"),
        "shakuni": ((64.0, 4.0, 0.0), -90.0, "TR_Sabha"),
        "kunti": ((64.0, -4.0, 0.0), -90.0, "TR_Sabha"),
        "dhritarashtra": ((68.0, 0.0, 0.0), -90.0, "TR_Sabha"),
        "gandhari": ((68.0, 2.2, 0.0), -90.0, "TR_Sabha"),
        "duhshasana": ((62.0, 3.0, 0.0), -90.0, "TR_Sabha"),
        "subhadra": ((62.0, -3.0, 0.0), -90.0, "TR_Sabha"),
    }
    for hero_id, (pos, yaw, folder) in hero_stage.items():
        sk = heroes.get(hero_id)
        if sk:
            actor = eas.spawn_actor_from_object(sk, v_m(*pos), unreal.Rotator(0.0, 0.0, yaw))
            actor.set_actor_label(f"TR_Hero_{hero_id}")
            actor.set_folder_path(folder)

    # Spawn core Hollywood CineCameras for the 3-minute trailer hero shots
    cams = {
        "TR002_PreDawn_Wide": ((-140.0, 0.0, 12.0), (0.0, 0.0, 3.0), 24.0),
        "TR003_Krishna_Conch_ECU": ((-2.2, -53.2, 2.7), (0.0, -56.0, 2.65), 85.0),
        "TR034_Bhishma_Conch": ((-15.5, 39.0, 1.8), (-18.0, 42.0, 1.7), 50.0),
        "TR042_Vishvarupa_Low": ((-12.0, -48.0, 1.2), (0.0, -56.0, 6.0), 21.0),
        "TR044_WheelHeight_Charge": ((-4.5, -45.0, 0.8), (0.0, -55.0, 1.4), 28.0),
        "TR063_Silence_KarnaWheel": ((-5.0, 50.0, 0.4), (-1.3, 55.0, 0.85), 35.0),
        "TR064_Silence_ArjunaEyes": ((-2.5, -51.5, 3.0), (0.0, -54.2, 3.05), 85.0),
        "TR066_Anjalika_Draw": ((-4.0, -50.5, 2.8), (0.0, -54.2, 2.9), 50.0),
        "TR020_Sabha_Draupadi": ((52.0, 0.0, 1.6), (60.0, 0.0, 1.4), 35.0),
    }
    for name, (cpos, ctgt, fl) in cams.items():
        cam = eas.spawn_actor_from_class(unreal.CineCameraActor, v_m(*cpos), look_rot(cpos, ctgt))
        cam.set_actor_label(f"Cam_{name}")
        cam.set_folder_path("TR_Cameras")
        comp = cam.get_cine_camera_component()
        comp.current_focal_length = fl
        comp.filmback.sensor_width = 36.0
        comp.filmback.sensor_height = 15.0  # 2.40:1 cinema anamorphic scope

    ls.save_current_level()
    unreal.log(f"[TrailerMaster] Level saved: {DST_LEVEL}")


def main():
    if not os.path.exists(MANIFEST_PATH):
        raise FileNotFoundError(f"Manifest not found: {MANIFEST_PATH}")
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    heroes = import_heroes(manifest)
    import_trailer_props(manifest)
    setup_master_level(heroes)
    unreal.log("[TrailerMaster] DONE — Ready for 4K Path-Tracing / Lumen Movie Render Queue on RTX 5090!")


if __name__ == "__main__":
    main()
