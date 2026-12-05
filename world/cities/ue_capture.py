"""Capture each city level from its check camera to ~/MahabharatBuild/<prefix>_<world>.png (run inside Unreal).

Uses a SceneCapture2D because HighResShot does not write while the editor is in the background.
Set MB_WORLDS and MB_PREFIX in os.environ before running.
"""
import math
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
OUT = os.path.join(os.path.expanduser("~"), "MahabharatBuild").replace("\\", "/")
prefix = os.environ.get("MB_PREFIX", "cap")
done = []
for wname in [w for w in os.environ.get("MB_WORLDS", "dwaraka,indraprastha,vrindavan").split(",") if w]:
    t = wname.capitalize()
    ls.load_level(f"/Game/Cities/{t}/L_{t}")
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cam = [a for a in eas.get_all_level_actors() if a.get_actor_label() == f"CITY_{wname}_CheckCam"][0]
    lens = cam.get_cine_camera_component().get_editor_property("current_focal_length")
    cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, cam.get_actor_location(), cam.get_actor_rotation())
    cc = cap.capture_component2d
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cc.set_editor_property("texture_target", rt)
    cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    cc.set_editor_property("fov_angle", math.degrees(2 * math.atan(18.0 / lens)))
    for _ in range(4):
        cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, OUT, f"{prefix}_{wname}.png")
    eas.destroy_actor(cap)
    done.append(wname)
print("CAPTURED", done)
