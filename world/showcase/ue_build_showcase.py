"""Build /Game/Showcase/L_AssetShowcase: one 15-second camera move past every asset pack.

Each content pack (Fab installs, Megascans, our own Hastinapur / Kurukshetra / city kits)
gets a cluster of up to MAX_PER_PACK meshes, alternating left and right of an avenue.
Niagara packs get a few effects along the centre line. Run inside the Unreal Editor.
"""

import math
import random
from collections import defaultdict

import unreal

LEVEL = "/Game/Showcase/L_AssetShowcase"
SEQ_DIR, SEQ_NAME = "/Game/Showcase", "LS_AssetShowcase"
CFG_NAME = "MRQ_AssetShowcase_Lumen"
FPS, SECONDS = 24, 15
SPACING = 650.0  # cm along the avenue per pack cluster (v2: tighter)
MAX_PER_PACK = 7
SKIP_ROOTS = ("/Game/MSPresets", "/Game/ForestRuins", "/Game/Showcase", "/Game/Forest")
VFX_PACKS = (
    "/Game/Free_Magic",
    "/Game/Free_Spells",
    "/Game/M5VFXVOL2",
    "/Game/_SplineVFX",
    "/Game/Basic_VFX",
    "/Game/AbsorbtionFX",
)
PER_PACK = {"/Game/Hastinapur": 14, "/Game/Kurukshetra": 10, "/Game/Cities": 10}

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()


def pack_of(path):
    parts = path.split("/")
    if path.startswith("/Game/Fab/Megascans"):
        return "/".join(parts[:5])
    if path.startswith("/Game/Fab/"):
        return "/".join(parts[:4])
    return "/".join(parts[:3])


def inventory():
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    meshes, fx = defaultdict(list), defaultdict(list)
    for ad in reg.get_assets_by_path("/Game", recursive=True):
        p = str(ad.package_name)
        if p.startswith(SKIP_ROOTS) or "/Fab/Materials" in p:
            continue
        c = str(ad.asset_class_path.asset_name)
        if c == "StaticMesh" and not p.startswith(VFX_PACKS):
            meshes[pack_of(p)].append(p)
        elif c == "NiagaraSystem":
            fx[pack_of(p)].append(p)
    return meshes, fx


def pick_meshes(paths, rng, limit=MAX_PER_PACK):
    """Up to MAX_PER_PACK prop-sized meshes (0.3 m to 25 m), spread across the pack."""
    good = []
    for p in sorted(paths)[:400]:
        name = p.lower()
        if any(
            k in name
            for k in ("lod", "_proxy", "billboard", "collision", "ucx_", "plane_")
        ):
            continue
        good.append(p)
    rng.shuffle(good)
    out = []
    for p in good:
        m = eal.load_asset(p)
        if not m:
            continue
        bb = m.get_bounding_box()
        size = max(bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z)
        if 30 <= size <= 6000:
            out.append((m, bb))
        if len(out) >= limit:
            break
    return out


def spawn(cls, loc, rot=(0, 0, 0), label=None):
    a = eas.spawn_actor_from_class(
        cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1])
    )
    if label:
        a.set_actor_label(label)
    return a


def lighting(length):
    sun = spawn(unreal.DirectionalLight, (0, 0, 3000), (-22, -60, 0), "Sun")
    sc = sun.light_component
    sc.set_intensity(5.0)
    sc.set_light_color(unreal.LinearColor(1.0, 0.82, 0.62))
    sc.set_editor_property("atmosphere_sun_light", True)
    sc.set_editor_property("enable_light_shaft_bloom", True)
    sc.set_editor_property("bloom_scale", 0.08)
    spawn(unreal.SkyAtmosphere, (0, 0, 0), label="Sky")
    sky = spawn(unreal.SkyLight, (0, 0, 500), label="SkyLight")
    sky.light_component.set_editor_property("real_time_capture", True)
    fog = spawn(unreal.ExponentialHeightFog, (0, length / 2, -100), label="Mist")
    fc = fog.component
    fc.set_editor_property("fog_density", 0.06)
    fc.set_editor_property("fog_height_falloff", 0.25)
    fc.set_editor_property("start_distance", 1500.0)
    fc.set_editor_property(
        "fog_inscattering_luminance", unreal.LinearColor(0.35, 0.45, 0.55)
    )
    pp = spawn(unreal.PostProcessVolume, (0, 0, 0), label="Grade")
    pp.set_editor_property("unbound", True)
    s = pp.settings
    grade = {
        "color_gain_highlights": unreal.Vector4(1.12, 1.0, 0.82, 1.0),
        "color_gain_shadows": unreal.Vector4(0.85, 0.97, 1.1, 1.0),
        "color_contrast": unreal.Vector4(1.0, 1.0, 1.0, 1.08),
        "vignette_intensity": 0.45,
    }
    for k, v in grade.items():
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    pp.set_editor_property("settings", s)

    plane = eal.load_asset("/Engine/BasicShapes/Plane")
    g = eas.spawn_actor_from_object(
        plane, unreal.Vector(0, length / 2, 0), unreal.Rotator()
    )
    g.set_actor_scale3d(unreal.Vector(120, length / 100 + 120, 1))
    g.set_actor_label("Ground")
    floor = "/Game/Fab/Megascans/Surfaces/Jungle_Floor_wdjkeed/Medium/wdjkeed_tier_2/Materials/MI_wdjkeed"
    if eal.does_asset_exist(floor):
        g.static_mesh_component.set_material(0, eal.load_asset(floor))


