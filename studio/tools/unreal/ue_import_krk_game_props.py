"""Import the game-ready Kurukshetra props into an Unreal Engine 5.8 project (editor Python).

In the Unreal editor (Python plugin on), Output Log, Cmd set to Python:
    py "<repo>/studio/tools/unreal/ue_import_krk_game_props.py" "<repo>/world/kurukshetra/game_props"

For each prop folder (KRK_ArjunaRatha, KRK_Gandiva, KRK_BhimaGada) it:
  1. imports T_<name>_BC (sRGB), T_<name>_N (normal map, already DirectX green) and T_<name>_ORM
     (masks: R ambient occlusion, G roughness, B metallic, linear),
  2. builds one master material M_KRK_GameProp (once) and an instance MI_<name> with the three textures,
  3. imports SM_<name>.fbx with its UCX_ collision, normals and tangents from the file,
     Nanite on for the chariot, and puts MI_<name> on its only material slot.
Everything goes to /Game/Kurukshetra/GameProps/<name>/. Re-running replaces the assets.
"""
import os
import sys

import unreal

ROOT = "/Game/Kurukshetra/GameProps"
NANITE = {"KRK_ArjunaRatha", "KRK_KarnaRatha"}

at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def import_file(path, dest, options=None):
    t = unreal.AssetImportTask()
    t.filename = path
    t.destination_path = dest
    t.automated = True
    t.replace_existing = True
    t.save = True
    if options is not None:
        t.options = options
    at.import_asset_tasks([t])
    paths = list(t.imported_object_paths)
    if not paths:
        raise RuntimeError(f"import failed: {path}")
    return unreal.load_asset(paths[0])


def import_texture(path, dest, kind):
    tex = import_file(path, dest)
    if kind == "N":
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("flip_green_channel", False)       # the PNG is already DirectX
    elif kind == "ORM":
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    eal.save_loaded_asset(tex)
    return tex


def master_material(defaults):
    path = f"{ROOT}/Materials/M_KRK_GameProp"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    mat = at.create_asset("M_KRK_GameProp", f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew())

    def sampler(name, x, y, stype, tex):
        e = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("sampler_type", stype)
        e.set_editor_property("texture", tex)
        return e

    bc = sampler("BaseColor", -500, -200, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, defaults["BC"])
    nm = sampler("Normal", -500, 100, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, defaults["N"])
    orm = sampler("ORM", -500, 400, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, defaults["ORM"])
    mel.connect_material_property(bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(orm, "B", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def fbx_options(nanite):
    o = unreal.FbxImportUI()
    o.import_mesh = True
    o.import_as_skeletal = False
    o.import_materials = False
    o.import_textures = False
    o.import_animations = False
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    sd = o.static_mesh_import_data
    sd.combine_meshes = True
    sd.auto_generate_collision = False                    # the FBX carries UCX_ hulls
    sd.generate_lightmap_u_vs = True
    sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS
    try:
        sd.build_nanite = nanite
    except Exception:
        pass
    return o


def import_prop(folder):
    name = os.path.basename(os.path.normpath(folder))
    dest = f"{ROOT}/{name}"
    tex = {k: import_texture(os.path.join(folder, f"T_{name}_{k}.png"), dest, k) for k in ("BC", "N", "ORM")}
    master = master_material(tex)
    mi = at.create_asset(f"MI_{name}", dest, unreal.MaterialInstanceConstant,
                         unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, master)
    mel.set_material_instance_texture_parameter_value(mi, "BaseColor", tex["BC"])
    mel.set_material_instance_texture_parameter_value(mi, "Normal", tex["N"])
    mel.set_material_instance_texture_parameter_value(mi, "ORM", tex["ORM"])
    eal.save_loaded_asset(mi)
    sm = import_file(os.path.join(folder, f"SM_{name}.fbx"), dest, fbx_options(name in NANITE))
    sm.set_material(0, mi)
    if name in NANITE:
        ns = sm.get_editor_property("nanite_settings")
        ns.enabled = True
        sm.set_editor_property("nanite_settings", ns)
    eal.save_loaded_asset(sm)
    unreal.log(f"KRK game prop imported: {dest}/SM_{name}")


src = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
for d in sorted(os.listdir(src)):
    full = os.path.join(src, d)
    if os.path.isdir(full) and os.path.exists(os.path.join(full, f"SM_{d}.fbx")):
        import_prop(full)
