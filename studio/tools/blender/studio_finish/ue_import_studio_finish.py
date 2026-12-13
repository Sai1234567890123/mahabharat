"""Import the studio-finished kit (studio_finish/finish_asset.py output) into Unreal Engine 5.8 (editor Python).

In the Unreal editor (Python plugin on), Output Log, Cmd set to Python:
    py "<repo>/studio/tools/blender/studio_finish/ue_import_studio_finish.py" "<folder>/studio-finish/assets" [category ...]

<folder>/studio-finish/assets/<category>/<ID>/ holds SM_<ID>.fbx (+ _LOD1/_LOD2), T_<ID>_BC/ORM(/E).png and
<ID>_report.json. For every asset (or only the categories named) it:
  1. props and buildings (one baked material): imports BC (sRGB), ORM (masks: R AO, G roughness, B metallic) and the
     emissive map E when there is one, makes MI_<ID> from one shared master (M_StudioProp or M_StudioProp_Emissive),
     imports SM_<ID>.fbx with its UCX_ hulls (props) or complex-as-simple collision (buildings), then LOD1 and LOD2;
  2. Hastinapur kit pieces (named MAT_* slots): one shared instance per slot name (MI_HST_Marble ...) from
     M_StudioKit, a tiling master with BaseColor/Roughness/Metallic parameters set to the worldlib palette, ready for
     a tiling texture; the pieces keep the pivot that layout.json places them by;
  3. rigged chariots and banners: imports a skeletal mesh with its skeleton and actions (wheel spin, banner wave).
Everything goes to /Game/StudioFinish/<category>/<ID>/. Re-running replaces the assets. Nothing else is touched.
Not yet run inside Unreal: built in a cloud container without Unreal (see docs/STUDIO_FINISH_REPORT.md).
"""
import json
import os
import sys

import unreal

ROOT = "/Game/StudioFinish"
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
    return [unreal.load_asset(p) for p in paths]


def import_texture(path, dest, kind):
    tex = import_file(path, dest)[0]
    if kind == "ORM":
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    eal.save_loaded_asset(tex)
    return tex


def get_or_make_material(name):
    path = f"{ROOT}/Materials/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path), False
    return at.create_asset(name, f"{ROOT}/Materials", unreal.Material, unreal.MaterialFactoryNew()), True


def master_prop(defaults, emissive):
    mat, new = get_or_make_material("M_StudioProp_Emissive" if emissive else "M_StudioProp")
    if not new:
        return mat

    def sampler(name, x, y, stype, tex):
        e = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        e.set_editor_property("parameter_name", name)
        e.set_editor_property("sampler_type", stype)
        e.set_editor_property("texture", tex)
        return e

    bc = sampler("BaseColor", -600, -200, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, defaults["BC"])
    orm = sampler("ORM", -600, 150, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, defaults["ORM"])
    mel.connect_material_property(bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(orm, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    mel.connect_material_property(orm, "G", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(orm, "B", unreal.MaterialProperty.MP_METALLIC)
    if emissive:
        em = sampler("Emissive", -600, 450, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, defaults["E"])
        k = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 700)
        k.set_editor_property("parameter_name", "EmissiveStrength")
        k.set_editor_property("default_value", 8.0)
        mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -300, 500)
        mel.connect_material_expressions(em, "RGB", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


def master_kit():
    mat, new = get_or_make_material("M_StudioKit")
    if not new:
        return mat
    col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -600, -200)
    col.set_editor_property("parameter_name", "BaseColor")
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 100)
    rough.set_editor_property("parameter_name", "Roughness")
    metal = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -600, 250)
    metal.set_editor_property("parameter_name", "Metallic")
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(mat)
    eal.save_loaded_asset(mat)
    return mat


# same palette as finish_asset.py LOOK (world/cities/worldlib.py)
LOOK = {
    "MAT_Marble": ((0.88, 0.83, 0.74), 0.32, 0.0), "MAT_Sandstone": ((0.62, 0.45, 0.30), 0.85, 0.0),
    "MAT_Gold": ((1.0, 0.55, 0.12), 0.38, 1.0), "MAT_Malachite": ((0.03, 0.26, 0.13), 0.15, 0.0),
    "MAT_Saffron": ((0.92, 0.40, 0.05), 0.7, 0.0), "MAT_Red": ((0.50, 0.06, 0.04), 0.7, 0.0),
    "MAT_Wood": ((0.24, 0.13, 0.06), 0.7, 0.0), "MAT_Bronze": ((0.45, 0.30, 0.15), 0.35, 1.0),
    "MAT_Water": ((0.0, 0.34, 0.36), 0.06, 0.0), "MAT_Foliage": ((0.07, 0.20, 0.04), 0.6, 0.0),
    "MAT_Bark": ((0.16, 0.10, 0.06), 0.9, 0.0), "MAT_Moss": ((0.30, 0.33, 0.20), 0.9, 0.0),
    "MAT_Ground": ((0.42, 0.33, 0.22), 0.95, 0.0), "MAT_Grass": ((0.13, 0.25, 0.06), 0.9, 0.0),
    "MAT_Blue": ((0.05, 0.16, 0.45), 0.5, 0.0),
}


