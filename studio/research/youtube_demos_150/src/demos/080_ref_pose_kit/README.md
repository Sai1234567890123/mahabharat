Demonstrates the video's fast manual-animation kit (reference video in the viewport, pose library, motion paths, ease defaults, auto-key "puppeteering" by channel) set up in one command on our Rigify heroes, for teaser shot A06 (Karna's volley, `karna_hero_v4` with the `MOV_*` actions from `studio/tools/moves_automation/`) and later S1E01 S09 (Ganesha's tusk snap) once that rig exists.

# 080 reference + pose kit (from study 080, Joey Carlino "Character animation for impatient people")

Our capture route (FreeMoCap to `retarget_freemocap_10moves.py`) already covers the video's "free mocap" step. What
we lack is the hand-polish setup the video shows for S and A shots: the phone take visible next to the rig on the
same frames, the key poses as reusable pose assets, motion paths on hands and weapon tips, and sane interpolation
defaults. This script does all four.

## Files
- `ref_pose_kit.py` Blender 5.x. In an open hero file:
  1. loads `--ref <movie>` as an image empty (movie source, auto-refresh, frame offset `--ref-offset`) parented to
     the camera at 2 m so it stays in view; sets scene fps and range from the clip;
  2. sets new keys to Bezier with auto-clamped handles (ease in and out) and limits keying to the active keying set;
  3. for `--action MOV_x --poses 12,30,41` makes one pose asset per frame (`<action>_f012` ...) marked as assets
     so they show in the Pose Library panel;
  4. calculates motion paths for `--bones` (default: hand and weapon IK controls found by name) over the range.
  Saves `<file>_refkit.blend` (never over the input).
- `polish_pass.md` the order of work for one S/A shot with this kit (pose-to-pose, then layered auto-key passes
  for secondary motion, then wiggle bake from study 069's demo), and what to check.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b studio\cast\karna\model\rig\karna_hero_v4.blend ^
  -P youtube-study\demos\080_ref_pose_kit\ref_pose_kit.py -- --ref capture\move03_volley\cam1.mp4 --ref-offset 0 ^
  --action MOV_move03_volley --poses 1,18,30,42,60
```
Open the saved `karna_hero_v4_refkit.blend` in the UI to animate. No network, no paid service. The reference clip
stays on sai's PC or the bucket; never in git.

## What the result should look like
In camera view, the phone take plays on a plane beside Karna in sync with the timeline; the N-panel Animation tab
shows five pose thumbnails that can be clicked or drag-blended; orange/blue dotted motion paths trace both wrists
and the bow tip; new keys ease in and out.
