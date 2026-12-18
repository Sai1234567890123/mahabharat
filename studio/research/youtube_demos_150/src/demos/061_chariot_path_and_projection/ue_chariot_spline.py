"""Study 061 demo (Unreal 5.9 editor Python): chariot driven along a spline in Sequencer, keyed on twos,
with noise on roll/pitch so it does not look floaty. Run with the EP01 duel level open.
No physics, no paid plugin. Re-running replaces actors/assets named CHARIOT_SPLINE_* / SEQ_EP01_ChariotSpline."""
import math
import random
import unreal

CHARIOT_ASSET = "/Game/KRK/Pandava/Chariots/krk_rank_chariot"   # edit to the real mesh path (layout.json)
SEQ_PATH, SEQ_NAME = "/Game/Episodes/EP01", "SEQ_EP01_ChariotSpline"
FPS, SECONDS, SPEED = 24, 6, 8.0          # 8 m/s steady charge
UU = 100.0                                # Unreal units per metre
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
random.seed(61)

for actor in eas.get_all_level_actors():
    if actor.get_actor_label().startswith("CHARIOT_SPLINE_"):
        eas.destroy_actor(actor)

# 1. Spline: gentle S-curve along +Y on the empty strip (X = -20 m keeps clear of the duel teams at X = 0).
holder = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
holder.set_actor_label("CHARIOT_SPLINE_Path")
spline = unreal.SplineComponent(holder, "Path")
holder.set_editor_property("root_component", spline)
pts = [unreal.Vector(-20 * UU + math.sin(i * 0.6) * 6 * UU, (-40 + i * 10) * UU, 0) for i in range(9)]
spline.set_spline_points(pts, unreal.SplineCoordinateSpace.WORLD, True)
length = spline.get_spline_length()

# 2. Chariot actor.
mesh = unreal.EditorAssetLibrary.load_asset(CHARIOT_ASSET)
chariot = eas.spawn_actor_from_object(mesh, pts[0]) if mesh else eas.spawn_actor_from_class(unreal.StaticMeshActor, pts[0])
chariot.set_actor_label("CHARIOT_SPLINE_Chariot")

# 3. Level Sequence with a transform track keyed every 2 frames.
tools = unreal.AssetToolsHelpers.get_asset_tools()
if unreal.EditorAssetLibrary.does_asset_exist(f"{SEQ_PATH}/{SEQ_NAME}"):
    unreal.EditorAssetLibrary.delete_asset(f"{SEQ_PATH}/{SEQ_NAME}")
seq = tools.create_asset(SEQ_NAME, SEQ_PATH, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
frames = FPS * SECONDS
seq.set_playback_start(0); seq.set_playback_end(frames)
binding = seq.add_possessable(chariot)
track = binding.add_track(unreal.MovieScene3DTransformTrack)
section = track.add_section(); section.set_range(0, frames)
ch = section.get_all_channels()   # 0-2 location, 3-5 rotation (roll, pitch, yaw), 6-8 scale

def noise(t, f, seed):            # smooth value noise: sum of two sines with random phase (Perlin stand-in)
    return math.sin(t * f + seed) * 0.6 + math.sin(t * f * 2.3 + seed * 1.7) * 0.4

ph = [random.uniform(0, 6.28) for _ in range(2)]
for fr in range(0, frames + 1, 2):                       # on twos
    t = fr / FPS
    d = min(SPEED * UU * t, length)
    loc = spline.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
    rot = spline.get_rotation_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
    fn = unreal.FrameNumber(fr)
    for i, v in enumerate((loc.x, loc.y, loc.z + 0.03 * UU * abs(noise(t, 9, ph[0])))):
        ch[i].add_key(fn, v, interpolation=unreal.MovieSceneKeyInterpolation.LINEAR)
    ch[3].add_key(fn, 2.5 * noise(t, 7, ph[0]))         # roll, degrees: wheel bumps
    ch[4].add_key(fn, 1.5 * noise(t, 5, ph[1]))         # pitch: horses pulling
    ch[5].add_key(fn, rot.yaw + 90)                      # kit meshes face +Y at yaw 0
unreal.EditorAssetLibrary.save_loaded_asset(seq)
unreal.log(f"Chariot keyed on twos along {length / UU:.0f} m; open {SEQ_PATH}/{SEQ_NAME}")
