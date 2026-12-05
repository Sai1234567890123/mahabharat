"""Give the city stone materials real carved-stone detail from a photo texture (run inside Unreal).

The texture T_CarvedStone is a mirror-tiled greyscale crop of the CC BY-SA 4.0 photo
"Carved Lower Wall and Sculptural Facade of Kandariya Mahadeva Temple, Khajuraho" (see refs/CREDITS.json).
It is projected in world space (WorldAlignedTexture), so it needs no UVs on the procedural meshes.
"""
import os

import unreal

TEX_SRC = os.path.join(os.path.expanduser("~"), "MahabharatBuild", "T_CarvedStone.png").replace("\\", "/")
MAT_DIR = "/Game/Cities/Materials"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
WAT = "/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture.WorldAlignedTexture"

# material: base colour, roughness, metallic, texture world size (cm), detail strength
CARVED = {
    "Marble": ((0.95, 0.90, 0.80), 0.35, 0.0, 900.0, 0.55),
    "Sandstone": ((0.80, 0.58, 0.38), 0.85, 0.0, 700.0, 0.85),
    "Moss": ((0.36, 0.40, 0.24), 0.9, 0.0, 500.0, 0.8),
}


def import_texture():
    t = unreal.AssetImportTask()
    t.filename = TEX_SRC
    t.destination_path = MAT_DIR
    t.destination_name = "T_CarvedStone"
    t.automated = True
    t.replace_existing = True
    t.save = True
    tools.import_asset_tasks([t])
    tex = eal.load_asset(f"{MAT_DIR}/T_CarvedStone")
    tex.set_editor_property("srgb", False)
    eal.save_asset(f"{MAT_DIR}/T_CarvedStone")
    return tex


def rebuild(name, rgb, rough, metal, size, strength, tex, fn):
    path = f"{MAT_DIR}/M_City_{name}"
    m = eal.load_asset(path)
    if m is None:
        m = tools.create_asset(f"M_City_{name}", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    to = mel.create_material_expression(m, unreal.MaterialExpressionTextureObject, -1100, 0)
    to.set_editor_property("texture", tex)
    sz = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1100, 200)
    sz.set_editor_property("constant", unreal.LinearColor(size, size, size, 1))
    call = mel.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -800, 0)
    call.set_editor_property("material_function", fn)
    mel.connect_material_expressions(to, "", call, "TextureObject")
    mel.connect_material_expressions(sz, "", call, "TextureSize")
    # detail = lerp(1, tex * 1.7, strength) so flat areas keep the base brightness
    k = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -550, 0)
    mel.connect_material_expressions(call, "XYZ Texture", k, "A")
    k.set_editor_property("const_b", 1.7)
    one = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -550, 150)
    one.set_editor_property("r", 1.0)
    st = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -550, 250)
    st.set_editor_property("r", strength)
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -350, 50)
    mel.connect_material_expressions(one, "", lerp, "A")
    mel.connect_material_expressions(k, "", lerp, "B")
    mel.connect_material_expressions(st, "", lerp, "Alpha")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -350, -150)
    col.set_editor_property("constant", unreal.LinearColor(*rgb, 1))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 0)
    mel.connect_material_expressions(col, "", mul, "A")
    mel.connect_material_expressions(lerp, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for value, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 350), (metal, unreal.MaterialProperty.MP_METALLIC, 450)):
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -150, y)
        c.set_editor_property("r", value)
        mel.connect_material_property(c, "", prop)
    mel.recompile_material(m)
    eal.save_asset(path)


tex = import_texture()
fn = unreal.load_asset(WAT)
for n, v in CARVED.items():
    rebuild(n, *v, tex, fn)
print("CARVED_DONE", list(CARVED))
