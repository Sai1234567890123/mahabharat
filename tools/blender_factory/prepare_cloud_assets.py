"""Run once on krk-trellis-l4 inside headless Blender to export Hero_*.glb from ~/mahabharat_main."""

from __future__ import annotations

import os
import pathlib
import sys
import bpy

MAIN_REPO = pathlib.Path(os.environ.get("MAHABHARAT_MAIN", str(pathlib.Path.home() / "mahabharat_main")))
OUT_DIR = pathlib.Path(os.environ.get("BF_ASSET_DIR", str(pathlib.Path.home() / "blender_factory" / "assets"))) / "heroes_glb"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HERO_BLENDS = [
    ("Hero_Krishna", MAIN_REPO / "studio/cast/krishna/model/rig/krishna_hero_v3.blend"),
    ("Hero_Arjuna", MAIN_REPO / "studio/cast/arjuna/model/rig/arjuna_hero_v4.blend"),
    ("Hero_Arjuna_Bare", MAIN_REPO / "studio/cast/arjuna_bare/model/rig/arjuna_bare_hero_v1.blend"),
    ("Hero_Karna", MAIN_REPO / "studio/cast/karna/model/rig/karna_hero_v4.blend"),
    ("Hero_Karna_FullDraw", MAIN_REPO / "studio/cast/karna/model/rig/karna_fulldraw_v7.blend"),
    ("Hero_Shalya", MAIN_REPO / "studio/cast/shalya/model/rig/shalya_hero_v1.blend"),
]


def export_hero(name: str, blend_path: pathlib.Path) -> None:
    out_glb = OUT_DIR / f"{name}.glb"
    if out_glb.exists() and out_glb.stat().st_size > 500_000:
        print(f"[prepare_cloud_assets] SKIP existing {out_glb.name}")
        return
    if not blend_path.exists():
        print(f"[prepare_cloud_assets] WARN missing {blend_path}")
        return
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    bpy.ops.object.select_all(action="DESELECT")
    vl_objs = set(bpy.context.view_layer.objects)
    kept = 0
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and not obj.hide_render and obj in vl_objs:
            low = obj.name.lower()
            if any(k in low for k in ("wgt_", "wgt-", "cs_", "cage", "collider", "helper", "bone")):
                continue
            obj.hide_viewport = False
            try:
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                kept += 1
            except RuntimeError:
                pass
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_animations=False,
        export_skins=False,
        export_morph=False,
    )
    print(f"[prepare_cloud_assets] Exported {out_glb.name}: {kept} meshes, {out_glb.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    for hero_name, bp in HERO_BLENDS:
        export_hero(hero_name, bp)
