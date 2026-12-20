"""UE 5.9.0 Batch Importer & Stager for all new free TRELLIS.2 heroes + Panchajanya Conch + Shakuni's Pasa Die.
Run inside UE 5.9 headless:
  UnrealEditor-Cmd.exe MahabharataWorld59.uproject -run=pythonscript -script=studio/tools/unreal/ue59_stage_all_trellis_heroes_and_props.py
"""
import glob
import os
import unreal

REPO = r"c:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat"
LEVEL_PATH = "/Game/Episodes/Trailer_15Min/L_Trailer_15Min_Master"

def import_fbx(fbx_path, dest_folder, asset_name):
    task = unreal.AssetImportTask()
    task.filename = fbx_path
    task.destination_path = dest_folder
    task.destination_name = asset_name
    task.replace_existing = True
    task.automated = True
    task.save = True
    opts = unreal.FbxImportUI()
    opts.import_mesh = True
    opts.import_as_skeletal = False
    opts.import_materials = True
    opts.import_textures = True
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    task.options = opts
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    obj_path = f"{dest_folder}/{asset_name}"
    return unreal.EditorAssetLibrary.load_asset(obj_path)

def main():
    hero_fbxs = sorted(glob.glob(os.path.join(REPO, "studio", "cast", "*", "model", "trellis_out", "*.fbx")))
    prop_fbxs = sorted(glob.glob(os.path.join(REPO, "world", "kurukshetra", "game_props", "trellis_out", "*.fbx")))
    unreal.log(f"[TRELLIS STAGE] Found {len(hero_fbxs)} hero FBXs and {len(prop_fbxs)} prop FBXs")

    loaded_heroes = []
    for fbx in hero_fbxs:
        hero = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(fbx))))
        if hero == "sahadeva":
            continue  # already imported & staged
        asset_name = f"SM_T2_{hero.capitalize()}"
        sm = import_fbx(fbx, "/Game/Cast/TRELLIS2_Heroes", asset_name)
        if sm:
            loaded_heroes.append((hero, sm))
            unreal.log(f"  IMPORTED {asset_name}")

    loaded_props = []
    for fbx in prop_fbxs:
        stem = os.path.splitext(os.path.basename(fbx))[0]
        asset_name = f"SM_T2_{stem}"
        sm = import_fbx(fbx, "/Game/Props/TRELLIS2", asset_name)
        if sm:
            loaded_props.append((stem, sm))
            unreal.log(f"  IMPORTED {asset_name}")

    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL_PATH):
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        les.load_level(LEVEL_PATH)

        # Stage new heroes in a clean back-row semicircle (Y=-420 cm, Z=0, spaced 180 cm apart)
        for i, (hero, sm) in enumerate(loaded_heroes):
            label = f"Hero_T2_{hero.capitalize()}"
            existing = [a for a in eas.get_all_level_actors() if a.get_actor_label() == label]
            if existing:
                continue
            x = (i - len(loaded_heroes) / 2.0) * 180.0
            act = eas.spawn_actor_from_object(sm, unreal.Vector(x, -420.0, 90.0), unreal.Rotator(0.0, 0.0, -90.0))
            if act:
                act.set_actor_label(label)
                act.set_actor_scale3d(unreal.Vector(100.0, 100.0, 100.0))

        # Stage Panchajanya Conch & Shakuni's Pasa Die on hero prop plinths
        for i, (stem, sm) in enumerate(loaded_props):
            label = f"Prop_T2_{stem}"
            existing = [a for a in eas.get_all_level_actors() if a.get_actor_label() == label]
            if existing:
                continue
            x = -120.0 + i * 240.0
            act = eas.spawn_actor_from_object(sm, unreal.Vector(x, 260.0, 65.0), unreal.Rotator(0.0, 0.0, 0.0))
            if act:
                act.set_actor_label(label)
                act.set_actor_scale3d(unreal.Vector(45.0, 45.0, 45.0))

        les.save_current_level()
        unreal.log(f"[TRELLIS STAGE] SAVED {LEVEL_PATH} (+{len(loaded_heroes)} heroes, +{len(loaded_props)} props)")
    else:
        unreal.log_warning(f"Level not found: {LEVEL_PATH}")

if __name__ == "__main__":
    main()
