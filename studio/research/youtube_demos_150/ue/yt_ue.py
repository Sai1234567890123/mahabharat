"""Unreal 5.8 side of the YouTube-study demos, run inside the MahabharataWorld editor.

Every demo gets its own level under /Game/YouTubeDemos so nothing touches the city levels:
  L_YT_<id>       the five Unreal scripts from the study (032, 039, 061, 073, 106), adapted to this project
  L_YT_Scenes     Blender demo scenes brought over as glTF, one bay each
  L_YT_Gallery    a walk-through gallery: one lit card per demo with its Blender render and title
Screenshots go to youtube_demos/out_ue/<name>.png through SceneCapture2D (works with the editor in the background).

Use from the editor or remote Python:
  import importlib, sys; sys.path.insert(0, r"C:/Users/dharm/MahabharatBuild/youtube_demos/ue"); import yt_ue
  yt_ue.make_level("L_YT_032"); ...
"""
import glob
import json
import math
import os
import re

import unreal

ROOT = r"C:/Users/dharm/MahabharatBuild/youtube_demos"
SRC = ROOT + "/src/demos"
OUT = ROOT + "/out"
SHOTS = ROOT + "/out_ue"
GAME = "/Game/YouTubeDemos"
os.makedirs(SHOTS, exist_ok=True)

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


# ---------------------------------------------------------------- levels
def make_level(name, floor_m=400, sun_pitch=-35.0, sun_yaw=-30.0):
    """New empty level with the series' daylight: warm sun, sky atmosphere, sky light, light fog, earth floor."""
    path = f"{GAME}/Levels/{name}"
    if eal.does_asset_exist(path):
        les.load_level(path)
        for a in eas.get_all_level_actors():
            eas.destroy_actor(a)
    else:
        les.new_level(path)
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(0, sun_pitch, sun_yaw))
    lc = sun.light_component
    lc.set_intensity(8.0)
    lc.set_light_color(unreal.LinearColor(1.0, 0.76, 0.48, 1.0))
    lc.set_editor_property("atmosphere_sun_light", True)
    sun.set_actor_label("KEY_sun")
    eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
    sky.light_component.set_editor_property("real_time_capture", True)
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.component.set_editor_property("fog_density", 0.004)
    floor = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(0, 0, -10))   # below the plan overlay (-2 cm)
    floor.set_actor_scale3d(unreal.Vector(floor_m, floor_m, 1))
    floor.static_mesh_component.set_material(0, color_material("M_YT_earth", (0.35, 0.25, 0.15)))
    floor.set_actor_label("Ground")
    return path


def save_level():
    les.save_current_level()


