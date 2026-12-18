"""Study 104 demo: hold keys, interpolation and hard-stop handles on our hermitage set (Blender 5.x).

blender -b world/hermitage/hermitage_set.blend -P blocking_pass.py -- [--shot S09|S01|both] [--smooth]
        [--render --out DIR] [--save FILE.blend]
Never saves over the set file.
"""
import sys, argparse, math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--shot", default="both")
ap.add_argument("--smooth", action="store_true", help="Bezier blocking instead of stepped CONSTANT")
ap.add_argument("--render", action="store_true")
ap.add_argument("--out", default="//demo104")
ap.add_argument("--save", default="")
a = ap.parse_args(argv)

scn = bpy.context.scene
scn.render.fps = 24                      # video: 24 fps is the default for animation
coll = bpy.data.collections.get("DEMO104") or bpy.data.collections.new("DEMO104")
if coll.name not in scn.collection.children:
    scn.collection.children.link(coll)


def fcurves_of(obj):
    """F-curves of obj's action; works with Blender 5 layered actions and the legacy API."""
    act = obj.animation_data.action
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        bag = action_get_channelbag_for_slot(act, obj.animation_data.action_slot)
        return list(bag.fcurves) if bag else []
    except Exception:
        return list(getattr(act, "fcurves", []))


def key(obj, frame, loc=None, rot=None):
    if loc is not None:
        obj.location = loc
    if rot is not None:
        obj.rotation_euler = [math.radians(r) for r in rot]
    obj.keyframe_insert("location", frame=frame)
    obj.keyframe_insert("rotation_euler", frame=frame)


def set_interp(obj, mode):
    for fc in fcurves_of(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def build_s09():
    """Hand/tusk proxy at Ganesha's scribe board (set_cameras.md: board at +0.96,-0.24)."""
    bpy.ops.mesh.primitive_cube_add(size=0.08, location=(1.18, -0.10, 0.42))
    hand = bpy.context.active_object
    hand.name = "DEMO104_S09_hand_proxy"
    for c in hand.users_collection:
        c.objects.unlink(hand)
    coll.objects.link(hand)
    rest = Vector((1.18, -0.10, 0.42))
    # 6 s shot = 144 frames. Holds are duplicated keys (video: Shift+D a key so the object stays put).
    key(hand, 1, rest, (0, 0, 0))
    key(hand, 40, rest, (0, 0, 0))                                  # hold
    key(hand, 46, rest + Vector((0.03, 0.02, 0.04)), (0, -12, 0))   # anticipation: 6 frames back/up
    key(hand, 47, rest + Vector((-0.09, -0.02, -0.05)), (0, 25, 0)) # snap on ones
    key(hand, 49, rest + Vector((-0.11, -0.02, -0.05)), (0, 22, 0)) # small slide settle (video: cube slides on landing)
    key(hand, 144, rest + Vector((-0.11, -0.02, -0.05)), (0, 22, 0))# hold to the cut
    set_interp(hand, "BEZIER" if a.smooth else "CONSTANT")
    if a.smooth:
        # Hard stop at frame 47: flatten the outgoing side and pull the incoming handle in, so speed
        # builds and then stops dead (the monkey-head-into-wall example).
        for fc in fcurves_of(hand):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) == 47:
                    kp.handle_left_type = kp.handle_right_type = "FREE"
                    kp.handle_left = (kp.co.x - 0.3, kp.co.y)
                    kp.handle_right = (kp.co.x + 0.3, kp.co.y)
    return hand


def build_s01():
    """Linear push-in copy of CAM_S01 (24mm, 15 % toward the target over 6 s)."""
    src = bpy.data.objects.get("CAM_S01_hermitage_dawn")
    cam_data = src.data.copy() if src else bpy.data.cameras.new("DEMO104_S01")
    cam_data.lens = 24
    cam = bpy.data.objects.new("DEMO104_S01_push", cam_data)
    coll.objects.link(cam)
    start = src.matrix_world.translation.copy() if src else Vector((-1.5, -7.8, 2.35))
    target = Vector((0.6, 2.5, 0.85))
    cam.rotation_euler = (target - start).to_track_quat("-Z", "Y").to_euler()
    cam.location = start
    cam.keyframe_insert("location", frame=1)
    cam.location = start.lerp(target, 0.15)
    cam.keyframe_insert("location", frame=144)
    set_interp(cam, "LINEAR")   # video: T > Linear so the camera does not slow down at the end
    scn.camera = cam
    return cam


shots = ["S09", "S01"] if a.shot == "both" else [a.shot]
for s in shots:
    obj = build_s09() if s == "S09" else build_s01()
    print(f"[demo104] built {s}: {obj.name}")

scn.frame_start, scn.frame_end = 1, 144
if a.render:
    # Video: render an image sequence, not a movie, so a crash costs only the last frame.
    scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in
        bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    scn.render.resolution_x, scn.render.resolution_y = 960, 540
    scn.render.image_settings.file_format = "PNG"
    scn.render.filepath = a.out.rstrip("/\\") + "/f_"
    if "S09" in shots and "S09" == shots[0]:
        cam9 = bpy.data.objects.get("CAM_S09_broken_tusk")
        if cam9:
            scn.camera = cam9
    bpy.ops.render.render(animation=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(a.save), copy=True)
print("[demo104] done")
