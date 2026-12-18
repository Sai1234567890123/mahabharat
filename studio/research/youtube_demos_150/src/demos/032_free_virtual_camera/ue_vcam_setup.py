"""Virtual camera in the EP01 duel level, Unreal 5.9 editor Python (study 032).
Run inside the editor (Tools > Execute Python Script) with the Virtual Camera and Live Link plugins enabled.
1 Opens /Game/Episodes/EP01/L_EP01_Duel (built by world/kurukshetra/ue_ep01_set.py).
2 Spawns EP01_VCAM: a CineCameraActor at the A02 extreme-wide start (24 mm) with a VCam component if the plugin
  class exists, otherwise a plain cine camera you can pilot in the viewport (right mouse + WASD) while recording.
3 Creates /Game/Episodes/EP01/Takes/SEQ_A02_vcam with a camera cut to EP01_VCAM, 5 s at 24 fps, ready for Take Recorder.
Free: no VR rig. The free Live Link VCAM phone app (iOS) can drive it over Wi-Fi; on Android use phone_handheld_cam.py instead.
Not run here (no Unreal in the study container)."""
import unreal

LEVEL = "/Game/Episodes/EP01/L_EP01_Duel"
SEQ_DIR = "/Game/Episodes/EP01/Takes"
SEQ_NAME = "SEQ_A02_vcam"
START = unreal.Vector(-4200.0, -9000.0, 180.0)      # cm; behind Arjuna's side, eye level (A02, extreme wide)
LOOK = unreal.Vector(0.0, 0.0, 200.0)               # centre of the cleared ring between the chariots
FPS, SECONDS = 24, 5

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level(LEVEL)

for act in eas.get_all_level_actors():                 # re-run replaces only our own actor
    if act.get_actor_label() == "EP01_VCAM":
        eas.destroy_actor(act)

rot = unreal.MathLibrary.find_look_at_rotation(START, LOOK)
cam = eas.spawn_actor_from_class(unreal.CineCameraActor, START, rot)
cam.set_actor_label("EP01_VCAM")
cc = cam.get_cine_camera_component()
cc.set_editor_property("current_focal_length", 24.0)
fb = cc.get_editor_property("filmback"); fb.sensor_width, fb.sensor_height = 36.0, 15.06   # 2.39:1 like our letterbox
cc.set_editor_property("filmback", fb)
fs = cc.get_editor_property("focus_settings"); fs.focus_method = unreal.CameraFocusMethod.TRACKING
cc.set_editor_property("focus_settings", fs)

vcam_cls = getattr(unreal, "VCamComponent", None)
if vcam_cls is not None:
    try:
        sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        handles = sub.k2_gather_subobject_data_for_instance(cam)
        sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=vcam_cls))
        unreal.log("[032] VCam component added to EP01_VCAM")
    except Exception as e:                           # plugin API differs between versions; camera still works
        unreal.log_warning(f"[032] VCam component not added ({e}); pilot the camera in the viewport instead")
else:
    unreal.log_warning("[032] Virtual Camera plugin not enabled; enable it for phone control")

# level sequence with a camera cut for Take Recorder
tools = unreal.AssetToolsHelpers.get_asset_tools()
path = f"{SEQ_DIR}/{SEQ_NAME}"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
seq = tools.create_asset(SEQ_NAME, SEQ_DIR, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
seq.set_playback_start(0); seq.set_playback_end(FPS * SECONDS)
binding = seq.add_possessable(cam)
cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
sec = cut_track.add_section(); sec.set_range(0, FPS * SECONDS)
sec.set_camera_binding_id(seq.get_binding_id(binding) if hasattr(seq, "get_binding_id") else binding.get_binding_id())
unreal.EditorAssetLibrary.save_loaded_asset(seq)
unreal.log(f"[032] {path} ready: open Take Recorder, add EP01_VCAM as source, record takes of the A02 push-in")
