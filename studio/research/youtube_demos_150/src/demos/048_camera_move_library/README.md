Demonstrates study 048's camera-move vocabulary (push in, pull out, pan, tilt, zoom, dolly zoom, roll, truck, arc, boom, handheld) as a Blender keyframe library applied to the S1E01 sc01 hermitage cameras (CAM_S01..S12), first targets S01, S08, S10 and S11.

# 048 Camera move library (StudioBinder, "Ultimate Guide to Camera Movement")

StudioBinder lists every camera move and the story job each does. Our `sc01/shots.json` already names moves
("slow push-in", "tracking along the line", "crane up"), but the cameras in `world/hermitage/hermitage_set.blend`
are still frames. This script turns the vocabulary into reusable Blender functions and keys them onto the shot
cameras, so the layout animatic (pipeline step 2) shows motion and timing.

## Files
- `camera_moves.py` Blender 5.x: 12 move functions (static, pan, tilt, push_in, pull_out, zoom, dolly_zoom, roll,
  truck, arc, boom, handheld) that key an existing camera over N frames with ease in/out; a SHOT_PLAN that maps
  sc01 shots to moves (from shots.json plus the two optional variants); optional render of each shot to MP4.
- `move_intent_card.md` the "why" for each move from the video, with our grade rule and the sc01 plan.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b mahabharat\world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\048_camera_move_library\camera_moves.py -- --shots S01,S08,S10,S11 --save out\048\hermitage_moves.blend --render out\048\
```
Add `--variants` to also build S03_tilt (tilt-up instead of locked) and S09_dollyzoom. Draft renders are 640x360
EEVEE so 4 shots take a few minutes on the GTX 1650. Free.

## What the result should look like
A saved copy `hermitage_moves.blend` (the original set file is untouched) with each listed camera keyed: S01 drifts
toward the hut over 6 s (24mm, ease in/out, about 1.2 m travel); S08 trucks sideways along the palm-leaf line at
macro scale; S10 pushes in about 0.4 m over 6 s; S11 booms up 1.2 m while tilting up toward the fire glow. One MP4
per shot in `out\048\` (S01_push_in.mp4 ...), and the timeline markers name each move.
