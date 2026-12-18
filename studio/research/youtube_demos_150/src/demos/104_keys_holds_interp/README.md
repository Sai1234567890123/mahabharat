Demonstrates the video's keyframe basics (hold keys, auto-key style blocking, Constant / Linear / Bezier interpolation, hard-stop handles, image-sequence render then VSE to MP4) on our hermitage set, for S1E01 sc01 S09 (tusk snap) and S01 (linear push-in).

# 104 keys, holds and interpolation (from study 104, Ryan King Art "Animation for Beginners")

The video animates a cube that hops, slides a little on landing, holds still (duplicated keys), looks around, then
fixes a camera move that slowed at the end by switching it to Linear. It finishes by rendering a JPEG sequence and
joining it in Blender's Video Sequencer. We already block on twos (`studio/pipeline.md` step 8); this demo turns
the same lessons into a scripted pass so blocking and the camera timing are repeatable.

## Files
- `blocking_pass.py` Blender 5.x. Opens `world/hermitage/hermitage_set.blend` (read-only, never saved), adds a
  `DEMO104` collection with a stand-in for Ganesha's right hand at the scribe board and:
  - S09 hand/tusk proxy: rest hold (duplicated key), 6-frame anticipation, snap on ones with a hard-stop Bezier
    handle (fast in, instant stop, like the monkey-head-into-wall example), 2-frame slide settle, then hold.
    Blocking copy uses CONSTANT interpolation so it reads as stepped poses; `--smooth` switches to Bezier.
  - S01 camera: copies `CAM_S01_hermitage_dawn`, keys a 15 % push toward its target over 144 frames (6 s) and sets
    both keys LINEAR so the push does not ease out (the video's camera fix).
  - frame rate 24, frame range per shot, output as a PNG image sequence (the video's "render frames, not video").
- `seq_to_mp4.py` Blender 5.x. Loads a folder of frames into the VSE as one image strip, matches resolution and
  frame count to the strip, and writes H.264 MP4 (FFmpeg, MPEG-4 container), no audio.
- `keyframe_checklist.md` the video's rules as a one-page checklist for sai's polish pass on S and A shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\104_keys_holds_interp\blocking_pass.py -- --shot S09 --render --out demo104\S09
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b ^
  -P youtube-study\demos\104_keys_holds_interp\seq_to_mp4.py -- --frames demo104\S09 --mp4 demo104\S09.mp4
```
- `--shot S09|S01|both` (default both), `--smooth` for Bezier blocking, `--render` to write frames (EEVEE,
  960x540 draft), `--save path.blend` to keep the result as a separate file. Without `--render` it only builds keys.
- Free, offline. About 2 minutes for 72 draft frames on the GTX 1650.

## What the result should look like
S09: a grey hand proxy at Ganesha's board holds still, dips back for 6 frames, then whips forward and stops dead on
one frame, slides about 2 cm and holds: the snap reads as one hard beat. S01: a dawn wide that pushes toward the hut
at constant speed to the cut, no slow-down in the last second. Open the Graph Editor on the proxy to see the
flat hold segments, the steep snap and the flattened handle at the stop.