# ---------------------------------------------------------------- materials
def color_material(name, rgb, unlit=False):
    path = f"{GAME}/Materials/{name}"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    m = tools.create_asset(name, f"{GAME}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    if unlit:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
        r.set_editor_property("r", 0.8)
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def card_material():
    """Unlit card: texture parameter 'Tex' straight to emissive, so the render reads at its true values."""
    path = f"{GAME}/Materials/M_YT_Card"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    m = tools.create_asset("M_YT_Card", f"{GAME}/Materials", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
    t.set_editor_property("parameter_name", "Tex")
    mel.connect_material_property(t, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    eal.save_loaded_asset(m)
    return m


def import_texture(png, dest, name, reuse=False):
    if reuse and eal.does_asset_exist(f"{dest}/{name}"):
        return unreal.load_asset(f"{dest}/{name}")
    task = unreal.AssetImportTask()
    task.filename, task.destination_path, task.destination_name = png.replace("\\", "/"), dest, name
    task.automated, task.replace_existing, task.save = True, True, True
    tools.import_asset_tasks([task])
    return unreal.load_asset(f"{dest}/{name}")


# ---------------------------------------------------------------- capture
def capture(name, loc, look_at, fov=70.0, w=1280, h=720, bias=0.0):
    """SceneCapture2D still -> out_ue/<name>.png (HighResShot fails when the editor is not in front)."""
    loc = unreal.Vector(*loc) if not isinstance(loc, unreal.Vector) else loc
    look_at = unreal.Vector(*look_at) if not isinstance(look_at, unreal.Vector) else look_at
    rot = unreal.MathLibrary.find_look_at_rotation(loc, look_at)
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, loc, rot)
    cap.set_actor_label("CAP_" + name)
    rt = unreal.RenderingLibrary.create_render_target2d(world(), w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    comp = cap.capture_component2d
    comp.set_editor_property("fov_angle", fov)
    pp = comp.get_editor_property("post_process_settings")        # fixed exposure: a one-off capture has no eye adaptation
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_bias", bias),
                 ("auto_exposure_apply_physical_camera_exposure", False)):
        pp.set_editor_property("override_" + k, True); pp.set_editor_property(k, v)
    comp.set_editor_property("post_process_settings", pp)
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world(), rt, SHOTS, name + ".png")
    eas.destroy_actor(cap)
    return f"{SHOTS}/{name}.png"


# ---------------------------------------------------------------- the five study scripts
def run_study_script(rel, repl):
    """Exec a study script with its hard-coded paths swapped for this project's ones."""
    src = open(f"{SRC}/{rel}", encoding="utf-8").read()
    for a, b in repl:
        if a not in src:
            raise RuntimeError(f"{rel}: patch target not found: {a!r}")
        src = src.replace(a, b)
    g = {"__name__": "__main__", "__file__": f"{SRC}/{rel}"}
    exec(compile(src, rel, "exec"), g)
    return g


def demo_032():
    make_level("L_YT_032")
    for i in range(6):                                  # two chariot rows to frame
        for side in (-1, 1):
            m = unreal.load_asset("/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot" if side < 0 else "/Game/Kurukshetra/Hero/SM_krk_bhishma_chariot")
            eas.spawn_actor_from_object(m, unreal.Vector(side * 1500, (i - 2.5) * 900, 0), unreal.Rotator(0, 0, 90 * side))
    run_study_script("032_free_virtual_camera/ue_vcam_setup.py", [
        ("les.load_level(LEVEL)\n", ""),
        ('SEQ_DIR = "/Game/Episodes/EP01/Takes"', f'SEQ_DIR = "{GAME}/Sequences"')])
    save_level()
    return capture("ue_032_vcam_view", (-4200, -9000, 180), (0, 0, 200), fov=73.7)


def demo_039():
    make_level("L_YT_039")
    if eal.does_asset_exist(f"{GAME}/Layout/M_PlanOverlay"):     # re-run: the study script creates it fresh
        eal.delete_asset(f"{GAME}/Layout/M_PlanOverlay")
    run_study_script("039_map_overlay_set_layout/ue_map_overlay_layout.py", [
        ('os.path.join(BUILD, r"plans\\hermitage_plan.png")', f'r"{OUT}/039/hermitage_plan.png"'),
        ('DEST = "/Game/Layout/Hermitage"', f'DEST = "{GAME}/Layout"')])
    save_level()
    return capture("ue_039_plan_overlay", (600, -1600, 1500), (0, 0, 0), fov=80)


def demo_061():
    make_level("L_YT_061")
    run_study_script("061_chariot_path_and_projection/ue_chariot_spline.py", [
        ('"/Game/KRK/Pandava/Chariots/krk_rank_chariot"', '"/Game/Kurukshetra/Hero/SM_krk_arjuna_chariot"'),
        ('SEQ_PATH, SEQ_NAME = "/Game/Episodes/EP01"', f'SEQ_PATH, SEQ_NAME = "{GAME}/Sequences"')])
    # a dotted trail so the spline shows in a still
    spl = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == "CHARIOT_SPLINE_Path")
    sc = spl.root_component
    L = sc.get_spline_length()
    ball = unreal.load_asset("/Engine/BasicShapes/Sphere")
    mat = color_material("M_YT_trail", (1.0, 0.6, 0.2), unlit=True)
    for i in range(40):
        p = sc.get_location_at_distance_along_spline(L * i / 39, unreal.SplineCoordinateSpace.WORLD)
        b = eas.spawn_actor_from_object(ball, p + unreal.Vector(0, 0, 20))
        b.set_actor_scale3d(unreal.Vector(0.4, 0.4, 0.4))
        b.static_mesh_component.set_material(0, mat)
        b.set_actor_label(f"CHARIOT_SPLINE_dot{i:02d}")
    save_level()
    return capture("ue_061_chariot_spline", (-2000 + 3500, -5200, 2400), (-2000, 0, 0), fov=75)


def demo_073():
    """Import the demo-149 bake maps and a few named textures, then let the study script fix sRGB/compression."""
    dest = f"{GAME}/Textures073"
    pngs = sorted(glob.glob(f"{OUT}/149/**/*.png", recursive=True))[:6]
    made = []
    for p in pngs:
        n = re.sub(r"[^A-Za-z0-9_]", "_", os.path.splitext(os.path.basename(p))[0])
        made.append(import_texture(p, dest, "T_" + n))
    # make sure each suffix class is present for the check
    for suffix in ("_n", "_rough", "_ao"):
        src = pngs[0] if pngs else f"{OUT}/146/result.png"
        made.append(import_texture(src, dest, "T_demo073" + suffix))
    before = {t.get_name(): (t.get_editor_property("srgb"), str(t.get_editor_property("compression_settings"))) for t in made if t}
    run_study_script("073_prop_sheet_review_loop/ue_texture_srgb_fix.py", [('ROOT = "/Game/Hermitage"', f'ROOT = "{dest}"')])
    after = {}
    for n in before:
        t = unreal.load_asset(f"{dest}/{n}")
        after[n] = (t.get_editor_property("srgb"), str(t.get_editor_property("compression_settings")))
    rep = {n: {"before": before[n], "after": after[n]} for n in before}
    json.dump(rep, open(f"{SHOTS}/ue_073_texture_fix.json", "w"), indent=2)
    return rep