def build(seed=21):
    rng = random.Random(seed)
    meshes, fx = inventory()
    packs = sorted(meshes)
    length = SPACING * (len(packs) + 2)

    if not eal.does_directory_exist(SEQ_DIR):
        eal.make_directory(SEQ_DIR)
    if eal.does_asset_exist(LEVEL):
        les.load_level(LEVEL)
        for a in eas.get_all_level_actors():
            eas.destroy_actor(a)
    else:
        les.new_level(LEVEL)
    lighting(length)

    report = {}
    for i, pack in enumerate(packs):
        side = -1 if i % 2 == 0 else 1
        y0 = SPACING * (i + 1)
        picked = pick_meshes(meshes[pack], rng, PER_PACK.get(pack, MAX_PER_PACK))
        report[pack] = len(picked)
        x_cursor = side * 420.0
        for j, (m, bb) in enumerate(picked):
            w = bb.max.x - bb.min.x
            # no random yaw, and offset by the real bounds so nothing pokes into the camera lane
            x = x_cursor - bb.min.x if side > 0 else x_cursor - bb.max.x
            y = y0 + (j % 2) * 260 - 130
            a = eas.spawn_actor_from_object(
                m, unreal.Vector(x, y, -bb.min.z), unreal.Rotator()
            )
            a.set_actor_label(f"{pack.split('/')[-1]}_{j}")
            a.set_folder_path(pack.split("/")[-1])
            x_cursor = x_cursor + side * (w + 100)

    # Niagara effects along the centre line, spread across the avenue
    fx_items = []
    for pack in sorted(fx):
        for p in sorted(fx[pack])[:3]:
            fx_items.append(p)
    step = length / (len(fx_items) + 1) if fx_items else 0
    for k, p in enumerate(fx_items):
        sysa = eal.load_asset(p)
        if not sysa:
            continue
        a = eas.spawn_actor_from_object(
            sysa,
            unreal.Vector(320 if k % 2 else -320, step * (k + 1), 40),
            unreal.Rotator(),
        )
        a.set_actor_label("FX_" + p.split("/")[-1])
        a.set_folder_path("FX")
    report["_fx"] = len(fx_items)

    cam = spawn(unreal.CineCameraActor, (0, -600, 260), (-4, 90, 0), "Shot_Showcase")
    cam.get_cine_camera_component().set_editor_property("current_focal_length", 20.0)
    make_sequence(cam, length)
    make_config()
    les.save_current_level()
    eal.save_directory("/Game/Showcase", only_if_is_dirty=True, recursive=True)
    return report


def make_sequence(cam, length):
    path = f"{SEQ_DIR}/{SEQ_NAME}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    seq = tools.create_asset(
        SEQ_NAME, SEQ_DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
    )
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    end = FPS * SECONDS
    seq.set_playback_start(0)
    seq.set_playback_end(end)
    b = seq.add_possessable(cam)
    sec = b.add_track(unreal.MovieScene3DTransformTrack).add_section()
    sec.set_range(0, end)
    ch = sec.get_all_channels()
    keys = 6
    for k in range(keys + 1):
        t = k / keys
        f = unreal.FrameNumber(int(end * t))
        y = -600 + t * (length - 800)
        x = 110 * math.sin(t * math.pi * 3)
        yaw = 90 - 25 * math.sin(t * math.pi * 3)
        ch[0].add_key(f, x)
        ch[1].add_key(f, y)
        ch[2].add_key(f, 240 + 120 * math.sin(t * math.pi))
        ch[3].add_key(f, 0.0)
        ch[4].add_key(f, -5.0)
        ch[5].add_key(f, yaw)
    cut = seq.add_track(unreal.MovieSceneCameraCutTrack).add_section()
    cut.set_range(0, end)
    cut.set_camera_binding_id(seq.get_binding_id(b))
    eal.save_asset(path)


def make_config():
    path = f"{SEQ_DIR}/{CFG_NAME}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    cfg = tools.create_asset(CFG_NAME, SEQ_DIR, unreal.MoviePipelinePrimaryConfig, None)
    out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    out.output_resolution = unreal.IntPoint(2560, 1440)
    out.output_directory = unreal.DirectoryPath("C:/render/out_showcase")
    out.file_name_format = "Showcase.{frame_number}"
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 2
    aa.temporal_sample_count = 8
    aa.override_anti_aliasing = True
    aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_NONE
    aa.engine_warm_up_count = 48
    aa.render_warm_up_count = 48
    cfg.find_or_add_setting_by_class(
        unreal.MoviePipelineGameOverrideSetting
    ).cinematic_quality_settings = True
    cv = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
    for k, v in {"r.Lumen.HardwareRayTracing": 1, "r.RayTracing.Shadows": 1}.items():
        cv.add_or_update_console_variable(k, v)
    eal.save_asset(path)


if __name__ == "__main__":
    print(build())
