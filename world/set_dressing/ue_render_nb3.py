"""Beauty renders of the dressed levels through every camera, with a SceneCapture2D (Unreal 5.8, needs a GPU).

  UnrealEditor.exe MahabharataWorld.uproject -unattended -ExecutePythonScript="<this file>"
Reads render_config.json next to this file: {"out": dir, "levels": [map paths], "width": 1920, "height": 1080,
"warmup_s": 90, "only_nb3": false}. Writes <out>/<level>_<camera>.png, then quits the editor.
HighResShot does not write while the editor is in the background, so captures go through a render target.
"""
import json
import os
import time
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "render_config.json")))
OUT = CFG["out"]
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(HERE, "logs", "ue_render.log"), "a", encoding="utf-8")
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
W, H = CFG.get("width", 1920), CFG.get("height", 1080)


def log(m):
    unreal.log(f"[NB3R] {m}")
    LOG.write(f"{time.strftime('%H:%M:%S')} {m}\n")
    LOG.flush()


state = {"i": -1, "t": 0.0, "phase": "load", "caps": [], "stage": 0}
STAGES = CFG.get("stages", ["after"])  # e.g. ["before", "dress", "after"]


def setup_level(path):
    level_sub.load_level(path)
    rt = unreal.RenderingLibrary.create_render_target2d(
        unreal.EditorLevelLibrary.get_editor_world(), W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    caps = []
    for cam in actor_sub.get_all_level_actors():
        if not isinstance(cam, unreal.CameraActor):
            continue
        label = cam.get_actor_label()
        if CFG.get("only_nb3") and not label.startswith("NB3_CAM"):
            continue
        comp = cam.get_cine_camera_component() if isinstance(cam, unreal.CineCameraActor) else cam.camera_component
        fov = comp.get_editor_property("field_of_view")
        cap = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam.get_actor_location(), cam.get_actor_rotation())
        sc = cap.capture_component2d
        sc.set_editor_property("fov_angle", fov)
        sc.set_editor_property("texture_target", rt)
        sc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
        sc.set_editor_property("capture_every_frame", True)
        caps.append((label, cap))
    log(f"{path}: {len(caps)} cameras")
    return rt, caps


def finish_level(path, rt, caps):
    short = path.rsplit("/", 1)[-1] + "_" + STAGES[state["stage"]]
    world = unreal.EditorLevelLibrary.get_editor_world()
    for label, cap in caps:
        sc = cap.capture_component2d
        for _ in range(3):
            sc.capture_scene()
        name = f"{short}_{label}"
        unreal.RenderingLibrary.export_render_target(world, rt, OUT, name)
        log(f"  wrote {name}")
        actor_sub.destroy_actor(cap)
    level_sub.save_current_level()  # back to its saved state, so the next load_level does not prompt


def tick(dt):
    # load_level and asset imports pump Slate ticks, so this callback is re-entered: run one step at a time
    if state.get("busy"):
        return
    state["busy"] = True
    try:
        _tick()
    finally:
        state["busy"] = False


def _tick():
    try:
        st = state
        if st["phase"] == "load":
            st["i"] += 1
            if st["i"] >= len(CFG["levels"]):
                st["stage"] += 1
                st["i"] = -1
                if st["stage"] < len(STAGES) and STAGES[st["stage"]] == "dress":
                    log("dressing")
                    ns = {"__file__": os.path.join(HERE, "ue_dress_nb3.py"), "__name__": "nb3dress"}
                    os.environ["NB3_NO_QUIT"] = "1"
                    exec(open(ns["__file__"]).read(), ns)
                    st["stage"] += 1
                if st["stage"] >= len(STAGES):
                    st["phase"] = "quit"
                return
            path = CFG["levels"][st["i"]]
            st["rt"], st["caps"] = setup_level(path)
            st["t"] = time.time()
            st["phase"] = "warm"
        elif st["phase"] == "warm":
            if time.time() - st["t"] > CFG.get("warmup_s", 90):
                finish_level(CFG["levels"][st["i"]], st["rt"], st["caps"])
                st["phase"] = "load"
        elif st["phase"] == "quit":
            log("DONE")
            unreal.unregister_slate_post_tick_callback(HANDLE)
            unreal.SystemLibrary.quit_editor()
    except Exception:
        log("ERROR " + traceback.format_exc())
        state["phase"] = "quit"


HANDLE = unreal.register_slate_post_tick_callback(tick)
