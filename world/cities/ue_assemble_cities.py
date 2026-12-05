"""Assemble the procedural cities (Dwaraka, Indraprastha, Vrindavan) in the open Unreal editor.

Run inside Unreal Python. Set WORLDS below or the env var MB_WORLDS="dwaraka,vrindavan".
For each world it:
  1. creates (or reopens) /Game/Cities/<World>/L_<World>
  2. imports every SM_*.fbx from ~/MahabharatBuild/<world>/kit with Nanite on
  3. maps the MAT_* slots to shared master materials
  4. places layout.json as one instanced actor per kit piece
  5. adds sun, sky atmosphere, sky light, height fog, post process and the check camera from scene.json
Safe to re-run: it deletes the CITY_ actors it made before.
"""
import json
import math
import os

import unreal

BUILD = os.path.join(os.path.expanduser("~"), "MahabharatBuild").replace("\\", "/")
WORLDS = [w for w in os.environ.get("MB_WORLDS", "dwaraka,indraprastha,vrindavan").split(",") if w]
MAT_DIR = "/Game/Cities/Materials"

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

# slot: base colour, roughness, metallic
MATS = {
    "Marble": ((0.88, 0.83, 0.74), 0.32, 0.0), "Sandstone": ((0.62, 0.45, 0.30), 0.85, 0.0),
    "Gold": ((1.0, 0.55, 0.12), 0.3, 1.0), "Malachite": ((0.03, 0.26, 0.13), 0.15, 0.0),
    "Saffron": ((0.92, 0.40, 0.05), 0.7, 0.0), "Red": ((0.50, 0.06, 0.04), 0.7, 0.0),
    "Wood": ((0.24, 0.13, 0.06), 0.7, 0.0), "Bronze": ((0.45, 0.30, 0.15), 0.35, 1.0),
    "Water": ((0.0, 0.30, 0.32), 0.04, 0.0), "Foliage": ((0.07, 0.20, 0.04), 0.6, 0.0),
    "Bark": ((0.16, 0.10, 0.06), 0.9, 0.0), "Moss": ((0.30, 0.33, 0.20), 0.9, 0.0),
    "Ground": ((0.42, 0.33, 0.22), 0.95, 0.0), "Grass": ((0.13, 0.25, 0.06), 0.9, 0.0),
    "Blue": ((0.05, 0.16, 0.45), 0.5, 0.0),
}
WATER_TINT = {"vrindavan": (0.06, 0.16, 0.13)}
# low-sun worlds need extra exposure and sky fill in Unreal to read like the concepts
EXPOSURE_EXTRA = {"indraprastha": 1.6, "vrindavan": 2.0}
SKYLIGHT = {"indraprastha": 2.5, "vrindavan": 3.0}


def log(msg):
    unreal.log(f"[cities] {msg}")
    print(f"[cities] {msg}")


def master(name, rgb, rough, metal):
    path = f"{MAT_DIR}/M_City_{name}"
    if eal.does_asset_exist(path):
        return eal.load_asset(path)
    m = tools.create_asset(f"M_City_{name}", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1))
    # world-space noise to break up flat colour, like the Blender materials
    n = mel.create_material_expression(m, unreal.MaterialExpressionNoise, -600, 200)
    n.set_editor_property("scale", 0.004)
    n.set_editor_property("output_min", 0.82)
    n.set_editor_property("output_max", 1.12)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 50)
    mel.connect_material_expressions(c, "", mul, "A")
    mel.connect_material_expressions(n, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    for value, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 350), (metal, unreal.MaterialProperty.MP_METALLIC, 450)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, y)
        k.set_editor_property("r", value)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    eal.save_asset(path)
    return m


def import_fbx(fbx, dest, name):
    t = unreal.AssetImportTask()
    t.filename = fbx
    t.destination_path = dest
    t.destination_name = name
    t.automated = True
    t.replace_existing = True
    t.save = True
    ui = unreal.FbxImportUI()
    ui.import_mesh = True
    ui.import_materials = False
    ui.import_textures = False
    ui.import_as_skeletal = False
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = False
    ui.static_mesh_import_data.generate_lightmap_u_vs = False
    t.options = ui
    tools.import_asset_tasks([t])
    return eal.load_asset(f"{dest}/{name}")


def finish_mesh(sm, mats, world):
    ns = sm.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", True)
    sm.set_editor_property("nanite_settings", ns)
    for i, slot in enumerate(sm.static_materials):
        key = str(slot.material_slot_name).replace("MAT_", "").split(".")[0].split("_")[0]
        if key == "Water" and world in WATER_TINT:
            sm.set_material(i, mats[f"Water_{world}"])
        elif key in mats:
            sm.set_material(i, mats[key])
    eal.save_asset(sm.get_path_name().split(".")[0])


def ue_loc(x, y, z):
    return unreal.Vector(x * 100.0, -y * 100.0, z * 100.0)


def rot_from_dir(dx, dy, dz):
    """Blender direction -> Unreal rotator."""
    ux, uy, uz = dx, -dy, dz
    yaw = math.degrees(math.atan2(uy, ux))
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, uz / max(1e-6, math.sqrt(ux * ux + uy * uy + uz * uz))))))
    return unreal.Rotator(0, pitch, yaw)


