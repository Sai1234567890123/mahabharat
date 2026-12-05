"""Create the render assets for L_ForestRuins (run in the Unreal Editor).

- /Game/Forest/LS_ForestRuins: a 4-second slow push-in on Shot_Campfire.
- /Game/Forest/MRQ_ForestRuins_PT: Movie Render Queue config, path tracer,
  2560x1440 PNG, for the cloud L4.
"""

import unreal

LEVEL = "/Game/Forest/L_ForestRuins"
SEQ_PATH, SEQ_NAME = "/Game/Forest", "LS_ForestRuins"
CFG_NAME = "MRQ_ForestRuins_PT"
FPS, SECONDS = 24, 4

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary


def make_sequence():
    path = f"{SEQ_PATH}/{SEQ_NAME}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    seq = tools.create_asset(
        SEQ_NAME, SEQ_PATH, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
    )
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    end = FPS * SECONDS
    seq.set_playback_start(0)
    seq.set_playback_end(end)

    cam = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Shot_Campfire"][0]
    binding = seq.add_possessable(cam)
    tr = binding.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section()
    sec.set_range(0, end)
    loc, rot = cam.get_actor_location(), cam.get_actor_rotation()
    fwd = rot.get_forward_vector()
    chans = sec.get_all_channels()  # x, y, z, roll, pitch, yaw, sx, sy, sz
    start_end = [
        (loc.x, loc.x + fwd.x * 260),
        (loc.y, loc.y + fwd.y * 260),
        (loc.z, loc.z + 25),
        (rot.roll, rot.roll),
        (rot.pitch, rot.pitch + 2.0),
        (rot.yaw, rot.yaw),
    ]
    for ch, (a, b) in zip(chans[:6], start_end):
        ch.add_key(unreal.FrameNumber(0), a)
        ch.add_key(unreal.FrameNumber(end), b)

    cuts = seq.add_track(unreal.MovieSceneCameraCutTrack)
    cut = cuts.add_section()
    cut.set_range(0, end)
    cut.set_camera_binding_id(seq.get_binding_id(binding))
    eal.save_asset(path)
    return seq


def make_config():
    path = f"{SEQ_PATH}/{CFG_NAME}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    cfg = tools.create_asset(
        CFG_NAME, SEQ_PATH, unreal.MoviePipelinePrimaryConfig, None
    )
    out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    out.output_resolution = unreal.IntPoint(2560, 1440)
    out.output_directory = unreal.DirectoryPath("C:/render/out")
    out.file_name_format = "ForestRuins.{frame_number}"
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPass_PathTracer)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 64
    aa.temporal_sample_count = 1
    aa.override_anti_aliasing = True
    aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_NONE
    game = cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
    game.cinematic_quality_settings = True
    eal.save_asset(path)
    return cfg


def make_lumen_config(name="MRQ_ForestRuins_Lumen"):
    """Deferred pass with hardware-ray-traced Lumen: keeps height fog and light shafts."""
    path = f"{SEQ_PATH}/{name}"
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    cfg = tools.create_asset(name, SEQ_PATH, unreal.MoviePipelinePrimaryConfig, None)
    out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    out.output_resolution = unreal.IntPoint(2560, 1440)
    out.output_directory = unreal.DirectoryPath("C:/render/out_lumen")
    out.file_name_format = "ForestRuins_Lumen.{frame_number}"
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 4
    aa.temporal_sample_count = 8
    aa.override_anti_aliasing = True
    aa.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_NONE
    aa.engine_warm_up_count = 32
    aa.render_warm_up_count = 32
    game = cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
    game.cinematic_quality_settings = True
    cv = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
    for k, v in {
        "r.Lumen.HardwareRayTracing": 1,
        "r.Lumen.HardwareRayTracing.LightingMode": 2,
        "r.Lumen.Reflections.HardwareRayTracing.Translucent.Refraction.EnableForProject": 1,
        "r.RayTracing.Shadows": 1,
        "r.VolumetricFog.GridPixelSize": 4,
        "r.VolumetricFog.GridSizeZ": 128,
        "r.Shadow.Virtual.SMRT.RayCountDirectional": 16,
        "r.ScreenPercentage": 100,
    }.items():
        cv.add_or_update_console_variable(k, v)
    eal.save_asset(path)
    return cfg


if __name__ == "__main__":
    print(make_sequence(), make_config())
