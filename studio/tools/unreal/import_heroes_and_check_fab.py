"""Import all 7 textured hero GLBs into UE 5.9 /Game/Cast/ and inspect Fab My Library.

Executed via temporary Content/Python/init_unreal.py under UnrealEditor.exe -RenderOffscreen.
Writes JSON report to work/real_assets/ue5_cast_fab_report.json.
"""

from __future__ import annotations

import json
import os
import pathlib
import unreal

HERO_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_assets\heroes_glb")
REPORT_PATH = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_assets\ue5_cast_fab_report.json")
INIT_PY = pathlib.Path(r"C:\Users\dharm\Documents\Unreal Projects\MahabharataWorld59\Content\Python\init_unreal.py")

HEROES = [
    ("Hero_Krishna", "/Game/Cast/Krishna"),
    ("Hero_Arjuna", "/Game/Cast/Arjuna"),
    ("Hero_Arjuna_Bare", "/Game/Cast/ArjunaBare"),
    ("Hero_Karna", "/Game/Cast/Karna"),
    ("Hero_Karna_FullDraw", "/Game/Cast/KarnaFullDraw"),
    ("Hero_Shalya", "/Game/Cast/Shalya"),
    ("Hero_Hanuman", "/Game/Cast/Hanuman"),
]

state = {"ticks": 0, "fab_res": None, "done": False}


def import_all_heroes() -> dict:
    at = unreal.AssetToolsHelpers.get_asset_tools()
    results = {}
    for stem, dest_path in HEROES:
        glb = HERO_DIR / f"{stem}.glb"
        if not glb.exists():
            results[stem] = {"status": "MISSING", "path": str(glb)}
            continue
        existing = unreal.EditorAssetLibrary.list_assets(dest_path, recursive=True)
        existing_sms = [a for a in existing if unreal.EditorAssetLibrary.find_asset_data(a).asset_class_path.asset_name == "StaticMesh"]
        if existing_sms:
            results[stem] = {"status": "EXISTING", "dest": dest_path, "assets": len(existing), "static_meshes": existing_sms}
            unreal.log(f"Hero {stem} already exists in {dest_path} ({len(existing_sms)} SMs)")
            continue

        task = unreal.AssetImportTask()
        task.filename = str(glb)
        task.destination_path = dest_path
        task.automated = True
        task.replace_existing = True
        task.save = True
        try:
            at.import_asset_tasks([task])
            imported = list(task.imported_object_paths)
            unreal.EditorAssetLibrary.save_directory(dest_path, only_if_is_dirty=False, recursive=True)
            assets_now = unreal.EditorAssetLibrary.list_assets(dest_path, recursive=True)
            sms = [a for a in assets_now if unreal.EditorAssetLibrary.find_asset_data(a).asset_class_path.asset_name == "StaticMesh"]
            results[stem] = {"status": "IMPORTED", "dest": dest_path, "imported": len(imported), "static_meshes": sms}
            unreal.log(f"Imported {stem} -> {dest_path}: {len(assets_now)} assets, {len(sms)} StaticMeshes")
        except Exception as e:
            results[stem] = {"status": "ERROR", "error": str(e)}
            unreal.log_error(f"Error importing {stem}: {e}")
    return results


def on_tick(dt: float) -> None:
    if state["done"]:
        return
    state["ticks"] += 1
    if state["ticks"] == 10:
        state["hero_results"] = import_all_heroes()
        try:
            state["fab_res"] = unreal.ToolsetRegistry.execute_tool(
                "FabToolset.FabToolset",
                "SearchFabMyLibrary",
                json.dumps({"count": 50}),
            )
        except Exception as e:
            state["fab_err"] = str(e)
            state["fab_res"] = None
    elif state["ticks"] > 12:
        fab_done = state["fab_res"] is None or state["fab_res"].get_editor_property("is_complete") or state["ticks"] > 120
        if fab_done:
            state["done"] = True
            fab_info = {}
            if state["fab_res"] is not None and state["fab_res"].get_editor_property("is_complete"):
                fab_info = {
                    "error": state["fab_res"].get_editor_property("error"),
                    "value": state["fab_res"].get_editor_property("value"),
                }
            elif "fab_err" in state:
                fab_info = {"error": state["fab_err"]}
            else:
                fab_info = {"error": "timeout"}

            REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
            REPORT_PATH.write_text(
                json.dumps({"heroes": state.get("hero_results", {}), "fab_my_library": fab_info}, indent=2),
                encoding="utf-8",
            )
            unreal.log(f"Wrote report to {REPORT_PATH}")
            if INIT_PY.exists():
                INIT_PY.unlink()
            unreal.SystemLibrary.quit_editor()


unreal.register_slate_post_tick_callback(on_tick)
