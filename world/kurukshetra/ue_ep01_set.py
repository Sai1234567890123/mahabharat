"""EP01 duel set (Arjuna vs Karna, Kurukshetra day 17): run inside Unreal.

1. Copies L_Kurukshetra to /Game/Episodes/EP01/L_EP01_Duel (the dawn level stays untouched).
2. Clears the dawn heroes and cameras, places Arjuna's and Karna's chariot teams 110 m apart in the empty strip.
3. Relights for the studio-cut-b bible: low hot sun behind the Kaurava side, burnt-orange sky, red dust.
4. Adds the mud pit under Karna's left wheel (S19, S20).
5. Creates one CineCamera per shot (EP01_S01..S24) from the framing table below, read from shots.json.
Re-running rebuilds everything labelled EP01_.
Units: metres in Unreal axes (X forward, Y right). Kit meshes face +Y at yaw 0, so Arjuna is yaw 0 (faces +Y) and Karna yaw 180 (faces -Y), both on X = 0.
"""
import json
import math
import os

import unreal

SRC_LEVEL = "/Game/Kurukshetra/L_Kurukshetra"
LEVEL = "/Game/Episodes/EP01/L_EP01_Duel"
BUILD = os.path.join(os.path.expanduser("~"), "MahabharatBuild").replace("\\", "/")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

A_POS = (0.0, -55.0)   # Arjuna's chariot
K_POS = (0.0, 55.0)    # Karna's chariot
WHEEL_L = (-1.3, 55.0)  # Karna's left wheel (he faces -Y, so his left is -X)

# shot: camera position, look-at target (metres), focal length (mm); from shots.json size/angle/lens
CAMS = {
    "S01": ((-150, 0, 0.5), (0, 0, 4), 24), "S02": ((-14, -55, 2.6), (0, -55, 2.4), 50),
    "S03": ((-14, 55, 2.6), (0, 55, 2.4), 50), "S04": ((-3, -47, 2.9), (0, -55, 3.6), 85),
    "S05": ((-3, 47, 2.9), (0, 55, 3.6), 85), "S06": ((-105, 0, 3), (0, 0, 3), 35),
    "S07": ((-2, 0, 3.2), (0, 0, 3.2), 100), "S08": ((0.5, 45, 1.0), (0, 55, 3.2), 28),
    "S09": ((-1.5, -63, 4.2), (0, 55, 3), 28), "S10": ((0, 0, 160), (0, 0.5, 0), 24),
    "S11": ((-2, -10, 3.5), (0, 55, 3.2), 18), "S12": ((-5, -55, 3.6), (0, -55, 3.6), 85),
    "S13": ((0.3, -48, 2.8), (0, -53.6, 2.7), 50), "S14": ((-4, 48, 3.2), (0, 55, 3.4), 50),
    "S15": ((-30, 10, 1.0), (0, 10, 2), 24), "S16": ((-6, -44, 1.0), (0, -55, 2.2), 28),
    "S17": ((-5, -55, 3.1), (0, -55, 3.8), 85), "S18": ((0.3, -48, 1.6), (0, -55, 3.4), 35),
    "S19": ((-5, 50, 0.3), (-1.3, 55, 0.8), 24), "S20": ((-6, 48, 1.2), (-1.6, 55, 1.4), 35),
    "S21": ((-9, -55, 3.0), (0, -55, 3.2), 50), "S22": ((0.3, -50, 3.6), (0, -55, 3.6), 85),
    "S23": ((-30, 30, 1.0), (0, 50, 2), 24), "S24": ((0, -75, 2.0), (0, 60, 6), 24),
}


def v(x, y, z=0.0):
    return unreal.Vector(x * 100, y * 100, z * 100)


def look_rot(cam, tgt):
    dx, dy, dz = (tgt[i] - cam[i] for i in range(3))
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return unreal.Rotator(0, max(-89.9, pitch), yaw)


def load(path):
    return eal.load_asset(path)


def mud_material():
    path = "/Game/Episodes/EP01/M_EP01_Mud"
    if eal.does_asset_exist(path):
        return load(path)
    m = tools.create_asset("M_EP01_Mud", "/Game/Episodes/EP01", unreal.Material, unreal.MaterialFactoryNew())
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.11, 0.07, 0.045, 1))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
    r.set_editor_property("r", 0.35)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_asset(path)
    return m


def import_pit():
    t = unreal.AssetImportTask()
    t.filename = f"{BUILD}/ep01/SM_ep01_mud_pit.fbx"
    t.destination_path = "/Game/Episodes/EP01"
    t.destination_name = "SM_ep01_mud_pit"
    t.automated = True
    t.replace_existing = True
    t.save = True
    ui = unreal.FbxImportUI()
    ui.import_mesh = True
    ui.import_materials = False
    ui.import_textures = False
    ui.static_mesh_import_data.combine_meshes = True
    t.options = ui
    tools.import_asset_tasks([t])
    sm = load("/Game/Episodes/EP01/SM_ep01_mud_pit")
    sm.set_material(0, mud_material())
    eal.save_asset("/Game/Episodes/EP01/SM_ep01_mud_pit")
    return sm