def demo_106():
    make_level("L_YT_106")
    fbx = glob.glob(f"{OUT}/106/**/*.fbx", recursive=True)
    if not fbx:
        raise RuntimeError("106: run build_from_plan.py first (no FBX in out/106)")
    g = run_study_script("106_plan_to_set_agent_loop/ue_place_from_plan.py", [
        ('FBX = r"C:\\Users\\dharm\\MahabharatBuild\\demo106\\SM_kusa_hut.fbx"', f'FBX = r"{fbx[0]}"'),
        ('PLAN = r"C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\106_plan_to_set_agent_loop\\hut_plan.json"',
         f'PLAN = r"{SRC}/106_plan_to_set_agent_loop/hut_plan.json"'),
        ('DEST = "/Game/Hermitage/Proc"', f'DEST = "{GAME}/Proc"'),
        ('r"C:\\Users\\dharm\\MahabharatBuild\\demo106", "ue_check_kusa_hut.png"', f'r"{SHOTS}", "ue_106_kusa_hut.png"')])
    save_level()
    return f"{SHOTS}/ue_106_kusa_hut.png"


# ---------------------------------------------------------------- Blender scenes as glTF
def import_gltf(path, dest):
    task = unreal.AssetImportTask()
    task.filename, task.destination_path = path.replace("\\", "/"), dest
    task.automated, task.replace_existing, task.save = True, True, True
    tools.import_asset_tasks([task])
    return [p for p in eal.list_assets(dest, recursive=True)]


def scenes_level(glbs):
    """glbs: list of (id, title, path). Each scene lands in its own 60 m bay along +X with a sign."""
    make_level("L_YT_Scenes", floor_m=2000)
    placed = []
    for i, (did, title, path) in enumerate(glbs):
        dest = f"{GAME}/Scenes/S{did}"
        assets = import_gltf(path, dest)
        origin = unreal.Vector(i * 6000, 0, 0)
        for a in assets:
            obj = unreal.load_asset(a)
            if isinstance(obj, unreal.StaticMesh):
                act = eas.spawn_actor_from_object(obj, origin)
                act.set_folder_path(f"Scenes/{did}")
        sign = eas.spawn_actor_from_class(unreal.TextRenderActor, origin + unreal.Vector(0, -2500, 400), unreal.Rotator(0, 0, 90))
        tc = sign.text_render
        tc.set_text(f"{did}  {title}")
        tc.set_editor_property("world_size", 160)
        tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        placed.append((did, origin))
    save_level()
    return placed


# ---------------------------------------------------------------- gallery
def gallery(cards, cols=10, w_cm=640.0, h_cm=360.0, gap=160.0):
    """cards: list of (id, title, png). Cards stand on a long floor in rows, each with its label below."""
    make_level("L_YT_Gallery", floor_m=1200, sun_pitch=-50)
    base = card_material()
    plane = unreal.load_asset("/Engine/BasicShapes/Plane")
    for k, (did, title, png) in enumerate(cards):
        name = "T_YT_" + re.sub(r"[^A-Za-z0-9_]", "_", did)
        tex = import_texture(png, f"{GAME}/Gallery/Tex", name, reuse=True)
        mi_name = "MI_YT_" + re.sub(r"[^A-Za-z0-9_]", "_", did)
        mi_path = f"{GAME}/Gallery/{mi_name}"
        mi = unreal.load_asset(mi_path) if eal.does_asset_exist(mi_path) else tools.create_asset(
            mi_name, f"{GAME}/Gallery", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", base)
        mel.set_material_instance_texture_parameter_value(mi, "Tex", tex)
        eal.save_loaded_asset(mi)
        r, c = divmod(k, cols)
        x, y, z = -c * (w_cm + gap), r * 1400.0, 330.0          # seen from -Y, +X runs right-to-left
        card = eas.spawn_actor_from_object(plane, unreal.Vector(x, y, z), unreal.Rotator(roll=90, pitch=0, yaw=180))   # face -Y, where the walkway and labels are
        card.set_actor_scale3d(unreal.Vector(w_cm / 100.0, h_cm / 100.0, 1))
        card.static_mesh_component.set_material(0, mi)
        card.set_actor_label(f"CARD_{did}")
        card.set_folder_path(f"Gallery/Row{r:02d}")
        lab = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y - 5, 110), unreal.Rotator(0, 0, -90))
        lab.text_render.set_text(f"{did}  {title[:38]}")
        lab.text_render.set_editor_property("world_size", 34)
        lab.text_render.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        lab.set_actor_label(f"LABEL_{did}")
        lab.set_folder_path(f"Gallery/Row{r:02d}")
    save_level()
    return len(cards)