def spawn_instanced(label, folder, mesh, transforms):
    actor = actor_sub.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = sds.k2_gather_subobject_data_for_instance(actor)[0]
    params = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None)
    handle, fail = sds.add_new_subobject(params)
    if not fail.is_empty():
        raise RuntimeError(f"could not add ISM component for {label}: {fail}")
    bfl = unreal.SubobjectDataBlueprintFunctionLibrary
    data = bfl.get_data(handle)
    comp = bfl.get_associated_object(data) if hasattr(bfl, "get_associated_object") else bfl.get_object(data)
    comp.set_static_mesh(mesh)
    comp.add_instances(transforms, False)
    return actor


def environment(world, scene, folder):
    sun_cfg = scene.get("sun", {"dir_to_sun": [0, -0.5, 0.8], "rgb": [1, 0.95, 0.85], "energy": 3})
    s = sun_cfg["dir_to_sun"]
    sun = actor_sub.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 50000), rot_from_dir(-s[0], -s[1], -s[2]))
    sun.set_actor_label(f"CITY_{world}_Sun")
    sun.set_folder_path(folder)
    lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_editor_property("intensity", 8.0)
    lc.set_light_color(unreal.LinearColor(*sun_cfg["rgb"][:3], 1))
    lc.set_editor_property("atmosphere_sun_light", True)
    for cls, label in ((unreal.SkyAtmosphere, "Sky"), (unreal.SkyLight, "SkyLight")):
        a = actor_sub.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
        a.set_actor_label(f"CITY_{world}_{label}")
        a.set_folder_path(folder)
        if cls is unreal.SkyLight:
            slc = a.get_component_by_class(unreal.SkyLightComponent)
            slc.set_editor_property("real_time_capture", True)
            slc.set_editor_property("intensity", SKYLIGHT.get(world, 1.0))
    fog = actor_sub.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.set_actor_label(f"CITY_{world}_Fog")
    fog.set_folder_path(folder)
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    dens = {"dwaraka": 0.006, "indraprastha": 0.02, "vrindavan": 0.06}.get(world, 0.02)
    fc.set_editor_property("fog_density", dens)
    fc.set_editor_property("fog_height_falloff", 0.15)
    fc.set_editor_property("enable_volumetric_fog", True)
    pp = actor_sub.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    pp.set_actor_label(f"CITY_{world}_Post")
    pp.set_folder_path(folder)
    pp.set_editor_property("unbound", True)
    st = pp.get_editor_property("settings")
    st.set_editor_property("override_auto_exposure_method", True)
    st.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    st.set_editor_property("override_auto_exposure_bias", True)
    st.set_editor_property("auto_exposure_bias", 11.0 + scene.get("exposure", 0.0) + EXPOSURE_EXTRA.get(world, 0.0))
    pp.set_editor_property("settings", st)
    cam = scene.get("camera")
    if cam:
        c = actor_sub.spawn_actor_from_class(unreal.CineCameraActor, ue_loc(*cam["loc"]), rot_from_dir(*cam["fwd"]))
        c.set_actor_label(f"CITY_{world}_CheckCam")
        c.set_folder_path(folder)
        c.get_cine_camera_component().set_editor_property("current_focal_length", cam["lens"])


def build(world):
    src = f"{BUILD}/{world}"
    title = world.capitalize()
    level = f"/Game/Cities/{title}/L_{title}"
    if eal.does_asset_exist(level):
        level_sub.load_level(level)
    else:
        level_sub.new_level(level)
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith("CITY_"):
            actor_sub.destroy_actor(a)

    mats = {k: master(k, *v) for k, v in MATS.items()}
    if world in WATER_TINT:
        mats[f"Water_{world}"] = master(f"Water_{world}", WATER_TINT[world], 0.04, 0.0)

    kit = {}
    failed = []
    rows = json.load(open(f"{src}/kit/manifest.json", encoding="utf8"))
    with unreal.ScopedSlowTask(len(rows), f"Importing {title}") as task:
        task.make_dialog(True)
        for row in rows:
            task.enter_progress_frame(1)
            try:
                sm = import_fbx(f"{src}/kit/{row['fbx']}", f"/Game/Cities/{title}/Kit", f"SM_{title}_{row['name']}")
                finish_mesh(sm, mats, world)
                kit[row["name"]] = sm
            except Exception as exc:  # keep going so one bad piece cannot stop the build
                failed.append((row["name"], str(exc)[:160]))

    groups = {}
    for p in json.load(open(f"{src}/layout.json", encoding="utf8")):
        groups.setdefault(p["piece"], []).append(p)
    placed = 0
    for name, items in groups.items():
        if name not in kit:
            continue
        ts = [unreal.Transform(ue_loc(p["x"], p["y"], p["z"]), unreal.Rotator(0, 0, -p["yaw"]), unreal.Vector(p["s"], p["s"], p["s"])) for p in items]
        spawn_instanced(f"CITY_{world}_{name}", f"Cities/{title}/{name.split('_')[0]}", kit[name], ts)
        placed += len(ts)

    scene = json.load(open(f"{src}/scene.json", encoding="utf8")) if os.path.exists(f"{src}/scene.json") else {}
    environment(world, scene, f"Cities/{title}/Env")
    level_sub.save_current_level()
    result = {"world": world, "level": level, "kit": len(kit), "instances": placed, "failed": failed}
    log(json.dumps(result))
    return result


results = [build(w) for w in WORLDS]
print("CITIES_DONE", json.dumps(results))