def put(mesh, label, x, y, z=0.0, yaw=0.0, folder="EP01/Set", scale=1.0):
    a = eas.spawn_actor_from_object(mesh, v(x, y, z), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a


def main():
    # duplicate_asset on a .umap crashed the 5.8 editor (old world kept alive on load), so do a Save As instead
    if eal.does_asset_exist(LEVEL):
        ls.load_level(LEVEL)
    else:
        ls.load_level(SRC_LEVEL)
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world.get_path_name().startswith(LEVEL):
        raise RuntimeError(f"refusing to edit {world.get_path_name()}: expected {LEVEL}")
    drop = ("KRK_CAM_", "KRK3D_Arjuna_", "KRK3D_Bhishma_", "KRK3D_Duryodhana_", "KRK3D_Kaurava_DrumCart", "KRK3D_Pandava_ApeStandard", "EP01_")
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(drop):
            eas.destroy_actor(a)

    k = "/Game/Kurukshetra/Hero"
    meshes = {n: load(p) for n, p in {
        "a_car": f"{k}/SM_krk_arjuna_chariot", "a_team": f"{k}/SM_krk_horse_team", "ape": f"{k}/SM_krk_ape_banner",
        "k_car": f"{k}/SM_krk_rank_chariot_red", "k_team": f"{k}/SM_krk_horse_team_dark",
        "k_std": "/Game/Kurukshetra/Proc/SM_KRK_BannerPole_Red_Tall"}.items()}
    missing = [n for n, m in meshes.items() if m is None]
    if missing:  # fall back to a search by name if an asset moved
        for n in missing:
            short = {"a_car": "SM_krk_arjuna_chariot", "a_team": "SM_krk_horse_team", "ape": "SM_krk_ape_banner",
                     "k_car": "SM_krk_rank_chariot_red", "k_team": "SM_krk_horse_team_dark", "k_std": "SM_KRK_BannerPole_Red_Tall"}[n]
            hits = [p for p in eal.list_assets("/Game/Kurukshetra", recursive=True) if p.split("/")[-1].split(".")[0] == short]
            meshes[n] = load(hits[0].split(".")[0]) if hits else None

    put(meshes["a_car"], "EP01_Arjuna_Chariot", *A_POS, 0.0, 0.0, "EP01/Arjuna")
    put(meshes["a_team"], "EP01_Arjuna_Team", *A_POS, 0.0, 0.0, "EP01/Arjuna")
    if meshes["ape"]:
        put(meshes["ape"], "EP01_Arjuna_ApeBanner", A_POS[0], A_POS[1] - 2.2, 0.0, 0.0, "EP01/Arjuna")
    put(meshes["k_car"], "EP01_Karna_Chariot", *K_POS, 0.0, 180.0, "EP01/Karna")
    put(meshes["k_team"], "EP01_Karna_Team", *K_POS, 0.0, 180.0, "EP01/Karna")
    if meshes["k_std"]:
        put(meshes["k_std"], "EP01_Karna_Standard", K_POS[0], K_POS[1] + 2.2, 0.0, 180.0, "EP01/Karna")
    put(import_pit(), "EP01_Karna_MudPit", *WHEEL_L, 0.0, 0.0, "EP01/Karna")

    # day-17 light: low hot sun behind the Kaurava side (+Y), raking across the field
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab == "KRK_ENV_Sun":
            a.set_actor_rotation(unreal.Rotator(0, -9.0, -120.0), False)
            lc = a.get_component_by_class(unreal.DirectionalLightComponent)
            lc.set_editor_property("intensity", 9.0)
            lc.set_light_color(unreal.LinearColor(1.0, 0.55, 0.26, 1))
        elif lab == "KRK_ENV_DustFog":
            fc = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            fc.set_editor_property("fog_density", 0.035)
            fc.set_editor_property("fog_height_falloff", 0.25)
            fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.85, 0.36, 0.16, 1))
            fc.set_editor_property("volumetric_fog_albedo", unreal.Color(235, 140, 90, 255))

    # cameras
    names = {}
    shots_path = f"{BUILD}/ep01_shots.json"
    if os.path.exists(shots_path):
        with open(shots_path, encoding="utf8") as fh:
            names = {s["id"]: s.get("action", "") for s in json.load(fh)["shots"]}
    for sid, (cam, tgt, focal) in CAMS.items():
        c = eas.spawn_actor_from_class(unreal.CineCameraActor, v(*cam), look_rot(cam, tgt))
        c.set_actor_label(f"EP01_{sid}")
        c.set_folder_path("EP01/Cameras")
        cc = c.get_cine_camera_component()
        fb = cc.get_editor_property("filmback")
        fb.set_editor_property("sensor_width", 36.0)
        fb.set_editor_property("sensor_height", 15.06)  # 2.39:1
        cc.set_editor_property("filmback", fb)
        cc.set_editor_property("current_focal_length", float(focal))
        fs = cc.get_editor_property("focus_settings")
        fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
        cc.set_editor_property("focus_settings", fs)
        if sid in names:
            c.tags = [unreal.Name(names[sid][:60])]
    ls.save_current_level()
    print("EP01_SET_DONE", json.dumps({"level": LEVEL, "cameras": len(CAMS), "missing_meshes": [n for n, m in meshes.items() if m is None]}))


main()
