"""Export all local textured hero models to clean .glb files for Unreal Engine 5.9 import.

Runs headless inside Blender 5.2. Preserves packed PBR textures (skin, armor, cloth, eyes)
while skipping armature/shape-key clutter so UE5 Interchange imports static/posed hero meshes
with all materials intact.
"""

from __future__ import annotations

import pathlib
import shutil
import bpy

OUT_DIR = pathlib.Path(r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\real_assets\heroes_glb")
OUT_DIR.mkdir(parents=True, exist_ok=True)

HERO_BLENDS = [
    ("Hero_Krishna", r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\work\agent1_v26\krishna_v27_clean.blend"),
    ("Hero_Arjuna", r"C:\Users\dharm\mahabharat-e3zth3\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend"),
    ("Hero_Arjuna_Bare", r"C:\Users\dharm\mahabharat-e3zth3\studio\cast\arjuna_bare\model\rig\arjuna_bare_hero_v1.blend"),
    ("Hero_Karna", r"C:\Users\dharm\mahabharat-e3zth3\studio\cast\karna\model\rig\karna_hero_v4.blend"),
    ("Hero_Karna_FullDraw", r"C:\Users\dharm\mahabharat-e3zth3\studio\cast\karna\model\rig\karna_fulldraw_v7.blend"),
    ("Hero_Shalya", r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat-studio-work\studio\cast\shalya\model\rig\shalya_hero_v1.blend"),
]


def export_blend_hero(name: str, blend_path: str) -> None:
    p = pathlib.Path(blend_path)
    if not p.exists():
        print(f"SKIP missing: {blend_path}")
        return
    out_glb = OUT_DIR / f"{name}.glb"
    if out_glb.exists() and out_glb.stat().st_size > 1_000_000:
        print(f"SKIP existing {name}.glb ({out_glb.stat().st_size / (1024 * 1024):.2f} MB)", flush=True)
        return
    bpy.ops.wm.open_mainfile(filepath=str(p))

    # Apply pose/modifiers to visible render meshes and select only visible ViewLayer meshes
    bpy.ops.object.select_all(action="DESELECT")
    vl_objs = set(bpy.context.view_layer.objects)
    keep = []
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and not obj.hide_render and obj in vl_objs:
            low = obj.name.lower()
            if any(k in low for k in ("wgt_", "wgt-", "cs_", "cage", "collider", "helper", "bone")):
                continue
            obj.hide_viewport = False
            try:
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                keep.append(obj)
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
    mb = out_glb.stat().st_size / (1024 * 1024)
    print(f"EXPORTED {name}.glb: meshes={len(keep)} size={mb:.2f} MB", flush=True)


def main() -> None:
    for name, bp in HERO_BLENDS:
        export_blend_hero(name, bp)

    hanuman_src = pathlib.Path(r"C:\Users\dharm\Downloads\Hanuman_Shot10_posed_iter34.glb")
    if hanuman_src.exists():
        dst = OUT_DIR / "Hero_Hanuman.glb"
        shutil.copy2(hanuman_src, dst)
        print(f"COPIED Hero_Hanuman.glb: {dst.stat().st_size / (1024 * 1024):.2f} MB", flush=True)


if __name__ == "__main__":
    main()
