"""Reference video in view + pose assets from key frames + motion paths + key defaults, for hand polish.
Blender 5.x: blender -b <hero.blend> -P ref_pose_kit.py -- [--ref clip.mp4] [--ref-offset 0] [--action MOV_x]
             [--poses 1,18,30] [--bones hand_ik.L,hand_ik.R] [--rig <armature name>]
Not run in the study container (no Blender here)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--ref", default="")
ap.add_argument("--ref-offset", type=int, default=0)
ap.add_argument("--action", default="")
ap.add_argument("--poses", default="")
ap.add_argument("--bones", default="")
ap.add_argument("--rig", default="")
a = ap.parse_args(argv)
sc = bpy.context.scene

rig = bpy.data.objects.get(a.rig) if a.rig else next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if not rig: sys.exit("ref_pose_kit: no armature")
cam = sc.camera
if not cam:
    cam = bpy.data.objects.new("CAM_ref", bpy.data.cameras.new("CAM_ref")); sc.collection.objects.link(cam)
    cam.location = rig.location + type(rig.location)((0, -6, 1.5)); cam.rotation_euler = (1.5, 0, 0); sc.camera = cam

# 1 reference clip on an image empty, parented to the camera (always in view, beside the hero)
if a.ref and os.path.exists(a.ref):
    clip = bpy.data.images.load(os.path.abspath(a.ref), check_existing=True)
    clip.source = "MOVIE"
    emp = bpy.data.objects.new("REF_clip", None); sc.collection.objects.link(emp)
    emp.empty_display_type = "IMAGE"; emp.data = clip; emp.empty_display_size = 1.2
    emp.parent = cam; emp.location = (0.75, -0.2, -2.0)     # camera space: right of centre, 2 m ahead
    emp.show_in_front = True; emp.color[3] = 0.6; emp.use_empty_image_alpha = True
    iu = emp.image_user
    iu.frame_duration = clip.frame_duration; iu.frame_start = sc.frame_start
    iu.frame_offset = a.ref_offset; iu.use_auto_refresh = True
    fps = clip.fps if hasattr(clip, "fps") and clip.fps else None
    if fps and abs(fps - 60) < 1:
        print("ref_pose_kit: 60 fps clip on a 24 fps timeline -> set the empty's frame offset/speed by hand or "
              "transcode the clip to 24 fps first (ffmpeg -r 24)")
    sc.frame_end = sc.frame_start + clip.frame_duration - 1
    emp.hide_render = True
    print("ref_pose_kit: reference", a.ref, clip.frame_duration, "frames")

# 2 key defaults: Bezier, auto-clamped handles (ease in/out), keying set limited to what we are working on
prefs = bpy.context.preferences.edit
prefs.keyframe_new_interpolation_type = "BEZIER"
prefs.keyframe_new_handle_type = "AUTO_CLAMPED"
sc.tool_settings.use_keyframe_insert_keyingset = True
sc.tool_settings.use_keyframe_insert_auto = False           # turn on by hand for live "puppeteer" passes

# 3 pose assets from chosen frames of an action
if a.action and a.poses:
    act = bpy.data.actions.get(a.action)
    if not act:
        print(f"ref_pose_kit: action {a.action} not found; actions: {[x.name for x in bpy.data.actions][:20]}")
    else:
        rig.animation_data_create(); rig.animation_data.action = act
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="POSE")
        for b in rig.pose.bones: b.select = True   # 5.x: selection lives on pose bones             # whole-body poses
        for f in [int(x) for x in a.poses.split(",") if x.strip()]:
            sc.frame_set(f)
            name = f"{a.action}_f{f:03d}"
            try:   # the same operator as F3 > "Create Pose Asset" in the video (9:00)
                with bpy.context.temp_override(active_object=rig, object=rig):
                    bpy.ops.poselib.create_pose_asset(pose_name=name, activate_new_action=False)
                print("ref_pose_kit: pose asset", name)
            except (RuntimeError, AttributeError) as e:
                print(f"ref_pose_kit: could not make {name} headless ({e}); open the saved file and use "
                      "F3 > Create Pose Asset at that frame")
        bpy.ops.object.mode_set(mode="OBJECT")
        rig.animation_data.action = act

# 4 motion paths on hands / weapon tips
names = [b for b in a.bones.split(",") if b] or \
        [b.name for b in rig.pose.bones if any(k in b.name.lower() for k in ("hand_ik", "hand.ik", "wrist", "bow_tip", "weapon"))]
if names:
    mp = rig.pose.animation_visualization.motion_path
    mp.type = "RANGE"; mp.frame_start, mp.frame_end = sc.frame_start, sc.frame_end; mp.frame_step = 1
    for b in rig.pose.bones: b.select = b.name in names
    bpy.context.view_layer.objects.active = rig
    with bpy.context.temp_override(active_object=rig, object=rig, selected_pose_bones=[rig.pose.bones[n] for n in names if n in rig.pose.bones]):
        try:
            bpy.ops.object.mode_set(mode="POSE")
            bpy.ops.pose.paths_calculate(display_type="RANGE", range="SCENE", bake_location="HEADS")
        except RuntimeError as e:
            print("ref_pose_kit: motion paths need the UI; calculate them there:", e)
    print("ref_pose_kit: motion paths for", names)

p = bpy.data.filepath.replace(".blend", "_refkit.blend") or "//refkit.blend"
bpy.ops.wm.save_as_mainfile(filepath=p, copy=True); print("saved", p)