def kit_instance(slot):
    base = str(slot).split(".")[0]
    name = "MI_HST_" + base.replace("MAT_", "")
    path = f"{ROOT}/Materials/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    mi = at.create_asset(name, f"{ROOT}/Materials", unreal.MaterialInstanceConstant,
                         unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, master_kit())
    rgb, rough, metal = LOOK.get(base, ((0.7, 0.7, 0.7), 0.8, 0.0))
    mel.set_material_instance_vector_parameter_value(mi, "BaseColor", unreal.LinearColor(*rgb, 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "Roughness", rough)
    mel.set_material_instance_scalar_parameter_value(mi, "Metallic", metal)
    eal.save_loaded_asset(mi)
    return mi


def fbx_options(skeletal, ucx):
    o = unreal.FbxImportUI()
    o.import_mesh = True
    o.import_materials = False
    o.import_textures = False
    o.import_as_skeletal = skeletal
    o.import_animations = skeletal
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else unreal.FBXImportType.FBXIT_STATIC_MESH
    if skeletal:
        sk = o.skeletal_mesh_import_data
        sk.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS
        o.create_physics_asset = True
    else:
        sd = o.static_mesh_import_data
        sd.combine_meshes = True
        sd.auto_generate_collision = False
        sd.generate_lightmap_u_vs = True
        sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS
    return o


def add_lods(mesh, folder, aid, skeletal):
    for k in (1, 2):
        f = os.path.join(folder, f"SM_{aid}_LOD{k}.fbx")
        if not os.path.exists(f):
            continue
        try:
            if skeletal:
                unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).import_lod(mesh, k, f)
            else:
                unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).import_lod(mesh, k, f)
        except Exception as e:  # keep going: LOD0 is usable without them
            unreal.log_warning(f"{aid}: LOD{k} not added ({e}); use Import LOD in the mesh editor")


def import_asset(folder, category):
    aid = os.path.basename(os.path.normpath(folder))
    rp = os.path.join(folder, f"{aid}_report.json")
    if not os.path.exists(rp):
        return
    rep = json.load(open(rp))
    rigged = bool(rep.get("checks", {}).get("rigged"))
    kit = category == "hastinapur_kit"
    dest = f"{ROOT}/{category}/{aid}"
    mats = []
    if not kit:
        tex = {}
        for k in ("BC", "ORM", "E"):
            p = os.path.join(folder, f"T_{aid}_{k}.png")
            if os.path.exists(p):
                tex[k] = import_texture(p, dest, k)
        master = master_prop(tex, "E" in tex)
        mi = at.create_asset(f"MI_{aid}", dest, unreal.MaterialInstanceConstant,
                             unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, master)
        mel.set_material_instance_texture_parameter_value(mi, "BaseColor", tex["BC"])
        mel.set_material_instance_texture_parameter_value(mi, "ORM", tex["ORM"])
        if "E" in tex:
            mel.set_material_instance_texture_parameter_value(mi, "Emissive", tex["E"])
        eal.save_loaded_asset(mi)
        mats = [mi]
    objs = import_file(os.path.join(folder, f"SM_{aid}.fbx"), dest, fbx_options(rigged, bool(rep["after"].get("ucx"))))
    mesh = next((o for o in objs if isinstance(o, (unreal.StaticMesh, unreal.SkeletalMesh))), objs[0])
    if isinstance(mesh, unreal.StaticMesh):
        for i, m in enumerate(mats):
            mesh.set_material(i, m)
        if kit:
            for i, sm in enumerate(mesh.get_editor_property("static_materials")):
                mesh.set_material(i, kit_instance(sm.get_editor_property("material_slot_name")))
        if not rep["after"].get("ucx"):
            bs = mesh.get_editor_property("body_setup")
            if bs:
                bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        if rep["after"]["tris"] > 100000:
            ns = mesh.get_editor_property("nanite_settings")
            ns.enabled = True
            mesh.set_editor_property("nanite_settings", ns)
        else:
            add_lods(mesh, folder, aid, False)
    else:
        mats_prop = mesh.get_editor_property("materials")
        for slot in mats_prop:
            slot.set_editor_property("material_interface", mats[0])
        mesh.set_editor_property("materials", mats_prop)
        add_lods(mesh, folder, aid, True)
    eal.save_loaded_asset(mesh)
    unreal.log(f"studio finish imported: {dest}/SM_{aid}")


src = sys.argv[1]
only = set(sys.argv[2:])
for cat in sorted(os.listdir(src)):
    if only and cat not in only:
        continue
    cdir = os.path.join(src, cat)
    for aid in sorted(os.listdir(cdir)):
        try:
            import_asset(os.path.join(cdir, aid), cat)
        except Exception as e:
            unreal.log_error(f"{cat}/{aid}: {e}")
